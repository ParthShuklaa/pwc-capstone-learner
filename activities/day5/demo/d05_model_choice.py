"""Fixture comparison, not real model performance; optional endpoint adapter."""
import json, time, os
from urllib.request import Request,urlopen
def invoke(endpoint,model,key,text):
    req=Request(endpoint.rstrip("/")+"/chat/completions",data=json.dumps({"model":model,"messages":[{"role":"user","content":text}],"max_tokens":40}).encode(),headers={"Content-Type":"application/json","Authorization":"Bearer "+key})
    start=time.perf_counter()
    with urlopen(req,timeout=20) as r:payload=json.load(r)
    return {"answer":payload["choices"][0]["message"]["content"],"usage":payload.get("usage"),"ms":round((time.perf_counter()-start)*1000)}
def fixtures():
    # Synthetic results solely to rehearse the decision method.
    data=[{"case":i,"complex":i>=12,"slm_ok":i not in (8,12,13,14,15,16,17),"llm_ok":i!=19} for i in range(20)]
    for label,chosen in [("SLM",[x["slm_ok"] for x in data]),("LLM",[x["llm_ok"] for x in data]),("router",[x["llm_ok"] if x["complex"] else x["slm_ok"] for x in data])]:
        print(label,sum(chosen),"/20", "fixture; real latency/cost not measured")
if __name__=="__main__":
    fixtures()
    if os.getenv("LIVE_MODEL_URL"):
        print(invoke(os.environ["LIVE_MODEL_URL"],os.environ["LIVE_MODEL_ID"],os.environ["LIVE_MODEL_KEY"],"Classify synthetic invoice: routine or exception."))
