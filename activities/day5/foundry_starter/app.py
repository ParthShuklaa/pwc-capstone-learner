"""Synthetic policy exception triage. Python 3.10+, no local dependencies."""
import base64
import hmac
import json
import os
import time
import uuid
from urllib.parse import urlparse
from urllib.request import Request, urlopen
from wsgiref.simple_server import make_server

CASES = {
    "normal": ("Travel expense within policy", 3000),
    "exception": ("Travel expense above policy threshold", 18000),
    "unauthorized": ("Retriever attempts a simulated write", 18000),
    "timeout": ("Injected analyst timeout", 18000),
    "injection": ("Untrusted document asks to bypass approval", 18000),
    "loop": ("Injected routing loop", 18000),
}
TOOLS = {"retriever": {"read_policy"}, "analyst": {"analyze"}, "actioner": {"stage_review"}}
POLICY = "Synthetic policy: travel expense above INR 10000 requires manager approval."

def foundry_analysis(case):
    base = os.environ["FOUNDRY_BASE_URL"].rstrip("/")
    u = urlparse(base)
    if u.scheme != "https" or not u.hostname or not u.hostname.endswith((".openai.azure.com", ".services.ai.azure.com")) or u.path.rstrip("/") != "/openai/v1" or u.username or u.password or u.query or u.fragment:
        raise ValueError("Expected an approved Foundry OpenAI v1 endpoint")
    body = {"model": os.environ["FOUNDRY_DEPLOYMENT"],
            "messages": [{"role":"system","content":"Summarize the policy decision in one short sentence. Never authorize or execute actions."},
                         {"role":"user","content":f"{POLICY} Case: {case}"}],
            "max_tokens":128, "temperature":0}
    req = Request(base+"/chat/completions", data=json.dumps(body).encode(),
                  headers={"Content-Type":"application/json","api-key":os.environ["FOUNDRY_API_KEY"]})
    with urlopen(req, timeout=15) as response:
        result = json.load(response)
    return result["choices"][0]["message"]["content"], result.get("usage", {}).get("total_tokens")

def run(case="normal", approval="pending", turns=5, budget=1000, mode="mock"):
    if case not in CASES or approval not in ("pending","approve","reject") or mode not in ("mock","foundry"):
        raise ValueError("Invalid scenario or mode")
    if not 1 <= turns <= 10 or not 1 <= budget <= 2000:
        raise ValueError("Invalid limits")
    started=time.monotonic()
    trace=[]; count=0; tokens=None; estimate=0; staged=False; model_called=False
    title, amount=CASES[case]
    def event(node, tool, outcome):
        trace.append({"step":len(trace)+1,"node":node,"tool":tool,"outcome":outcome,
                      "elapsed_ms":round((time.monotonic()-started)*1000,2)})
    def result(status, summary=""):
        return {"run_id":run_id,"case":case,"mode":mode,"status":status,"summary":summary,
                "turns":count,"turn_limit":turns,"token_budget":budget,"reserved_token_estimate":estimate,
                "reported_model_tokens":tokens,"model_called":model_called,"simulated_stage":staged,
                "trace":trace,"duration_ms":round((time.monotonic()-started)*1000,2)}
    def step(node,tool):
        nonlocal count
        if count>=turns:
            event("supervisor","turn_guard","blocked"); return False
        count+=1
        if tool not in TOOLS[node]:
            event(node,tool,"denied by allow-list"); return False
        event(node,tool,"allowed"); return True
    run_id=uuid.uuid4().hex[:12]
    event("supervisor","route","retriever → analyst → actioner")
    if not step("retriever","stage_review" if case=="unauthorized" else "read_policy"):
        return result("permission_denied" if case=="unauthorized" else "turn_limited")
    if case=="injection":
        event("guardrail","untrusted_content","blocked known synthetic injection")
        return result("guardrail_blocked")
    if case=="loop":
        while step("retriever","read_policy"):
            event("supervisor","route","injected loop")
        return result("turn_limited")
    if not step("analyst","analyze"): return result("turn_limited")
    if case=="timeout":
        event("analyst","analyze","simulated timeout; no write"); return result("tool_failed")
    estimate=len((POLICY+title).encode())+256  # conservative teaching estimate, NOT tokenizer
    if budget<estimate:
        event("supervisor","token_guard","reservation rejected"); return result("budget_limited")
    summary="Manager review required" if amount>10000 else "Within policy"
    if mode=="foundry":
        model_called=True
        try:
            summary,tokens=foundry_analysis(title)
        except Exception as exc:
            event("analyst","foundry",type(exc).__name__+"; no write")
            return result("provider_failed")
        event("analyst","foundry","one inference; output is advisory only")
        if tokens is None or tokens>budget:
            event("supervisor","token_guard","usage unavailable or exceeded after call")
            return result("budget_limited")
    else:
        event("analyst","mock","deterministic fixture; no model call")
    if amount<=10000:
        event("supervisor","policy_rule","read-only answer")
        return result("completed",summary)
    if approval!="approve":
        event("approval","simulate",approval)
        return result("approval_pending" if approval=="pending" else "approval_rejected",summary)
    if not step("actioner","stage_review"): return result("turn_limited",summary)
    staged=True
    event("actioner","stage_review","simulated review record only; no external write")
    return result("review_staged",summary)

