"""Demo 6 · LangGraph core + tools done right: the reference capstone agent.

Run:  python demo6_reference_agent.py

Shows:
  1. The graph (nodes, edges, conditional edges) as a Mermaid diagram you can paste into mermaid.live
  2. Three questions: a compliant invoice, a contract question, and a non-compliant invoice
     (the last one pauses before the write tool; Demo 8 handles the approval)
  3. Tools done right: bad arguments come back as data, and the write is idempotent
"""
import json

from langchain_core.messages import HumanMessage
from langgraph.checkpoint.memory import InMemorySaver

from agent_core.graph import build_graph
from agent_core.tools import create_exception_ticket, get_invoice

graph = build_graph(checkpointer=InMemorySaver())

print("=== 1. The graph (paste into https://mermaid.live) ===")
print(graph.get_graph().draw_mermaid())

QUESTIONS = [  # CHANGE: add your own project's questions
    "Check invoice INV-1041 against its contract",
    "What are Fabrikam's contract terms?",
    "Check invoice INV-1043 against its contract",
]

print("=== 2. Runs ===")
for i, q in enumerate(QUESTIONS, 1):
    config = {"configurable": {"thread_id": f"demo6-{i}"}}
    result = graph.invoke({"messages": [HumanMessage(q)], "user_id": "asha", "role": "analyst"}, config)
    tools_used = [r["tool"] for r in result["audit"] if r["event"] == "tool_call"]
    print(f"\nQ{i}: {q}")
    print(f"   tools used : {tools_used}")
    if "__interrupt__" in result:
        pending = result["__interrupt__"][0].value
        print(f"   PAUSED     : waiting for a {pending['needs_role'][0]} to approve {pending['action']}")
        print(f"   args       : {json.dumps(pending['args'])}")
    else:
        print(f"   answer     : {result['messages'][-1].content}")

print("\n=== 3. Tools done right ===")
print("Bad id      :", get_invoice.invoke({"invoice_id": "INV-9999"}))
try:
    get_invoice.invoke({"invoice_id": "1043"})
except Exception as e:  # inside the graph this becomes an INVALID_ARGS ToolMessage, never a crash
    msg = e.errors()[0]["msg"] if hasattr(e, "errors") else str(e)
    print("Bad format  : rejected by Pydantic ->", type(e).__name__, "-", msg)
args = {"invoice_id": "INV-1044", "reason": "late fee not allowed by contract C-201", "severity": "low"}
print("Ticket once :", create_exception_ticket.invoke(args))
print("Ticket twice:", create_exception_ticket.invoke(args), "<- same ticket, duplicate=true (idempotent)")
