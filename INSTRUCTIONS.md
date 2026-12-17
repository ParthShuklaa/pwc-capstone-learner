# How to use this repo

This repo is the **capstone starter** for the PwC Full-Stack AI pilot (Days 2–6). Every learner builds the same core system: a MERN app (React + Express) that calls a Python agent service over 4 fixed endpoints. They each work on one of 11 projects.

Two audiences: **trainer** (sections 1–4) and **learner** (sections 5–8).

---

## 1. Trainer: one-time setup (before Day 2)

1. **Make this repo a template.** On GitHub: Settings → General → tick *Template repository*.
2. **Create one private repo per learner** from the template: *Use this template* → owner = the cohort org or your account → name `pwc-<learner-id>` (for example `pwc-l01`) → Private. Leave *Include all branches* **unticked**, so the `trainer-pack` branch is not copied.
3. **Add each learner** as a collaborator on their own repo only.
4. **Assign projects.** Give each learner one project id from `projects/`, and record learner → repo → project id in the evaluator's `roster.csv`.
5. **Lab environment.** Either open each repo in GitHub Codespaces (the `.devcontainer` installs Python 3.12, Node 22 and all packages), or use the lab VM with Python 3.11+ and Node 20+.
6. **Models for live mode.** Start vLLM on the GPU VM before class:
   `vllm serve microsoft/Phi-3-mini-4k-instruct --port 8000 --api-key lab-key`
   Fallback with no GPU: `ollama pull phi3:mini`. Have the Azure OpenAI endpoint, key and deployment name ready.
7. **Dry run.** Open one learner repo end to end in mock mode (section 5) and run `python tools/check_progress.py --day 2`.

## 2. Trainer: each morning

1. Push the day's branch to this template repo (`day3`, `day4`, ...).
2. Learners merge it (section 7). Their `projects/<id>/` folder is never overwritten.
3. Spend the first 15 minutes on the cohort's top 3 weak areas from the previous evening's evaluation.

## 3. Trainer: demos by day

Day 2 demos are in `demos/day2/README.md` (sampling, vLLM serving, Node bridge, SLM vs GPT-4o, router, LCEL chain). All run in mock mode, so a demo never fails because a key or GPU is missing. Switch to `MODE=live` once the endpoints are confirmed.

## 4. Trainer: evaluation

- Learners push and tag `dayN-submit` by 5:00 pm.
- The evaluator runs at 5:25 pm. It runs the automated checks in `progress/checks.yaml`, scores the reviewer checks, commits `reports/dayN.md` to the learner's repo and opens one GitHub issue per weak area.
- Each check scores 0, 1 or 2; 10 checks = /20 per day. Bands: 17–20 on track, 12–16 gaps, 0–11 at risk.
- The `trainer-pack` branch holds the trainer workbook (learning journey, checks, learner tracker, weak-area log).

---

## 5. Learner: first run (20 minutes)

```bash
git clone <your repo url> && cd <repo>
cp .env.example .env            # set PROJECT=<your project id>; keep MODE=mock for now
```

Open 3 terminals:

```bash
# 1. Agent service (Python)
cd agent-service
python -m venv .venv
source .venv/bin/activate        # Windows PowerShell: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --port 8001 --reload

# 2. API (Node)
cd api && npm install && npm run dev

# 3. Web (React)
cd web && npm install && npm run dev
```

Open http://localhost:5173 and log in as `analyst / analyst123` (or `manager / manager123`). Ask a question from `projects/<id>/questions.jsonl`. You should see the answer, which model answered (SLM or LLM), tokens, latency and the steps.

Codespaces: everything is installed for you; just start the 3 terminals. Docker: `docker compose up --build`.

## 6. Learner: what is yours to change

| You change | Where |
| --- | --- |
| Your project's values marked `# CHANGE:` | `projects/<id>/project.yaml` |
| Your tools, data and test cases (from Day 3) | `projects/<id>/` |
| Your decision note and other evidence | `docs/` |
| Labels, fields and messages for your domain | `web/src/pages/` |

Everything else is shared starter code. Read it; don't rewrite it. Values to change are marked `# CHANGE:`. There are no blanks to fill.

## 7. Learner: every day

**Morning**
```bash
git fetch origin && git merge origin/dayN       # N = today's day
```
Then follow `docs/DAYN_LAB.md` (today: `docs/DAY3_LAB.md`).

**During the lab**: commit small and often. CI runs on every push.

**Check your progress any time**
```bash
python tools/check_progress.py --day N
```
It runs the same automated checks as the evaluator and writes `progress/PROGRESS.md`. The **Progress** page in the app shows the same result.

**By 5:00 pm**
```bash
git add -A && git commit -m "Day N: <what you did>"
git tag dayN-submit && git push && git push --tags
```

**Next morning**: read `reports/dayN.md` and fix each open `weak-area` issue with a commit that says `fixes #<issue number>`.

## 8. Learner: rules

- Never commit `.env` or any key. Keys go only in `.env`.
- The JWT never leaves Express. The agent only receives `user_id` and `role`.
- React talks only to Express, never to the agent directly.
- AI coding tools are allowed in labs. The Day 6 panel walkthrough is done live without them.

---

## Repo map

```
agent-service/   Python: FastAPI + router + chain (LangGraph from Day 3)   tests in agent-service/tests/dayN/
api/             Express: login, RBAC, audit, proxy to the agent            tests in api/test/
web/             React (Vite): Login, Ask, Approval queue, Progress          tests in web/src/__tests__/
projects/        11 project packs: project.yaml, questions.jsonl, kb.jsonl, brief.md
progress/        checks.yaml (all days) + your PROGRESS.md
tools/           check_progress.py
docs/            lab guides, architecture, JS-to-Python cheat sheet, decision-note template
demos/           trainer demos per day
evaluation/      how the evening evaluation works
config/          model prices used for cost numbers
```

## Troubleshooting

| Problem | Fix |
| --- | --- |
| React shows "Agent service unreachable" | Start the agent (terminal 1) and check `AGENT_URL` in `.env` |
| `ModuleNotFoundError` in Python | Activate the virtual env, then `pip install -r requirements.txt` |
| Login fails | Use `analyst / analyst123` or `manager / manager123` |
| Progress shows a day as locked | Merge that day's branch first |
| Live mode errors | Check `MODE=live`, the model base URL, key and model name in `.env`; go back to `MODE=mock` to keep working |
| PowerShell blocks activating the venv | `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` |
