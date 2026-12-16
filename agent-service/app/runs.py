"""In-memory run store for Day 2. Day 3 moves runs to LangGraph checkpoints in MongoDB."""
import threading
import uuid
from datetime import datetime, timezone

_runs = {}
_lock = threading.Lock()


def create(user_id: str, role: str, question: str) -> dict:
    run = {"run_id": f"run_{uuid.uuid4().hex[:10]}", "user_id": user_id, "role": role, "question": question,
           "status": "running", "created_at": datetime.now(timezone.utc).isoformat(), "steps": []}
    with _lock:
        _runs[run["run_id"]] = run
    return run


def get(run_id: str):
    with _lock:
        return _runs.get(run_id)


def update(run_id: str, **fields):
    with _lock:
        _runs[run_id].update(fields)
        return _runs[run_id]
