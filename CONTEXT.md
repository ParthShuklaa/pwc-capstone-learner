# CONTEXT.md – read this before every AI prompt

Give this file to Copilot / Claude Code first. Keep it to one screen and keep it true.

## Project
- Project id: <your project id>   (same as PROJECT= in .env)
- What it does: <one line from projects/<id>/brief.md>
- Users: analyst = <title>, manager = <title>
- Risky action (needs manager approval): <from project.yaml>

## Folder map
- `agent-service/app/` – Python agent: agent_graph.py (LangGraph, Day 3), router.py, chain.py, main.py (4 endpoints)
- `api/src/` – Express: routes/ask.js, routes/runs.js, middleware/auth.js, rbac.js, audit.js
- `web/src/pages/` – React: Ask.jsx, ManagerQueue.jsx, Progress.jsx
- `projects/<id>/` – my project pack: project.yaml, questions.jsonl, kb.jsonl, brief.md, tools.py (Day 3)

## Where rules live
- Labels, threshold, tools, limits: `projects/<id>/project.yaml` (values marked # CHANGE)
- The 4-endpoint contract: `docs/ARCHITECTURE.md` (never change it)

## Commands
- Agent tests: `cd agent-service && pytest -q`
- API tests: `cd api && npm test`
- Web tests: `cd web && npx vitest run`
- My score: `python tools/check_progress.py --day N`

## Never touch
- `.env` and any key
- The 4 endpoints and their request/response shapes
- Shared starter code outside projects/<id>/, docs/ and web/src/pages/ (read it, don't rewrite it)
