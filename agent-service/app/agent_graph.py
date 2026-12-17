r"""Day 3 · the agent as a LangGraph StateGraph.

    START -> agent --(no tool call)--------------------------> END
               |  \--(read-only tool call)--> tools ----------> agent
               |  \--(risky tool call)-----> approval --approved--> risky_tools -> agent
               |                                       \-rejected--------------------> agent

State reducers:  messages -> add_messages (append, match by id)   audit -> operator.add (append)
Checkpoints:     SQLite file agent-service/.data/checkpoints.db, one thread per run_id.
                 (Production: swap SqliteSaver for MongoDBSaver or PostgresSaver; the graph doesn't change.)

Print the graph:   python -m app.agent_graph
Walk one run:      python -m app.agent_graph --walk "your question"
"""
import argparse
import json
import operator
import sqlite3
import time
from functools import lru_cache
from typing import Annotated, TypedDict

from langchain_core.messages import AIMessage, HumanMessage, SystemMessage, ToolMessage
from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.graph import END, START, StateGraph
from langgraph.graph.message import add_messages
from langgraph.types import interrupt
from pydantic import ValidationError

from . import audit
from .agent_model import SYSTEM_PROMPT, get_model
from .toolkit import DATA_DIR
from .tools_loader import load_tools

APPROVER_ROLES = {"manager"}            # CHANGE only if your project.yaml gives approve to another role


class AgentState(TypedDict, total=False):
    messages: Annotated[list, add_messages]
    audit: Annotated[list, operator.add]
    run_id: str
    user_id: str
    role: str
    steps: int
    approval: dict


def build_graph(checkpointer=None, project_id: str | None = None):
    project, tools, plan = load_tools(project_id)
    by_name = {t.name: t for t in tools}
    risky = project.risky_action
    max_turns = int(project.limits.get("max_turns", 8))
    model = get_model(tools, risky, plan)
    analyst_title = project.roles.get("analyst", {}).get("title", "analyst")
    system = SYSTEM_PROMPT.format(name=project.name, summary=project.summary, risky=risky, analyst=analyst_title)

    # ---------------- nodes ----------------
    def agent(state: AgentState) -> dict:
        steps = state.get("steps", 0) + 1
        if steps > max_turns:
            msg = AIMessage(content=f"Stopped: reached the turn limit of {max_turns} steps.")
            return {"messages": [msg], "steps": steps, "audit": [audit.write(state, "turn_limit", steps=steps)]}
        t0 = time.perf_counter()
        reply = model.invoke([SystemMessage(system)] + state["messages"])
        row = audit.write(state, "model_call", step=steps, planned_tools=[c["name"] for c in reply.tool_calls or []],
                          tokens=(reply.usage_metadata or {}).get("total_tokens", 0),
                          latency_ms=round((time.perf_counter() - t0) * 1000, 1))
        return {"messages": [reply], "steps": steps, "audit": [row]}

    def run_tool_calls(state: AgentState) -> dict:
        results, rows = [], []
        for c in state["messages"][-1].tool_calls:
            try:
                out = by_name[c["name"]].invoke(c["args"]) if c["name"] in by_name else json.dumps(
                    {"ok": False, "error": "UNKNOWN_TOOL", "message": f"No tool named {c['name']}"})
            except ValidationError as e:     # bad arguments go back to the model as data
                out = json.dumps({"ok": False, "error": "INVALID_ARGS", "message": e.errors()[0]["msg"]})
            except Exception as e:  # noqa: BLE001  a failing tool never crashes the run
                out = json.dumps({"ok": False, "error": "TOOL_FAILED", "message": str(e)})
            results.append(ToolMessage(content=out, name=c["name"], tool_call_id=c["id"]))
            rows.append(audit.write(state, "tool_call", tool=c["name"], args=c["args"],
                                    ok=json.loads(out).get("ok", False)))
        return {"messages": results, "audit": rows}

    def approval(state: AgentState) -> dict:
        """Nothing before interrupt() may have side effects: this node re-runs from the top on resume."""
        c = state["messages"][-1].tool_calls[0]
        decision = interrupt({"action": c["name"], "args": c["args"], "requested_by": state.get("user_id"),
                              "needs_role": sorted(APPROVER_ROLES)})
        role = str(decision.get("role", "")).lower()
        approved = decision.get("decision") == "approve" and role in APPROVER_ROLES   # RBAC check #2
        reason = decision.get("note") or ""
        if decision.get("decision") == "approve" and not approved:
            reason = f"role '{role}' is not allowed to approve"
        if decision.get("decision") == "edit" and role in APPROVER_ROLES and decision.get("edit"):
            approved = True                     # the manager changed the arguments, then approved
            c = {**c, "args": {**c["args"], **decision["edit"]}}
        row = audit.write(state, "approval_decision", action=c["name"], approver=decision.get("user_id"),
                          approver_role=role, approved=approved, reason=reason)
        update = {"approval": {"approved": approved, "approver": decision.get("user_id"), "reason": reason},
                  "audit": [row]}
        if approved and decision.get("decision") == "edit":
            update["messages"] = [AIMessage(content="", tool_calls=[c], id=state["messages"][-1].id)]
        if not approved:
            update["messages"] = [ToolMessage(content=json.dumps(
                {"ok": False, "error": "REJECTED", "message": reason or "rejected by the manager"}),
                name=c["name"], tool_call_id=c["id"])]
        return update

    # ---------------- edges ----------------
    def route_after_agent(state: AgentState) -> str:
        calls = getattr(state["messages"][-1], "tool_calls", None) or []
        if not calls:
            return END
        return "approval" if any(c["name"] == risky for c in calls) else "tools"

    def route_after_approval(state: AgentState) -> str:
        return "risky_tools" if state.get("approval", {}).get("approved") else "agent"

    g = StateGraph(AgentState)
    g.add_node("agent", agent)
    g.add_node("tools", run_tool_calls)
    g.add_node("approval", approval)
    g.add_node("risky_tools", run_tool_calls)
    g.add_edge(START, "agent")
    g.add_conditional_edges("agent", route_after_agent, ["tools", "approval", END])
    g.add_edge("tools", "agent")
    g.add_conditional_edges("approval", route_after_approval, ["risky_tools", "agent"])
    g.add_edge("risky_tools", "agent")
    return g.compile(checkpointer=checkpointer)


