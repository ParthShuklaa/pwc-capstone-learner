"""The agent service: the 4 endpoints the Express API calls. This contract stays the same all week.

  POST /runs               start a run           (Express sends question + user_id + role, never the JWT)
  GET  /runs/{id}/stream   stream each step      (server-sent events; Express passes them to React)
  POST /runs/{id}/approve  approve risky action  (unlocks on Day 3)
  GET  /runs/{id}/trace    tokens, cost, latency per step

Run it:  uvicorn app.main:app --port 8001 --reload   (from agent-service/)
JS view: FastAPI is to Python what Express is to Node; Pydantic models are like zod schemas.
"""
import json

from fastapi import FastAPI, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field

from . import config, runs
from .chain import run_chain
from .llm import LLMClient
from .project import load_project

app = FastAPI(title="Capstone agent service", version="day2")
SLM, LLM = LLMClient("slm"), LLMClient("llm")


class RunRequest(BaseModel):
    question: str = Field(min_length=3, max_length=2000)
    user_id: str = Field(min_length=1)
    role: str = Field(min_length=1)


class ApproveRequest(BaseModel):
    decision: str = Field(pattern="^(approve|reject|edit)$")
    user_id: str
    role: str
    edit: dict | None = None


@app.get("/health")
def health():
    project = load_project()
    return {"status": "ok", "mode": config.MODE, "project": project.id, "day": "day2"}


@app.get("/project")
def project_info():
    p = load_project()
    return {"id": p.id, "name": p.name, "summary": p.summary, "labels": p.label_names,
            "roles": list(p.roles.keys()), "risky_action": p.risky_action, "router": p.router}


@app.post("/runs")
def start_run(req: RunRequest):
    project = load_project()
    if req.role not in project.roles:
        raise HTTPException(403, f"Role '{req.role}' is not defined in {project.id}/project.yaml")
    run = runs.create(req.user_id, req.role, req.question)
    try:
        state = run_chain(req.question, project, SLM, LLM)
    except Exception as exc:  # keep the error visible to Express and React
        runs.update(run["run_id"], status="failed", error=str(exc))
        raise HTTPException(502, f"Run failed: {exc}")
    done = runs.update(run["run_id"], status="completed", steps=state["steps"], answer=state["answer"],
                       route=state["route"], answer_model=state["answer_model"])
    totals = _totals(done)
    return {"run_id": done["run_id"], "status": done["status"], "answer": done["answer"],
            "model": done["answer_model"], "route": done["route"], **totals}


@app.get("/runs/{run_id}/stream")
def stream_run(run_id: str):
    run = _get(run_id)

    def events():
        # Day 2 replays the finished steps. Day 3 streams them live from LangGraph.
        for step in run["steps"]:
            yield f"event: step\ndata: {json.dumps(step)}\n\n"
        yield f"event: done\ndata: {json.dumps({'status': run['status'], 'answer': run.get('answer')})}\n\n"

    return StreamingResponse(events(), media_type="text/event-stream")


@app.post("/runs/{run_id}/approve")
def approve(run_id: str, req: ApproveRequest):
    _get(run_id)
    raise HTTPException(409, "Approvals unlock on Day 3: the agent will pause before the risky action.")


@app.get("/runs/{run_id}/trace")
def trace(run_id: str):
    run = _get(run_id)
    return {"run_id": run_id, "status": run["status"], "question": run["question"], "route": run.get("route"),
            "steps": run["steps"], **_totals(run)}


def _get(run_id):
    run = runs.get(run_id)
    if not run:
        raise HTTPException(404, f"Run {run_id} not found")
    return run


def _totals(run):
    steps = run.get("steps", [])
    return {"tokens": sum(s["tokens"] for s in steps),
            "cost_usd": round(sum(s["cost_usd"] for s in steps), 6),
            "latency_ms": round(sum(s["latency_ms"] for s in steps), 1),
            "simulated": config.MODE == "mock"}
