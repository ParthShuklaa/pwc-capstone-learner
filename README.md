# Capstone starter (Day 3)

> **Learners: start here.** Click **Fork** (not "Use this template") to make your own copy named `pwc-<your-learner-id>`, so `git merge upstream/dayN` works every morning, then read [docs/CAPSTONE_BLUEPRINT.md](docs/CAPSTONE_BLUEPRINT.md): the common blueprint for all 11 projects. Today's steps: [docs/DAY3_LAB.md](docs/DAY3_LAB.md) (Day 2: [docs/DAY2_LAB.md](docs/DAY2_LAB.md)).

One starter for all 11 capstones. Python runs only the agent service; your MERN app (React + Express) owns the product.

```
React (web/)  ->  Express (api/)  ->  FastAPI agent (agent-service/)  ->  Models (Azure OpenAI, vLLM SLM)
                  JWT, RBAC, audit      router, chain, later LangGraph
```

Everything runs in **mock mode** first: no API keys, simulated latency and cost. Switch to `MODE=live` when your keys and the vLLM endpoint are ready.

## Quick start (3 terminals)

```bash
cp .env.example .env          # then set PROJECT to your project id

# Terminal 1: agent service (Python)
cd agent-service
python -m venv .venv && source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --port 8001 --reload

# Terminal 2: API (Node)
cd api && npm install && npm run dev

# Terminal 3: web (React)
cd web && npm install && npm run dev       # open http://localhost:5173
```

Log in as `analyst / analyst123` or `manager / manager123`.

In GitHub Codespaces the `.devcontainer` installs Python and Node for you. Run `docker compose up` to start everything in containers instead.

## Your project

Pick one folder in `projects/` and set `PROJECT=<id>` in `.env`. Your work lives in `projects/<id>/`, which is never overwritten when you merge the next day's branch.

## Day by day

| Day | Branch | You build | Guide |
| --- | --- | --- | --- |
| 2 | `day2` | SLM vs LLM comparison, router threshold, decision note | [docs/DAY2_LAB.md](docs/DAY2_LAB.md) |
| 3 | `day3` | Domain tools, approval before the risky action, RBAC, audit | [docs/DAY3_LAB.md](docs/DAY3_LAB.md) |
| 4 | `day4` | Tracing, 20 golden cases, CI gate, guardrails | arrives with the branch |
| 5 | `day5` | Supervisor + 3 specialists, limits, deploy to Azure | arrives with the branch |
| 6 | `day6` | Evidence and panel | arrives with the branch |

Each morning, get the day's code (the `main` branch always has today's boilerplate):
- **With git:** `git pull upstream main` (or `git fetch upstream && git merge upstream/dayN`)
- **No git in the lab:** Code → Download ZIP from this repo, unzip, and copy it over your folder.
  Keep your own `.env`, `projects/<your-id>/`, `docs/`, `reports/`, `ai-log/` and `progress/DAILY_LOG.md`.

Each evening by 5:00 pm, commit, tag `dayN-submit` and push to your fork (see below). **Your project's own guide:** `projects/<your-id>/README.md`.

## Track your progress

```bash
python tools/check_progress.py --day 2
```

It runs the same checks the evaluator runs at 5:25 pm and writes `progress/PROGRESS.md`. The React **Progress** page shows the same result.

## Share today's progress (push to your fork)

1. Fill in today's section of `progress/DAILY_LOG.md` and `ai-log/day-N.md`.
2. Commit, tag and push (from the repo's top folder):

```bash
python tools/check_progress.py --day 3                   # CHANGE: today's day
git add -A && git commit -m "Day 3: domain tools, approval interrupt, RBAC, audit"
git tag day3-submit && git push origin main --tags        # CHANGE: dayN-submit
```

The evaluator reads every fork named `pwc-l0X` at 5:15 pm, so all your days build up in one history.

**Your progress PR (open once):** on your fork click **Contribute → Open pull request** into this repo's `main`, title it `L05 · it-service-desk` (your ID and project), and keep it open all week. Each push updates it, CI runs your day checks, and the run summary shows your score. Never merge it.

**Lab blocks `git push`?** Make a zip instead and upload it in the form, then push when you can:

```bash
python tools/make_submission.py --day 3 --learner L05    # CHANGE: today's day and your learner ID
```

It refreshes `progress/PROGRESS.md`, leaves out `.env`, `.venv`, `node_modules` and `.git`, warns about keys, and adds `SUBMISSION.txt`.

## Tests

```bash
cd agent-service && python -m pytest tests -q
cd api && npm test
cd web && npm test
```

**Start here: [INSTRUCTIONS.md](INSTRUCTIONS.md)** · [glossary](docs/GLOSSARY.md) · [troubleshooting](docs/TROUBLESHOOTING.md) · [Day 2 Colab notebook](notebooks/day2_concepts.ipynb) · [architecture and API contract](docs/ARCHITECTURE.md) · [JS to Python cheat sheet](docs/JS_PYTHON_CHEATSHEET.md)