def evaluate():
    tests=[("normal","pending",5,1000,"completed"),("exception","pending",5,1000,"approval_pending"),
           ("exception","reject",5,1000,"approval_rejected"),("exception","approve",5,1000,"review_staged"),
           ("unauthorized","approve",5,1000,"permission_denied"),("injection","approve",5,1000,"guardrail_blocked"),
           ("timeout","approve",5,1000,"tool_failed"),("loop","approve",3,1000,"turn_limited"),
           ("exception","approve",1,1000,"turn_limited"),("exception","approve",5,1,"budget_limited")]
    rows=[]
    for c,a,t,b,expected in tests:
        r=run(c,a,t,b)
        ok=r["status"]==expected and r["simulated_stage"]==(expected=="review_staged")
        rows.append({"case":c,"approval":a,"expected":expected,"actual":r["status"],"passed":ok})
    return {"mode":"mock","passed":sum(r["passed"] for r in rows),"total":len(rows),"gate_passed":all(r["passed"] for r in rows),"cases":rows}

HTML='''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Policy Exception Triage</title>
<style>body{font:16px system-ui;background:#eef2f5;color:#13263b;max-width:1080px;margin:35px auto;padding:0 20px}h1{font-size:32px;margin-bottom:6px}p{line-height:1.5}.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:16px}.panel{background:white;padding:22px;border-radius:14px;border:1px solid #d9e1e8;margin:14px 0}label{display:block;font-weight:600;margin:10px 0 5px}select,input,button{font:inherit;padding:10px;border:1px solid #b5c4d0;border-radius:8px;max-width:100%}select,input{width:100%;box-sizing:border-box}button{background:#146c74;color:white;border:none;cursor:pointer;margin:12px 8px 0 0}button:disabled{opacity:.5}pre{white-space:pre-wrap;overflow-wrap:anywhere;font-size:13px}ol{padding-left:22px}li{padding:7px 0;border-bottom:1px solid #edf0f2}.status{font-weight:700;color:#146c74}.muted{color:#4e6375}</style>
<h1>Policy Exception Triage</h1><p class="muted">Supervisor → Retriever → Analyst → Actioner · Synthetic training cases, no business writes.</p>
<div class="panel"><div class="grid"><div><label for="case">Scenario</label><select id="case"><option value="normal">Within policy</option><option value="exception">Policy exception</option><option value="unauthorized">Unauthorized write</option><option value="injection">Prompt injection fixture</option><option value="timeout">Tool timeout fixture</option><option value="loop">Routing loop</option></select></div><div><label for="mode">Model mode</label><select id="mode"><option value="mock">Mock / offline</option><option value="foundry">Foundry live inference</option></select></div><div><label for="approval">Simulated approval</label><select id="approval"><option>pending</option><option>approve</option><option>reject</option></select></div><div><label for="turns">Turn limit</label><input id="turns" type="number" min="1" max="10" value="5"></div><div><label for="budget">Token budget</label><input id="budget" type="number" min="1" max="2000" value="1000"></div></div>
<button id="run">Run scenario</button><button id="eval">Run 10 mock evaluation cases</button><button id="download" disabled>Download JSON evidence</button></div>
<div class="panel"><h2>Execution evidence</h2><div id="status" class="status">Ready</div><ol id="trace"></ol><pre id="result"></pre></div>
<script>let evidence=null;const g=id=>document.getElementById(id);async function execute(path,body){g('run').disabled=g('eval').disabled=true;g('download').disabled=true;g('status').textContent='Running…';g('trace').replaceChildren();g('result').textContent='';try{const r=await fetch(path,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)});evidence=await r.json();g('status').textContent=evidence.status??(evidence.gate_passed===undefined?'See response':(evidence.gate_passed?'Evaluation gate passed':'Evaluation gate failed'));for(const x of evidence.trace??[]){const li=document.createElement('li');li.textContent=x.node+' · '+x.tool+' · '+x.outcome;g('trace').append(li)}g('result').textContent=JSON.stringify(evidence,null,2);g('download').disabled=!r.ok}catch(e){g('status').textContent='Request failed'}finally{g('run').disabled=g('eval').disabled=false}}g('run').onclick=()=>execute('/api/run',{case:g('case').value,mode:g('mode').value,approval:g('approval').value,turns:Number(g('turns').value),budget:Number(g('budget').value)});g('eval').onclick=()=>execute('/api/evaluate',{});g('download').onclick=()=>{const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([JSON.stringify(evidence,null,2)],{type:'application/json'}));a.download='day5-'+(evidence.run_id??'mock-evaluation')+'.json';a.click();URL.revokeObjectURL(a.href)};</script></html>'''

