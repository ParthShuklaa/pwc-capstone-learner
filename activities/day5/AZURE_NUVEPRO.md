# Azure Nuvepro lab: deploy, verify, diagnose, roll back
All cloud resources and permissions are UNVERIFIED. Do not create resources outside approved lab scope, enable public ingress for agent services, or use client data. Trainer must confirm region, model quota, app environment, ACR, Key Vault, managed identity and Application Insights access; use pre-provisioned resources. Do not grant yourself permissions.
Docker and live Azure execution are optional for Saturday; demonstrate Monday only if access allows. Local capstone app execution and reviewer-assessed design equivalents are required. Stop provisioning after 10 minutes.
## Preflight (before class)
az account show --query '{name:name,tenant:tenantId}' -o table
az group list -o table
az extension show --name containerapp
az containerapp list -g "$RG" -o table
Docker access, DNS, approved image registry credentials, networking, and end time of the lab. Azure OpenAI model deployment and version should be supplied by lab SPOC; no shared API keys. Confirm Key Vault RBAC and managed identity assignment through lab administrator.
## D03 health-only proof (safe public endpoint contains no records)
From demo: docker build -t pwc-health:v1 . ; docker run --rm -p 8000:8000 pwc-health:v1
In another terminal: curl -fsS http://localhost:8000/health
Use approved ACR and runner: docker tag pwc-health:v1 "$ACR_SERVER/pwc-health:v1"; docker push "$ACR_SERVER/pwc-health:v1"
Portal: existing Container Apps environment → create/update approved app using image above, target port 8000, internal ingress unless lab specifically permits public synthetic health endpoint. Configure readiness and liveness HTTP probes /health; use 1 replica for demo. Use managed identity for registry pull (AcrPull role scoped to registry). Verify URL from allowed network: curl -fsS "$HEALTH_URL/health"
This container is deliberately health-only, not the full MERN product. For real capstone, deploy Node and Python images from existing repo, expose only authorized frontend/API, agent internal ingress; use persistent managed database, not ephemeral SQLite.
## Identity and Key Vault
Portal → app Identity → system assigned On; administrator grants least-privileged access at approved scope (Key Vault Secrets User for secret references, appropriate model access for Azure OpenAI). In app Secrets, use Key Vault reference and identity; use secretref in container environment settings only. Never read or display a value. Test an allowed read and a denied read from scoped identity. Distinguish Azure RBAC from app business RBAC.
## Revision and rollback
Portal → Revisions and replicas → multiple revisions; record healthy revision, deploy v2 tagged image with REVISION=v2, verify /health and logs. If failed, shift traffic to known-good revision (100%) and verify health. Do not overwrite tags or erase failed revision evidence. For existing approved app only. Record timestamps, revision names, health status, elapsed rollback.
## App Insights
Use the existing Day 4 instrumentation; connect OpenTelemetry exporter only after connection configuration is approved. Synthetic code emits local audit, not distributed OTel. Inspect transaction search by run trace ID. Sample KQL in Application Insights query context:
traces | where timestamp > ago(30m) | project timestamp, operation_Id, severityLevel, message | order by timestamp desc
dependencies | where timestamp > ago(30m) | summarize calls=count(), p95=percentile(duration,95), failures=countif(success==false) by name
For workspace schema use AppTraces/AppDependencies and matching column names; do not store raw prompts, tool arguments containing PII, or credentials.
## Fallback
If Docker or Azure is blocked, run `python d03_health.py` from the demo folder (no Docker required) to understand health checks. Separately run your actual domain application locally and capture health/smoke evidence, sanitized secret scan, Key Vault reference design, managed identity/RBAC plan and rollback plan; show portal with trainer's approved lab only. Capture sanitized error code and ticket if available, not secrets. No claims of cloud deployment if unavailable. Do not spend >10 minutes provisioning in class.
## References (verify in portal/version before executing)
https://learn.microsoft.com/en-us/azure/container-apps/manage-secrets
https://learn.microsoft.com/en-us/azure/container-apps/health-probes
https://learn.microsoft.com/en-us/azure/container-apps/traffic-splitting
https://learn.microsoft.com/en-us/azure/container-apps/managed-identity
