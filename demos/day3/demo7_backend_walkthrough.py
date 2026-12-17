"""Demo 7 · Backend walkthrough: what happens inside one run.

Run:  python demo7_backend_walkthrough.py            (defaults to INV-1044)
      python demo7_backend_walkthrough.py INV-1043

Shows, node by node:
  * which node ran and what it ADDED to state (stream_mode="updates")
  * the exact tool-call JSON the model produced (this is what your React stream receives)
  * the checkpoints the checkpointer saved, newest first (this is how a run can pause and resume)
"""
import json
import sys

from langchain_core.messages import HumanMessage
from langgraph.checkpoint.memory import InMemorySaver

from agent_core.graph import build_graph

invoice = sys.argv[1] if len(sys.argv) > 1 else "INV-1044"  # CHANGE: try INV-1041 (clean) or INV-1043
graph = build_graph(checkpointer=InMemorySaver())
config = {"configurable": {"thread_id": "walkthrough-1"}}
inputs = {"messages": [HumanMessage(f"Check invoice {invoice} against its contract")],
          "user_id": "asha", "role": "analyst", "run_id": "walkthrough-1"}

print(f"=== Run for {invoice}: one block per node ===")
for n, update in enumerate(graph.stream(inputs, config, stream_mode="updates"), 1):
    for node, delta in update.items():
        print(f"\n[{n}] node = {node}")
        if node == "__interrupt__":
            print("    run PAUSED; payload sent to the approver:")
            print("   ", json.dumps(delta[0].value, indent=2).replace("\n", "\n    "))
            continue
        for m in delta.get("messages", []):
            if getattr(m, "tool_calls", None):
                print("    tool-call JSON from the model:")
                print("   ", json.dumps(m.tool_calls))
            elif m.type == "tool":
                print(f"    tool result ({m.name}): {m.content}")
            else:
                print(f"    model says: {m.content}")
        for row in delta.get("audit", []):
            print(f"    audit row: {json.dumps(row)}")
        if "steps" in delta:
            print(f"    steps so far: {delta['steps']}")

print("\n=== Checkpoints saved for this thread (newest first) ===")
for snap in graph.get_state_history(config):
    cp = snap.config["configurable"]["checkpoint_id"][-8:]
    print(f"  checkpoint ...{cp}  step={snap.metadata.get('step'):>2}  next={list(snap.next)}  "
          f"messages={len(snap.values.get('messages', []))}")

state = graph.get_state(config)
print(f"\nCurrent state: next={list(state.next)}  (empty = finished; ['approval'] = waiting for a manager)")
