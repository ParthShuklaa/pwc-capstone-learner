r"""Day 3 · The reference agent as a LangGraph StateGraph (Demos 6, 7, 8).

    START -> agent --(no tool call)--------------------------> END
               |  \--(safe tool call)--> tools ---------------> agent
               |  \--(risky tool call)-> approval --approved--> risky_tools -> agent
               |                                 \-rejected--------------------> agent

State is a typed dict. Two fields use reducers:
  messages: add_messages  -> new messages are APPENDED (and matched by id), never overwrite the list
  audit:    operator.add  -> every node adds audit rows; nothing is lost
"""
from __future__ import annotations

import json
import operator
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Annotated, TypedDict

from langchain_core.messages import AIMessage, SystemMessage, ToolMessage
from langgraph.graph import END, START, StateGraph
from langgraph.graph.message import add_messages
from langgraph.types import interrupt
from pydantic import ValidationError

from .llm import SYSTEM_PROMPT, get_model
from .tools import ALL_TOOLS, RISKY_TOOLS, TOOLS_BY_NAME

MAX_STEPS = 8  # CHANGE: turn limit; stops a looping agent (Day 5 makes this per agent)
APPROVER_ROLES = {"manager"}  # CHANGE: roles allowed to approve risky actions

AUDIT_FILE = Path("audit_log.jsonl")  # stands in for the MongoDB `audit` collection in your Express app


class AgentState(TypedDict, total=False):
    messages: Annotated[list, add_messages]
    audit: Annotated[list, operator.add]
    run_id: str
    user_id: str
    role: str
    steps: int
    approval: dict


def now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def audit_row(state: AgentState, event: str, **details) -> dict:
    row = {"at": now(), "run_id": state.get("run_id", "-"), "event": event, "user_id": state.get("user_id", "?"), "role": state.get("role", "?"), **details}
    with AUDIT_FILE.open("a") as f:  # append-only, like an audit collection with no update/delete rights
        f.write(json.dumps(row) + "\n")
    return row


# ---------------- nodes ----------------
def make_agent_node(model):
    def agent(state: AgentState) -> dict:
        steps = state.get("steps", 0) + 1
        if steps > MAX_STEPS:
            msg = AIMessage(content=f"Stopped: reached the turn limit of {MAX_STEPS} steps.")
            return {"messages": [msg], "steps": steps, "audit": [audit_row(state, "turn_limit", steps=steps)]}
        t0 = time.perf_counter()
        reply = model.invoke([SystemMessage(SYSTEM_PROMPT)] + state["messages"])
        ms = round((time.perf_counter() - t0) * 1000, 1)
        planned = [c["name"] for c in (reply.tool_calls or [])]
        row = audit_row(state, "model_call", step=steps, planned_tools=planned, latency_ms=ms,
                        tokens=(reply.usage_metadata or {}).get("total_tokens"))
        return {"messages": [reply], "steps": steps, "audit": [row]}
    return agent


def _run_tool_calls(state: AgentState, calls: list[dict]) -> dict:
    results, rows = [], []
    for call in calls:
        tool = TOOLS_BY_NAME.get(call["name"])
        try:
            if tool is None:
                raise KeyError(f"Unknown tool {call['name']}")
            out = tool.invoke(call["args"])  # Pydantic validates args here
        except ValidationError as e:  # bad arguments come back to the model as data, the graph keeps running
            out = json.dumps({"ok": False, "error": "INVALID_ARGS", "message": e.errors()[0]["msg"]})
        except Exception as e:  # noqa: BLE001  any tool failure is returned, never raised
            out = json.dumps({"ok": False, "error": "TOOL_FAILED", "message": str(e)})
        results.append(ToolMessage(content=out, name=call["name"], tool_call_id=call["id"]))
        rows.append(audit_row(state, "tool_call", tool=call["name"], args=call["args"],
                              ok=json.loads(out).get("ok", False)))
    return {"messages": results, "audit": rows}


def tools(state: AgentState) -> dict:
    """Runs read-only tools straight away."""
    return _run_tool_calls(state, state["messages"][-1].tool_calls)


def approval(state: AgentState) -> dict:
    """Pauses the run until a human decides. Nothing before interrupt() should have side effects:
    LangGraph re-runs this node from the top when the run resumes."""
    call = state["messages"][-1].tool_calls[0]
    decision = interrupt({
        "action": call["name"], "args": call["args"],
        "requested_by": state.get("user_id"), "needs_role": sorted(APPROVER_ROLES),
    })
    # ---- code below runs only after resume ----
    approver_role = str(decision.get("role", "")).lower()
    approved = decision.get("decision") == "approve" and approver_role in APPROVER_ROLES
    reason = decision.get("note", "")
    if decision.get("decision") == "approve" and not approved:
        reason = f"role '{approver_role}' is not allowed to approve"  # RBAC: Analysts cannot approve
    row = audit_row(state, "approval_decision", action=call["name"], approver=decision.get("approver"),
                    approver_role=approver_role, approved=approved, reason=reason)
    update = {"approval": {"approved": approved, "approver": decision.get("approver"), "reason": reason},
              "audit": [row]}
    if not approved:  # tell the model the action did not happen, so it can explain
        update["messages"] = [ToolMessage(
            content=json.dumps({"ok": False, "error": "REJECTED", "message": reason or "rejected by the manager"}),
            name=call["name"], tool_call_id=call["id"])]
    return update


def risky_tools(state: AgentState) -> dict:
    """Runs the write tool only after approval."""
    return _run_tool_calls(state, state["messages"][-1].tool_calls)


# ---------------- edges ----------------
def route_after_agent(state: AgentState) -> str:
    last = state["messages"][-1]
    calls = getattr(last, "tool_calls", None) or []
    if not calls:
        return END
    if any(c["name"] in RISKY_TOOLS for c in calls):
        return "approval"
    return "tools"


def route_after_approval(state: AgentState) -> str:
    return "risky_tools" if state.get("approval", {}).get("approved") else "agent"


def build_graph(checkpointer=None, model=None):
    model = model or get_model(ALL_TOOLS)
    g = StateGraph(AgentState)
    g.add_node("agent", make_agent_node(model))
    g.add_node("tools", tools)
    g.add_node("approval", approval)
    g.add_node("risky_tools", risky_tools)
    g.add_edge(START, "agent")
    g.add_conditional_edges("agent", route_after_agent, ["tools", "approval", END])
    g.add_edge("tools", "agent")
    g.add_conditional_edges("approval", route_after_approval, ["risky_tools", "agent"])
    g.add_edge("risky_tools", "agent")
    return g.compile(checkpointer=checkpointer)
