# Day 3 lab · Custom agents, approval and RBAC

Follow these steps in your repo. Each part matches a section of the Day 3 deck and a Colab notebook (links: https://github.com/ParthShuklaa/pwc-ai-pilot-sessions/tree/main/day-03-custom-agents).
Everything works in **mock mode** first (no keys). Values you are expected to change are marked `# CHANGE` (Python) or `// CHANGE` (JavaScript).

**By 5:00 pm:** your agent uses your project's tools, pauses before your risky action, a Manager can approve it, an Analyst gets 403, and every step is in the audit log.

| Deck section | Notebook | What you do in your repo |
| --- | --- | --- |
| Day 2 fixes | | Step 0 |
| Agent fundamentals | NB1 | Step 1 |
| LangGraph core | NB2 | Steps 2 and 3 |
| Tools done right | NB2 | Step 4 |
| Backend walkthrough | NB3 | Step 5 |
| Human approval and RBAC | NB4 | Steps 6 to 9 |
| LangChain vs LangGraph | | Step 10 (one sentence) |
| Lab and wrap-up | | Steps 11 and 12 |

---

## Step 0 · Get today's code (9:30, 10 minutes)

```bash
cd <your repo>
git status                                    # must be clean; commit or stash first
git fetch upstream                            # upstream = ParthShuklaa/pwc-capstone-learner
git merge upstream/day3 -m "Merge day3"
git log --oneline | head -3                   # your commits plus "Merge day3"
git check-ignore .env                          # must print .env
```

If you have no `upstream` remote yet:
`git remote add upstream https://github.com/ParthShuklaa/pwc-capstone-learner.git`

No git, or the lab blocks it: on https://github.com/ParthShuklaa/pwc-capstone-learner click **Code → Download ZIP** (`main` has today's code), unzip it and copy it over your folder.
Keep your own `.env`, `projects/<your-id>/`, `docs/`, `reports/`, `ai-log/` and `progress/DAILY_LOG.md`.
Check your project id in `.env`: `PROJECT=<your project id>` (L02 audit-evidence, L03 expense-policy, L04 vendor-onboarding, L05 it-service-desk, L06 contract-clause-risk, L07 hr-policy-leave, L08 cloud-cost, L09 regulatory-tracker, L10 sales-proposal, L11 incident-postmortem).

Install the new Python packages:

```bash
cd agent-service
source .venv/bin/activate                     # Windows: .venv\Scripts\Activate.ps1
pip install -r requirements.txt               # adds langgraph and langgraph-checkpoint-sqlite
```

**What the day3 merge adds**

| File | What it is |
| --- | --- |
| `agent-service/app/agent_graph.py` | The LangGraph agent: agent, tools, approval (interrupt), risky_tools; SQLite checkpoints |
| `agent-service/app/agent_model.py` | Mock tool-calling model (default) or your live model (`MODE=live`) |
| `agent-service/app/toolkit.py` | Helpers for tools: knowledge-base search, errors as data, idempotent action log |
| `agent-service/app/audit.py` | Append-only audit log: `agent-service/.data/audit.jsonl` |
| `agent-service/app/main.py` | The same 4 endpoints, now backed by the agent; approve works |
| `projects/<id>/tools.py` | **Yours.** 3 read-only tools and 1 risky tool for your project, working from the start |
| `agent-service/tests/day3/` | Tonight's automated checks |
| `api/src/routes/approvals.js` | `GET /api/approvals`: the Manager queue (managers only) |
| `web/src/pages/ManagerQueue.jsx` | Approval queue with Approve and Reject |
| `docs/DAY3_LAB.md` | The lab, step by step, with the rubric |
| `demos/day3/` | The trainer demos (Demos 0, 6, 7, 8) |

## Step 1 · See the ReAct loop (Agent fundamentals, NB1)

Start the three terminals as on Day 2 (agent on 8001, API on 4000, web on 5173). Log in as `analyst / analyst123`.

1. Ask a read-only question from `projects/<id>/questions.jsonl`. The answer card now says **Answered by AGENT**, and the steps list shows each tool call.
2. Open http://localhost:8001/docs, run `GET /runs/{id}/trace` for that run, and find the `tool_calls` in the steps. That JSON is what the model sent.

Check: you can say which tool ran first and why.

## Step 2 · Read the graph (LangGraph core, NB2)

Open `agent-service/app/agent_graph.py` and find:

- `AgentState`: the state, with reducers on `messages` (`add_messages`) and `audit` (`operator.add`)
- the four nodes: `agent`, `tools`, `approval`, `risky_tools`
- `route_after_agent`: no tool call → END; risky tool → approval; otherwise → tools

Print the graph:

```bash
cd agent-service
python -m app.agent_graph                      # prints the Mermaid graph; paste into https://mermaid.live
```

## Step 3 · Check your project's settings

In `projects/<id>/project.yaml`, check `risky_action` and `tools`. The **last tool is the risky one** and must match `risky_action` exactly.

```yaml
risky_action: create_exception_ticket          # CHANGE only if your risky action differs
tools: [search_contracts, get_invoice, compare_terms, create_exception_ticket]
```

## Step 4 · Make the tools yours (Tools done right, NB2)

Open `projects/<id>/tools.py`. It already runs: each tool has a Pydantic input schema, returns errors as data and searches your `kb.jsonl`. Change it for your domain:

1. **Descriptions:** rewrite each tool's docstring to say what it does *and when to call it*, in your domain's words. (Reviewer check 8.)
2. **Validation:** add one `field_validator` that rejects a badly formed id (the reference project rejects ids not starting with `INV-`).
3. **Real logic in the check tool:** make your third tool decide from data, not keywords (see `projects/invoice-compliance/tools.py`, `compare_terms`).
4. **Idempotent write:** keep `toolkit.record_action(...)`, which returns the same id for the same request.
5. **No PII to the model:** drop any field listed in `pii_fields` before returning.

Run the tool tests:

```bash
cd agent-service && pytest tests/day3 -q -k "tools"
```

## Step 5 · Walk one run (Backend walkthrough, NB3)

```bash
cd agent-service
python -m app.agent_graph --walk "<a question from your project that needs the risky action>"
```

It prints one block per node: what the node added to state, the tool-call JSON and the checkpoints. Copy it into `docs/day3_run_walkthrough.md` and write one line per node in your own words. (Rubric: 3 points.)

## Step 6 · Pause before the risky action (Human approval, NB4)

In the app, as the **analyst**, ask a question that needs your risky action. The answer card shows **Waiting for a manager** and the proposed action. The run is paused at `interrupt()` and saved in `agent-service/.data/checkpoints.db`.

## Step 7 · RBAC: Analyst refused, Manager approves

1. Still as the analyst, try the approve call from `api.http` (or Postman): `POST /api/runs/<run_id>/approve` → **403** from Express.
2. Log out, log in as `manager / manager123`, open **Approval queue**, check the proposed action and press **Approve**. The run resumes and the answer shows the ticket or action id.
3. Try **Reject** on a second run: the agent explains that nothing was done.

The agent checks the role again inside the `approval` node, so a call that skips Express is still refused.

## Step 8 · Audit log

```bash
cd agent-service
python -m app.audit --run <run_id>             # every model call, tool call and decision for one run
```

Each row has time, run_id, user, role and event. (Reviewer check 6.)

## Step 9 · Kill and resume

1. Start a run that needs approval (it pauses).
2. Stop the agent service (Ctrl+C) and start it again.
3. As the manager, approve it. It resumes from the checkpoint and no tool runs twice. Note this in your walkthrough. (Reviewer check 7.)

## Step 10 · Justify the framework (LangChain vs LangGraph)

Add one sentence to `docs/day3_run_walkthrough.md`: why your project needs LangGraph (or would be fine as a chain).

Stretch for MERN learners: port your graph to LangGraph.js using `demos/day3/node_bridge/langgraph_js_agent.mjs` as the pattern.

## Step 11 · Check your score

```bash
python tools/check_progress.py --day 3
```

The Progress page shows the same result.

| Points | Check |
| --- | --- |
| 4 | 3+ domain tools with Pydantic schemas and error returns |
| 3 | Write tool is idempotent and listed as risky |
| 4 | Run pauses before the write, resumes after Manager approval |
| 3 | Analyst refused in Express and in the agent |
| 3 | Audit rows for every model call, tool call and decision |
| 3 | Walkthrough: a line per node, tool-call JSON, kill-and-resume note |

## Step 12 · Push your progress by 5:00 pm

1. Fill in the Day 3 section of `progress/DAILY_LOG.md` and `ai-log/day-3.md`.
2. Commit, tag and push to your fork (`pwc-<your-id>`):

```bash
git add -A && git commit -m "Day 3: domain tools, approval interrupt, RBAC, audit"
git tag day3-submit && git push origin main --tags
```

No fork yet? Follow "Set up your repo" in `projects/<your-id>/README.md` first.

**Lab blocks `git push`?** Run `python tools/make_submission.py --day 3 --learner L05` (your own ID), fix any `!` warnings, and upload `submissions/pwc-<id>-<project>-day3.zip` in the form.

Never commit `.env` or anything under `agent-service/.data/`.

---

Stuck? See [TROUBLESHOOTING.md](TROUBLESHOOTING.md) and the Day 3 troubleshooting table in the session repo.
