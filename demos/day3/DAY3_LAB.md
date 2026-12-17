# Day 3 lab · Put your risky action behind a Manager (100 minutes)

**Goal:** your own project's agent runs, pauses for approval, resumes, and leaves audit rows.
You can explain one run node by node.

## Checkpoints

| Time in lab | You should have |
| --- | --- |
| 25 min | 3 domain tools for your project, each with a Pydantic schema |
| 50 min | Graph runs on your 3 sample questions in mock mode |
| 75 min | Your risky action pauses; the Manager approves; audit rows written |
| 100 min | Express approve route with RBAC, Manager queue screen, committed and tagged |

## Steps

1. **Copy the pattern.** In your repo, `projects/<your-id>/tools.py`: write 3 read-only tools and 1 write tool,
   following `agent_core/tools.py`. Each needs a Pydantic `args_schema`, a one-line description that says
   *when* to call it, and errors returned as `{"ok": false, "error": ..., "message": ...}`.
2. **Name your risky action.** Put the write tool's name in `RISKY_TOOLS` and in `project.yaml` (`risky_action`).
   Make it idempotent: the same request twice gives the same id.
3. **Run the graph.** Point `graph.py` at your tools. Run 3 questions: one that needs no write,
   one that needs the write, and one off-topic question.
4. **Walk one run.** Run the Demo 7 script on your write question. Copy the tool-call JSON for your
   write tool into `docs/day3_run_walkthrough.md`, and write one line per node.
5. **Approval and RBAC.** Run the Demo 8 flow on your project: analyst approve gets 403, manager approve resumes.
   Then kill after a read tool and resume. Note in the walkthrough that no tool ran twice.
6. **MERN side.** Add `express_approvals.js` to your Express app with your real JWT middleware and a MongoDB
   `audit` collection. Build a Manager queue page in React that lists paused runs and calls `/approve`.
7. **Commit and tag.**
   ```bash
   git add -A && git commit -m "Day 3: domain tools, approval interrupt, RBAC, audit"
   git tag day3-submit && git push && git push --tags
   ```

## Evaluated tonight (20 points)

| Points | Check |
| --- | --- |
| 4 | 3+ domain tools with Pydantic schemas and error returns |
| 3 | Write tool is idempotent and listed as risky |
| 4 | Run pauses before the write, resumes after Manager approval |
| 3 | Analyst approval refused (403) in Express AND in the agent |
| 3 | Audit rows for every model call, tool call and decision |
| 3 | Run walkthrough: one line per node, the tool-call JSON, kill-and-resume note |

No API keys or `.env` files in the repo. Mock mode is fine for the submission.
