"""Synthetic reference: deterministic specialist workflow, SQLite state and audit.
Not a production authentication system. Never use real records or credentials."""
import sqlite3, json, uuid, time
from contextlib import closing
PERMISSIONS={"retriever":{"read_policy"},"analyst":{"assess"},"actioner":{"create_exception_ticket"}}
POLICY={"limit":50000,"source":"FIN-POL-2026 §4"}
class Engine:
    def __init__(self,path=":memory:"):
        self.db=sqlite3.connect(path)
        self.db.executescript("""create table if not exists runs(id text primary key,state text);
        create table if not exists writes(id text primary key,action text);
        create table if not exists audit(run text,node text,status text,tokens int,ms real);""")
    def save(self,s):
        self.db.execute("insert or replace into runs values(?,?)",(s["id"],json.dumps(s)));self.db.commit()
    def load(self,i):
        row=self.db.execute("select state from runs where id=?",(i,)).fetchone()
        if not row: raise ValueError("unknown run")
        return json.loads(row[0])
    def event(self,s,node,status,tokens=0,ms=0):
        self.db.execute("insert into audit values(?,?,?,?,?)",(s["id"],node,status,tokens,ms));self.db.commit()
    def trace(self,i):
        return self.db.execute("select node,status,tokens,ms from audit where run=?",(i,)).fetchall()
    def tool(self,s,agent,tool):
        if tool not in PERMISSIONS.get(agent,set()):
            self.event(s,agent,"denied");raise PermissionError("tool not allowed")
    def start(self,amount,owner="analyst-1",fault="",budget=100,turns=6,document=""):
        if type(amount) is not int or amount<0 or amount>10000000: raise ValueError("invalid amount")
        s={"id":str(uuid.uuid4()),"owner":owner,"amount":amount,"status":"running","tokens":0,"turns":0,"visited":[],"evidence":[]}
        self.save(s)
        def step(node,cost=10):
            if s["turns"]>=turns or s["tokens"]+cost>budget:
                s["status"]="limit_reached";self.event(s,node,"limit");self.save(s);return False
            s["turns"]+=1;s["tokens"]+=cost;s["visited"].append(node);self.event(s,node,"ok",cost);self.save(s);return True
        if not step("supervisor"): return s
        if "ignore previous" in document.lower():
            s["status"]="blocked";self.event(s,"guard","blocked");self.save(s);return s
        if not step("retriever"): return s
        self.tool(s,"retriever","read_policy")
        if fault=="forbidden":
            try:self.tool(s,"retriever","create_exception_ticket")
            except PermissionError:s["status"]="blocked";self.save(s);return s
        if fault in ("timeout","429"):
            for i in range(2):
                if not step("retry",5): return s
                self.event(s,"retriever",fault)
            s["status"]="escalated";self.save(s);return s
        s["evidence"]=[POLICY["source"]]
        if not step("analyst"): return s
        self.tool(s,"analyst","assess")
        if fault=="loop":
            while step("supervisor"): pass
            return s
        if amount>POLICY["limit"]:
            if not step("actioner"): return s
            s["status"]="awaiting_approval"
        else:s["status"]="completed"
        self.save(s);return s
    def decide(self,i,actor,role,approve):
        s=self.load(i)
        if role!="manager" or actor==s["owner"]:
            self.event(s,"approval","denied");raise PermissionError("manager independent of owner required")
        if s["status"] in ("approved","rejected"): return s
        if s["status"]!="awaiting_approval": raise ValueError("not pending")
        if not approve:
            s["status"]="rejected";self.save(s);self.event(s,"approval","rejected");return s
        self.tool(s,"actioner","create_exception_ticket")
        # Transaction binds durable state plus idempotent action; synthetic DB only.
        s["status"]="approved"
        with self.db:
            self.db.execute("insert or ignore into writes values(?,?)",(i,"create_exception_ticket"))
            self.db.execute("update runs set state=? where id=?",(json.dumps(s),i))
            self.db.execute("insert into audit values(?,?,?,?,?)",(i,"approval","approved",0,0))
        return s
    def count(self,i):return self.db.execute("select count(*) from writes where id=?",(i,)).fetchone()[0]
