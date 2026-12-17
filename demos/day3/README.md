# Day 3 demos (trainer) · Building custom agents

Reference project: **Invoice Compliance Agent**. An Analyst asks the agent to check an invoice;
the agent reads the invoice, finds the contract, compares terms and, if something is wrong,
asks to raise an exception ticket. The ticket is a **write**, so the run pauses until a **Manager** approves.

Everything runs in **mock mode** first: no API keys, the same result for every learner.
Set `MODE=live` in `.env` (see `.env.example`) to use Azure OpenAI with the same code.

## Setup (once, 3 minutes)

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate      macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
cd node_bridge && npm install && cd ..     # only for the MERN bridge demos
```

## Demos, in session order

| Slide topic | Demo | Command |
| --- | --- | --- |
| Agent fundamentals | 0 · chain vs ReAct loop | `python demo0_chain_vs_agent.py` |
| LangGraph core + tools done right | 6 · reference agent | `python demo6_reference_agent.py` |
| Backend walkthrough | 7 · state, tool-call JSON, checkpoints | `python demo7_backend_walkthrough.py INV-1043` |
| Human approval and RBAC | 8 · pause, 403, approve, audit, kill and resume | see below |
| The 4 endpoints | service + test | `python test_service.py` or `uvicorn service:app --port 8001` |
| MERN bridge | Express route + LangGraph.js | `cd node_bridge && npm run graph:js` |

### Demo 8 step by step

```bash
python demo8_approval_rbac.py reset
python demo8_approval_rbac.py start --invoice INV-1043 --user asha        # pauses, prints the thread id
python demo8_approval_rbac.py pending                                      # the Manager queue
python demo8_approval_rbac.py decide --thread <id> --as ravi  --role analyst --decision approve   # 403
python demo8_approval_rbac.py decide --thread <id> --as meera --role manager --decision approve   # resumes
python demo8_approval_rbac.py audit --thread <id>

# kill and resume
python demo8_approval_rbac.py start --invoice INV-1044 --kill-after compare_terms
python demo8_approval_rbac.py resume --thread <id>                          # no tool runs twice
```

### Express to agent, end to end

```bash
uvicorn service:app --port 8001                 # terminal 1
cd node_bridge && npm run bridge:express        # terminal 2 (port 4000)
curl -X POST localhost:4000/api/runs -H "content-type: application/json" \
     -d '{"question":"Check invoice INV-1043 against its contract"}'
curl -N localhost:4000/api/runs/<run_id>/stream
curl -X POST localhost:4000/api/runs/<run_id>/approve -H "x-user: meera" -H "x-role: manager" \
     -H "content-type: application/json" -d '{"decision":"approve"}'
curl -N localhost:4000/api/runs/<run_id>/stream
```

## What is in the pack

```
agent_core/
  tools.py      4 tools with Pydantic schemas, error returns, idempotent write; RISKY_TOOLS
  llm.py        mock tool-calling model (default) or Azure OpenAI (MODE=live)
  graph.py      StateGraph: agent, tools, approval (interrupt), risky_tools; reducers; audit rows
data/invoice_compliance.json   3 contracts, 4 invoices (INV-1041 and INV-1042 clean, 1043 and 1044 not)
demo0_chain_vs_agent.py        chain vs hand-written ReAct loop
demo6_reference_agent.py       the graph, three runs, tool validation and idempotency
demo7_backend_walkthrough.py   one run node by node, tool-call JSON, checkpoint history
demo8_approval_rbac.py         approval queue, RBAC, audit log, kill and resume (SQLite checkpoints)
service.py / test_service.py   the 4 fixed endpoints with server-sent events
node_bridge/                   Express approvals router (RBAC + Mongo audit) and the graph in LangGraph.js
DAY3_LAB.md                    the lab, step by step
TROUBLESHOOTING.md             fixes for common problems
```

Values you are expected to change are marked `# CHANGE` (Python) or `// CHANGE` (JavaScript).
