# Capstone starter (Day 3)

> **Learners: start here.** Work in the lab copy of this repo, https://github.com/nuveprogithub1796465779388_Nuvepro/pwc-capstone-lab, on your own branch `learner/l0X`. Your project's guide: `projects/<your-id>/README.md`. Then read [docs/CAPSTONE_BLUEPRINT.md](docs/CAPSTONE_BLUEPRINT.md). Today's steps: [docs/DAY3_LAB.md](docs/DAY3_LAB.md).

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
- **With git:** on your branch, `git pull origin main`
- **No git in the lab:** Code → Download ZIP from this repo, unzip, and copy it over your folder.
  Keep your own `.env`, `projects/<your-id>/`, `docs/`, `reports/`, `ai-log/` and `progress/DAILY_LOG.md`.

Each evening by 5:00 pm, commit, tag `dayN-submit` and push to your fork (see below). **Your project's own guide:** `projects/<your-id>/README.md`.

## Track your progress

```bash
python tools/check_progress.py --day 2
```

It runs the same checks the evaluator runs at 5:25 pm and writes `progress/PROGRESS.md`. The React **Progress** page shows the same result.

## Share today's progress (push your branch)

1. Fill in today's section of `progress/DAILY_LOG.md` and `ai-log/day-N.md`.
2. Commit, tag and push your own branch in the lab repo:

```bash
python tools/check_progress.py --day 3                    # CHANGE: today's day
git add -A && git commit -m "Day 3: domain tools, approval interrupt, RBAC, audit"
git tag day3-l05-submit && git push origin learner/l05 --tags   # CHANGE: your ID and the day
```

**Lab blocks `git push`?** Make a zip instead and upload it in the form, then push when you can:

```bash
python tools/make_submission.py --day 3 --learner L05    # CHANGE: today's day and your learner ID
```

## Tests

```bash
cd agent-service && python -m pytest tests -q
cd api && npm test
cd web && npm test
```

**Start here: [INSTRUCTIONS.md](INSTRUCTIONS.md)** · [glossary](docs/GLOSSARY.md) · [troubleshooting](docs/TROUBLESHOOTING.md) · [Day 2 Colab notebook](notebooks/day2_concepts.ipynb) · [architecture and API contract](docs/ARCHITECTURE.md) · [JS to Python cheat sheet](docs/JS_PYTHON_CHEATSHEET.md)
