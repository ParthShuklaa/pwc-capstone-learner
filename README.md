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

| Day | Reference branch / learner workspace | You build | Guide |
| --- | --- | --- | --- |
| 2 | `day2` | SLM vs LLM comparison, router threshold, decision note | [DAY2_LAB.md](docs/DAY2_LAB.md) |
| 3 | `day3` | Project-specific domain tools, approval interrupt, RBAC, audit and checkpoint | [DAY3_LAB.md](docs/DAY3_LAB.md) |
| 4 | Existing Nuvepro learner branch | End-to-end tracing, 20+ domain golden cases (including 3+ injection cases), CI gate (80% or higher and zero critical failures), guardrails | [Day 4 lab](https://github.com/ParthShuklaa/pwc-ai-pilot-sessions/blob/main/day-04-tracing-evaluation-guardrails/DAY4_LAB.md) · [Submission steps](https://github.com/ParthShuklaa/pwc-ai-pilot-sessions/blob/main/day-04-tracing-evaluation-guardrails/SUBMISSION_STEPS.md) |
| 5 | `day5` (resource reference) | Supervisor + 3 specialists, per-agent permissions, turn/token limits, failure handling, React specialist steps, Azure deployment and rollback evidence (or documented access blocker) | [DAY5_LAB.md](https://github.com/ParthShuklaa/pwc-capstone-learner/blob/day5/docs/DAY5_LAB.md) · [10-item activity](https://github.com/ParthShuklaa/pwc-capstone-learner/blob/day5/activities/day5/ACTIVITY.md) |
| 6 | `day5` (panel guide); submit your own learner branch | Individual capstone demo, architecture, security, evaluation, deployment evidence and technical defence | [DAY6_PANEL.md](https://github.com/ParthShuklaa/pwc-capstone-learner/blob/day5/docs/DAY6_PANEL.md) |

**Day 5:** Saturday, 19 December 2026. **Day 6:** Monday, 21 December 2026 (individual capstone presentations; final schedule subject to programme confirmation).

### Getting the day's resources safely

- Continue on your **assigned Nuvepro learner branch** with your existing capstone. This repository's `main` is the Day 3 starter baseline, not the latest daily lab code.
- For Day 4, follow the [Day 4 learning pack](https://github.com/ParthShuklaa/pwc-ai-pilot-sessions/blob/main/day-04-tracing-evaluation-guardrails/README.md) and preserve completed lab changes. There is no separate `day4` reference branch here.
- For Day 5, follow [DAY5_LAB.md](https://github.com/ParthShuklaa/pwc-capstone-learner/blob/day5/docs/DAY5_LAB.md) to fetch only the new activity, guide and readiness-check files from `day5`. It is a resource branch, not a replacement application. Do not merge it wholesale or blindly pull this repo's `main`.
- For Day 6, use the panel guide from `day5`; no separate `day6` branch is needed. Keep the exact commit SHA of your final submission.
- If Git is unavailable, download the relevant resource pack and copy only the required new files. Preserve learner-specific code, logs, evidence, configuration and uncommitted changes. Never commit `.env` or credentials.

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
