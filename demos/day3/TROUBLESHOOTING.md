# Day 3 troubleshooting

| You see | Fix |
| --- | --- |
| `ModuleNotFoundError: agent_core` | Run commands from the pack's top folder, not from inside `agent_core/` |
| `ModuleNotFoundError: langgraph` | Activate `.venv`, then `pip install -r requirements.txt` |
| Paused run cannot be resumed, state is empty | No checkpointer: `build_graph(checkpointer=InMemorySaver())` (or `SqliteSaver`) and pass a `thread_id` |
| Run never pauses | The tool name in `RISKY_TOOLS` must match the `@tool("...")` name exactly |
| Resume starts from the beginning | Use the same `thread_id`, and pass `None` (resume) or `Command(resume=...)`, not a new message |
| Code before `interrupt()` ran twice | Expected: the node re-runs on resume. Keep writes after `interrupt()` or in the next node |
| `GraphRecursionError` | The agent loops: check the stop condition and `MAX_STEPS`; tool errors must be readable |
| Tool crashes the graph | Return errors as JSON from the tool; never raise to the model |
| Approve returns 409 | The run is not paused: stream it first, or it already finished |
| Approve returns 403 as manager | Express role and Python `APPROVER_ROLES` must use the same spelling |
| React gets nothing from `/stream` | Express must not buffer SSE: set `content-type: text/event-stream`, write chunks as they arrive |
| `database is locked` (SQLite) | Close other demo processes, or run `python demo8_approval_rbac.py reset` |
| PowerShell: scripts disabled | `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` |
