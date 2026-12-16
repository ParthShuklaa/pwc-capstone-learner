# Troubleshooting (Day 2)

| You see | Cause | Fix |
| --- | --- | --- |
| `ModuleNotFoundError: No module named 'fastapi'` (or `app`) | Virtual env not active, or wrong folder | `cd agent-service`, activate `.venv`, `pip install -r requirements.txt` |
| PowerShell: "running scripts is disabled" | Execution policy | `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`, then `.venv\Scripts\Activate.ps1` |
| `Project 'x' not found in .../projects` | `PROJECT` in `.env` doesn't match a folder | Use a folder name from `projects/` exactly |
| React: "Agent service unreachable" | Agent not running, or wrong `AGENT_URL` | Start `uvicorn app.main:app --port 8001` and check `AGENT_URL=http://localhost:8001` |
| React: "Login required" or 401 | Not logged in or token expired | Log out and log in as `analyst / analyst123` |
| `EADDRINUSE` on 4000 or 5173, or "address already in use" on 8001 | An old server is still running | Stop it (Ctrl+C in its terminal) or change the port in `.env` |
| Comparison CSV missing in progress check | `app.compare` not run, or run from the wrong folder | Run `python -m app.compare` from `agent-service/` |
| Decision note shows "todo" | `STATUS: TEMPLATE` line still there, or no numbers with units | Fill it in and delete that line |
| Live mode: `401` / `AuthenticationError` | Wrong key or deployment name | Check `AZURE_OPENAI_*` or `LLM_*`, and `LLM_MODEL` = deployment name on Azure |
| Live mode: connection refused on `:8000` | vLLM not running or not reachable | Ask the trainer for the VM address, or use Ollama: `SLM_BASE_URL=http://localhost:11434/v1` |
| Many slow "connection failed" lines on first run | tiktoken downloading its tokenizer file | Harmless; it falls back to an estimate if offline |
| `npm run bridge:vllm` fails in mock mode | That script always calls a real model | Use it in live mode; `npm run bridge:embeddings` works in mock mode |
