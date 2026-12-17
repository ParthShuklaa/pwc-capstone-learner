"""Demo 8 · Human approval, RBAC, audit log, kill and resume.

The checkpoint lives in a SQLite file (checkpoints.db), so EVERY command below is a new process.
That is the point: the run survives the process ending, exactly like a server restart.

Walkthrough (run in order):
  python demo8_approval_rbac.py start   --invoice INV-1043 --user asha
  python demo8_approval_rbac.py pending
  python demo8_approval_rbac.py decide  --thread <id> --as ravi --role analyst --decision approve   # 403, RBAC
  python demo8_approval_rbac.py decide  --thread <id> --as meera --role manager --decision approve  # resumes
  python demo8_approval_rbac.py audit   --thread <id>

Kill and resume:
  python demo8_approval_rbac.py start  --invoice INV-1044 --user asha --kill-after compare_terms
  python demo8_approval_rbac.py resume --thread <id>          # carries on from the last checkpoint

Reset everything:
  python demo8_approval_rbac.py reset
"""
import argparse
import json
import os
import sqlite3
import uuid
from pathlib import Path

from langchain_core.messages import HumanMessage
from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.types import Command

from agent_core.graph import APPROVER_ROLES, AUDIT_FILE, build_graph

DB = Path("checkpoints.db")
RUNS = Path("runs.json")  # tiny run registry; in your app this is a `runs` collection in MongoDB


def load_runs() -> dict:
    return json.loads(RUNS.read_text()) if RUNS.exists() else {}


def save_run(thread: str, **fields):
    runs = load_runs()
    runs.setdefault(thread, {}).update(fields)
    RUNS.write_text(json.dumps(runs, indent=2))


def open_graph():
    conn = sqlite3.connect(DB, check_same_thread=False)
    return build_graph(checkpointer=SqliteSaver(conn))


def drive(graph, payload, config, kill_after=None):
    """Stream a run; print each node; optionally kill the process after a tool runs.
    durability="sync" writes each checkpoint before the next node starts, so a crash loses nothing."""
    for update in graph.stream(payload, config, stream_mode="updates", durability="sync"):
        for node, delta in update.items():
            if node == "__interrupt__":
                p = delta[0].value
                print(f"  PAUSED -> needs {p['needs_role']} to approve {p['action']} {json.dumps(p['args'])}")
                return "waiting_approval"
            tools_run = [r.get("tool") for r in delta.get("audit", []) if r["event"] == "tool_call"]
            print(f"  node {node:<12} {('tools: ' + ', '.join(tools_run)) if tools_run else ''}")
            if kill_after and kill_after in tools_run:
                print(f"  !! simulating a crash right after {kill_after} (os._exit). Run `resume` next.")
                os._exit(1)
    final = graph.get_state(config).values["messages"][-1].content
    print(f"  DONE -> {final}")
    return "done"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["start", "pending", "decide", "resume", "audit", "reset"])
    ap.add_argument("--invoice", default="INV-1043")  # CHANGE: any invoice id from data/
    ap.add_argument("--user", default="asha")
    ap.add_argument("--thread")
    ap.add_argument("--as", dest="approver", default="meera")
    ap.add_argument("--role", default="manager")
    ap.add_argument("--decision", choices=["approve", "reject"], default="approve")
    ap.add_argument("--note", default="")
    ap.add_argument("--kill-after", help="tool name after which the process is killed")
    a = ap.parse_args()

    if a.cmd == "reset":
        for f in (DB, RUNS, AUDIT_FILE):
            f.unlink(missing_ok=True)
        print("Reset: checkpoints, runs and audit log removed.")
        return

    graph = open_graph()

    if a.cmd == "start":
        thread = f"run-{uuid.uuid4().hex[:6]}"
        config = {"configurable": {"thread_id": thread}}
        save_run(thread, invoice=a.invoice, requested_by=a.user, status="running")
        print(f"Started {thread} for {a.invoice} as analyst '{a.user}'")
        status = drive(graph, {"messages": [HumanMessage(f"Check invoice {a.invoice} against its contract")],
                               "user_id": a.user, "role": "analyst", "run_id": thread}, config, a.kill_after)
        save_run(thread, status=status)
        print(f"Thread id: {thread}")

    elif a.cmd == "pending":
        waiting = {t: r for t, r in load_runs().items() if r.get("status") == "waiting_approval"}
        print("Manager queue:" if waiting else "Manager queue is empty.")
        for t, r in waiting.items():
            p = graph.get_state({"configurable": {"thread_id": t}}).tasks[0].interrupts[0].value
            print(f"  {t}  {r['invoice']}  by {r['requested_by']}  wants {p['action']}: {p['args']['reason']}")

    elif a.cmd == "decide":
        # RBAC check #1, at the API edge (Express in your app): wrong role never reaches the agent
        if a.role.lower() not in APPROVER_ROLES:
            print(f"403 Forbidden: role '{a.role}' cannot approve. Needs one of {sorted(APPROVER_ROLES)}.")
            from agent_core.graph import audit_row
            audit_row({"user_id": a.approver, "role": a.role, "run_id": a.thread}, "approval_denied_rbac")
            return
        config = {"configurable": {"thread_id": a.thread}}
        print(f"{a.approver} ({a.role}) -> {a.decision} on {a.thread}")
        # RBAC check #2 runs again inside the approval node (defence in depth)
        status = drive(graph, Command(resume={"decision": a.decision, "approver": a.approver,
                                              "role": a.role, "note": a.note}), config)
        save_run(a.thread, status=status, decided_by=a.approver)

    elif a.cmd == "resume":
        config = {"configurable": {"thread_id": a.thread}}
        snap = graph.get_state(config)
        if not snap.next:
            print(f"Nothing to resume for {a.thread}: it finished, or the thread id is wrong.")
            return
        print(f"Resuming {a.thread} from checkpoint; next node = {list(snap.next)}")
        status = drive(graph, None, config)  # None = carry on from the saved checkpoint
        save_run(a.thread, status=status)

    elif a.cmd == "audit":
        rows = [json.loads(line) for line in AUDIT_FILE.read_text().splitlines()] if AUDIT_FILE.exists() else []
        rows = [r for r in rows if not a.thread or r.get("run_id") == a.thread]
        print(f"Audit log ({AUDIT_FILE}): {len(rows)} rows" + (f" for {a.thread}" if a.thread else ""))
        for r in rows:
            extra = {k: v for k, v in r.items() if k not in ("at", "run_id", "event", "user_id", "role")}
            print(f"  {r['at']}  {r['event']:<20} {r['user_id']:<6} {r['role']:<8} {json.dumps(extra)}")


if __name__ == "__main__":
    main()