@lru_cache(maxsize=None)
def get_graph(project_id: str | None = None):
    """One compiled graph per process, with checkpoints on disk so runs survive a restart."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DATA_DIR / "checkpoints.db", check_same_thread=False)
    return build_graph(SqliteSaver(conn), project_id)


def initial_state(question: str, run_id: str, user_id: str, role: str) -> dict:
    return {"messages": [HumanMessage(question)], "run_id": run_id, "user_id": user_id, "role": role}


if __name__ == "__main__":
    from langgraph.checkpoint.memory import InMemorySaver

    ap = argparse.ArgumentParser()
    ap.add_argument("--walk", metavar="QUESTION", help="run one question and print each node's update")
    a = ap.parse_args()
    graph = build_graph(InMemorySaver())
    if not a.walk:
        print(graph.get_graph().draw_mermaid())
        raise SystemExit
    cfg = {"configurable": {"thread_id": "walk-1"}}
    for n, update in enumerate(graph.stream(initial_state(a.walk, "walk-1", "analyst", "analyst"), cfg,
                                            stream_mode="updates"), 1):
        for node, delta in update.items():
            if node == "__interrupt__":
                print(f"\n[{n}] PAUSED for approval: {json.dumps(delta[0].value)}")
                continue
            print(f"\n[{n}] node = {node}")
            for m in delta.get("messages", []):
                if getattr(m, "tool_calls", None):
                    print("    tool-call JSON:", json.dumps(m.tool_calls))
                elif m.type == "tool":
                    print(f"    tool result ({m.name}):", m.content[:200])
                else:
                    print("    answer:", m.content)
    print("\nCheckpoints (newest first):")
    for s in graph.get_state_history(cfg):
        print(f"  step {s.metadata.get('step'):>2}  next={list(s.next)}")
