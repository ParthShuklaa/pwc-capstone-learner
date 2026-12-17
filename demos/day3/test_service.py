"""Calls the 4 endpoints in order, exactly as Express would. No server needed.

Run:  python test_service.py
"""
from fastapi.testclient import TestClient

from service import app

c = TestClient(app)


def show_stream(url: str):
    with c.stream("GET", url) as r:
        for line in r.iter_lines():
            if line.startswith("event:"):
                event = line.split(":", 1)[1].strip()
            elif line.startswith("data:"):
                print(f"   SSE {event:<6} {line[5:].strip()[:150]}")


print("1. POST /runs")
run = c.post("/runs", json={"question": "Check invoice INV-1043 against its contract",  # CHANGE: your question
                            "user_id": "asha", "role": "analyst"}).json()
print("  ", run)

print("2. GET /runs/{id}/stream  (runs until the approval pause)")
show_stream(run["stream_url"])

print("3a. POST /runs/{id}/approve as an analyst -> expect 403")
r = c.post(f"/runs/{run['run_id']}/approve", json={"decision": "approve", "approver": "ravi", "role": "analyst"})
print("  ", r.status_code, r.json())

print("3b. POST /runs/{id}/approve as a manager -> 200, then stream again to resume")
r = c.post(f"/runs/{run['run_id']}/approve", json={"decision": "approve", "approver": "meera", "role": "manager"})
print("  ", r.status_code, r.json())
show_stream(run["stream_url"])

print("4. GET /runs/{id}/trace")
t = c.get(f"/runs/{run['run_id']}/trace").json()
print(f"   status={t['status']} audit_rows={len(t['audit'])} checkpoints={len(t['checkpoints'])}")
for row in t["audit"]:
    print(f"   {row['event']:<18} {row.get('tool') or row.get('planned_tools') or row.get('approver', '')}")
