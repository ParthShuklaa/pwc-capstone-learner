from engine import Engine
import json
e=Engine();s=e.start(75000);print(json.dumps(s,indent=2));print("TRACE",e.trace(s["id"]))
assert s["visited"]==["supervisor","retriever","analyst","actioner"]
assert s["status"]=="awaiting_approval" and e.count(s["id"])==0
print("PASS: governed route")
