# Capstone starter (Day 2)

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

Each morning: `git fetch && git merge origin/dayN`. Each evening by 5:00 pm: push and tag `dayN-submit`.

## Track your progress

```bash
python tools/check_progress.py --day 2
```

It runs the same checks the evaluator runs at 5:25 pm and writes `progress/PROGRESS.md`. The React **Progress** page shows the same result.

## Tests

```bash
cd agent-service && python -m pytest tests -q
cd api && npm test
cd web && npm test
```

**Start here: [INSTRUCTIONS.md](INSTRUCTIONS.md)** · [glossary](docs/GLOSSARY.md) · [troubleshooting](docs/TROUBLESHOOTING.md) · [Day 2 Colab notebook](notebooks/day2_concepts.ipynb) · [architecture and API contract](docs/ARCHITECTURE.md) · [JS to Python cheat sheet](docs/JS_PYTHON_CHEATSHEET.md)
