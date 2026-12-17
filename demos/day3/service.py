"""Day 3 · The agent service behind your Express API (the 4 fixed endpoints).

Run:   uvicorn service:app --port 8001 --reload
Test:  python test_service.py        (no server needed; uses FastAPI's TestClient)

  POST /runs                 start a run           body: {"question", "user_id", "role"}
  GET  /runs/{id}/stream     server-sent events    one event per node; ends at "paused" or "done"
  POST /runs/{id}/approve    resume a paused run   body: {"decision", "approver", "role", "note"}
  GET  /runs/{id}/trace      audit rows + checkpoint history for the trace view

Express owns the JWT. It calls this service with user_id and role only, and it ALSO checks
the role before calling /approve. This service checks again (defence in depth).
"""
from __future__ import annotations

import json
import sqlite3
import uuid

from fastapi import FastAPI, HTTPException
from fastapi.responses import StreamingResponse
from langchain_core.messages import HumanMessage
from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.types import Command
from pydantic import BaseModel, Field

from agent_core.graph import APPROVER_ROLES, build_graph

app = FastAPI(title="Invoice Compliance Agent service", version="day3")
graph = build_graph(checkpointer=SqliteSaver(sqlite3.connect("service_checkpoints.db", check_same_thread=False)))
RUNS: dict[str, dict] = {}  # run registry; in production a table or collection


class RunIn(BaseModel):
    question: str = Field(min_length=3)
    user_id: str
    role: str = "analyst"


class ApproveIn(BaseModel):
    decision: str = Field(pattern="^(approve|reject)$")
    approver: str
    role: str
    note: str = ""


def cfg(run_id: str) -> dict:
    return {"configurable": {"thread_id": run_id}}


@app.post("/runs", status_code=201)
def create_run(body: RunIn):
    run_id = f"run-{uuid.uuid4().hex[:8]}"
    RUNS[run_id] = {"status": "created", "next_input": {
        "messages": [HumanMessage(body.question)], "user_id": body.user_id, "role": body.role, "run_id": run_id}}
    return {"run_id": run_id, "stream_url": f"/runs/{run_id}/stream"}


def _sse(event: str, data: dict) -> str:
    return f"event: {event}\ndata: {json.dumps(data, default=str)}\n\n"


@app.get("/runs/{run_id}/stream")
def stream_run(run_id: str):
    run = RUNS.get(run_id)
    if not run:
        raise HTTPException(404, "unknown run")
    if run.get("next_input") is None:
        raise HTTPException(409, f"nothing to stream, run is {run['status']}")
    payload, run["next_input"], run["status"] = run["next_input"], None, "running"

    def events():
        for update in graph.stream(payload, cfg(run_id), stream_mode="updates", durability="sync"):
            for node, delta in update.items():
                if node == "__interrupt__":
                    run["status"] = "waiting_approval"
                    yield _sse("paused", {"run_id": run_id, "pending": delta[0].value})
                    return
                msgs = delta.get("messages", [])
                yield _sse("step", {
                    "node": node,
                    "tool_calls": [c for m in msgs for c in (getattr(m, "tool_calls", None) or [])],
                    "tool_results": [{"tool": m.name, "content": m.content} for m in msgs if m.type == "tool"],
                    "text": next((m.content for m in msgs if m.type == "ai" and m.content), None),
                })
        run["status"] = "done"
        final = graph.get_state(cfg(run_id)).values["messages"][-1].content
        yield _sse("done", {"run_id": run_id, "answer": final})

    return StreamingResponse(events(), media_type="text/event-stream")


@app.post("/runs/{run_id}/approve")
def approve(run_id: str, body: ApproveIn):
    run = RUNS.get(run_id)
    if not run:
        raise HTTPException(404, "unknown run")
    if body.role.lower() not in APPROVER_ROLES:
        raise HTTPException(403, f"role '{body.role}' cannot approve")
    if run["status"] != "waiting_approval":
        raise HTTPException(409, f"run is {run['status']}, not waiting for approval")
    run["next_input"] = Command(resume=body.model_dump())
    run["status"] = "approved_pending_stream" if body.decision == "approve" else "rejected_pending_stream"
    return {"run_id": run_id, "status": run["status"], "stream_url": f"/runs/{run_id}/stream"}


@app.get("/runs/{run_id}/trace")
def trace(run_id: str):
    if run_id not in RUNS:
        raise HTTPException(404, "unknown run")
    state = graph.get_state(cfg(run_id))
    history = [{"checkpoint_id": s.config["configurable"]["checkpoint_id"], "step": s.metadata.get("step"),
                "next": list(s.next)} for s in graph.get_state_history(cfg(run_id))]
    return {"run_id": run_id, "status": RUNS[run_id]["status"], "next": list(state.next),
            "audit": state.values.get("audit", []), "checkpoints": history}


@app.get("/health")
def health():
    return {"ok": True}