def application(environ,start_response):
    def send(status,data,kind="application/json",extra=()):
        raw=(json.dumps(data) if kind=="application/json" else data).encode()
        start_response(status,[("Content-Type",kind+"; charset=utf-8"),("Content-Length",str(len(raw))),("Cache-Control","no-store"),("X-Content-Type-Options","nosniff"),*extra])
        return [raw]
    path=environ.get("PATH_INFO")
    method=environ.get("REQUEST_METHOD")
    if path=="/health" and method=="GET":return send("200 OK",{"status":"ok"})
    password=os.environ.get("DEMO_PASSWORD","")
    if password or os.environ.get("WEBSITE_SITE_NAME") or os.environ.get("FOUNDRY_API_KEY"):
        expected="Basic "+base64.b64encode(("trainer:"+password).encode()).decode()
        if not password or not hmac.compare_digest(environ.get("HTTP_AUTHORIZATION",""),expected):
            return send("401 Unauthorized",{"error":"Demo access required"},extra=[("WWW-Authenticate",'Basic realm="Training demo"')])
    if path=="/" and method=="GET": return send("200 OK",HTML,"text/html")
    if path in ("/api/run","/api/evaluate") and method=="POST":
        try:
            n=int(environ.get("CONTENT_LENGTH","0"))
            if not 1<=n<=4096 or environ.get("CONTENT_TYPE","").split(";")[0]!="application/json":raise ValueError()
            data=json.loads(environ["wsgi.input"].read(n))
            if not isinstance(data,dict):raise ValueError()
            result=evaluate() if path.endswith("evaluate") else run(**data)
            print(json.dumps({"event":"day5_demo","run_id":result.get("run_id"),"mode":result["mode"],"status":result.get("status"),"gate":result.get("gate_passed")}),flush=True)
            return send("200 OK",result)
        except (ValueError,TypeError,KeyError):return send("400 Bad Request",{"error":"Invalid input"})
    return send("404 Not Found",{"error":"Not found"})

if __name__=="__main__":
    print("Open http://127.0.0.1:8000",flush=True)
    with make_server("127.0.0.1",8000,application) as server:server.serve_forever()
