# Day 5 | Enterprise Policy Exception Triage — Foundry and Azure starter
Synthetic training application. No external business writes, no client data, no paid call in default mode. A deliberately small Python WSGI app with a deterministic supervisor and three specialist stages (not three independent LLM agents). Approval is simulated; real RBAC, persistent checkpointing, and production guardrails must be implemented in learners' existing applications.

## 1 — Local in 60 seconds (Python 3.10+; no pip or Docker)
From this directory:
```bash
python -m unittest -v
python app.py
```
Open http://127.0.0.1:8000 (use Nuvepro's approved local browser/port access).
Try Within policy, Policy exception with pending/reject/approve, Unauthorized write, Prompt injection fixture, Tool timeout fixture, Routing loop with turn limit 3, and token budget 1. Click Run 10 mock evaluation cases; download JSON. These are teaching fixtures, not official assessment or a 20-case domain evaluation.

## 2 — Add Foundry inference (no deployment of app required)
1. Open https://ai.azure.com/ using the approved subscription/project. Open Models + endpoints (or equivalent Deployments/Model catalog experience).
2. Select an existing chat-completions-capable model deployment. For example, a permitted non-reasoning Azure OpenAI model such as GPT-4o mini if available. If none exists, ask the administrator to approve deployment and quota. Test a synthetic prompt in the playground.
3. Copy the deployment NAME and OpenAI v1 base URL from the endpoint/consume pane: `https://<resource>.openai.azure.com/openai/v1/` (or supported Foundry services.ai.azure.com endpoint with /openai/v1/). Do not use the project URL.
4. Stop the local server. In Bash, set these in the current shell only:
```bash
export FOUNDRY_BASE_URL='https://YOUR-RESOURCE.openai.azure.com/openai/v1/'
export FOUNDRY_DEPLOYMENT='YOUR-DEPLOYMENT-NAME'
read -rsp 'Foundry key: ' FOUNDRY_API_KEY; echo; export FOUNDRY_API_KEY
read -rsp 'Trainer demo password: ' DEMO_PASSWORD; echo; export DEMO_PASSWORD
python app.py
```
Use browser Basic auth username trainer and your demo password. Choose Foundry live inference mode. Run the normal or exception case, and inspect reported_model_tokens and trace. Only the analyst makes one inference call; all action decisions remain controlled by code. Do not share secrets or use production credentials. If key access is prohibited, stay in mock mode and use the Foundry playground directly with approved access. For production, use Entra authentication with scoped roles; key-based auth is only a quick lab shortcut.

## 3 — Optional hosting on an existing approved Azure App Service (no Docker)
Prereqs: provisioned Linux Python Web App with approved region, network, App Service plan, permission to configure and deploy, no existing app that would be overwritten. Use a dedicated demo app. If unavailable, do steps 1–2 and show architecture only.
- Portal > Web App > Configuration/Environment variables: set FOUNDRY_BASE_URL, FOUNDRY_DEPLOYMENT, FOUNDRY_API_KEY (or approved Key Vault reference), DEMO_PASSWORD with a strong unique password; never project these settings during screen sharing. Enable HTTPS Only and approved access restriction. For mock-only hosting omit Foundry settings but keep password. Production app needs Entra ID/Auth, real RBAC, traffic/rate limits and managed identity.
- In the app directory, set shell variables to approved existing app and RG. Package only application files:
```bash
az account show --query name -o tsv
RG='YOUR-LAB-RG'
APP='YOUR-DEDICATED-DEMO-WEBAPP'
python -m zipfile -c app.zip app.py requirements.txt
az webapp config appsettings set -g "$RG" -n "$APP" --settings SCM_DO_BUILD_DURING_DEPLOYMENT=true -o none
az webapp config set -g "$RG" -n "$APP" --startup-file 'gunicorn --bind=0.0.0.0:8000 --timeout 60 app:application' -o none
az webapp deploy -g "$RG" -n "$APP" --src-path app.zip --type zip
az webapp show -g "$RG" -n "$APP" --query defaultHostName -o tsv
```
Open the HTTPS hostname in authorized network; check /health (no private data), then the password-protected UI. Use App Service Log stream to see sanitized run IDs, mode, status. App Insights/OTel integration is a follow-up, not implemented here. Record previous known-good source commit/package for rollback; redeploy only in dedicated demo environment. Do not spend >10 min provisioning; stop when quota/permission fails. Remove generated app.zip locally or keep out of Git. Cloud tests and permissions are not verified by this starter's local test run.

## 4 — Learner capstone extension (45–60 min)
Copy this folder to a scratch/reference directory; do not replace capstone. Map run(case...) orchestration to your existing agent/service API in Python, JS, Java or .NET; reuse the existing UI, auth and database. Implement actual LangGraph StateGraph/checkpoint + interrupt or equivalent orchestration if appropriate. Replace synthetic tools with validated domain-specific read-only tools and business action behind server-side authenticated approver, idempotency and durable state. Add timeouts, budget checks with actual model usage, least privilege, evaluation (20 domain cases), trace, rollback and no tracked secrets. Do not treat the simulated guards as general-purpose Prompt Shields or approved production controls. The token reservation is an estimate, not hard provider billing protection.
Map evidence to D5-01/02/03/04/08/09/10 and optional cloud D5-05/06/07; use the existing evidence JSON and checker. For Monday show one successful case, one pending/rejected approval and one injected failure with trace. Optional Azure evidence or blocker + local alternatives. This is a reference starter, not a standalone capstone replacement.

## Microsoft Learn
- https://learn.microsoft.com/en-us/azure/ai-foundry/model-inference/concepts/endpoints
- https://learn.microsoft.com/en-us/azure/app-service/quickstart-python
- https://learn.microsoft.com/en-us/azure/app-service/deploy-zip
