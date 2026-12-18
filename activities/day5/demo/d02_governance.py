from engine import Engine
import tempfile, pathlib
with tempfile.TemporaryDirectory() as td:
    p=str(pathlib.Path(td)/"state.db");e=Engine(p);s=e.start(85000);i=s["id"];e.db.close()
    e=Engine(p)
    for actor,role in [("analyst-1","analyst"),("analyst-1","manager")]:
        try:e.decide(i,actor,role,True);raise AssertionError("bypass")
        except PermissionError:pass
    assert e.count(i)==0
    e.decide(i,"manager-2","manager",True);e.decide(i,"manager-2","manager",True)
    assert e.count(i)==1
    r=e.start(85000);e.decide(r["id"],"manager-2","manager",False);assert e.count(r["id"])==0
    assert e.start(85000,fault="forbidden")["status"]=="blocked"
    print("PASS: restart, role, self-approval, duplicate, rejection, allowlist")
