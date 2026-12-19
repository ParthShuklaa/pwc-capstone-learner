# PwC pilot | Saturday 19 Dec & Monday 21 Dec 2026
## Day 5: extend your existing project, do not replace it
The reference repo uses React → Express (JWT, RBAC, audit) → Python agent service. Keep your assigned project folder, existing contract and Day 1–4 evidence. The six small runnable scripts are isolated synthetic examples, not a drop-in replacement or official evaluator. No real client data, secrets or live business write actions.
**Docker/live Azure are optional Saturday; Monday demonstration if available, otherwise documented blocker + local equivalents. Core app implementation and evidence remain mandatory.**
### 330-minute instructional plan
15 remediation; 40 multi-agent patterns (D01); 20 permissions (D02); 30 failure/limits (D04); 35 Azure deployment (D03); 165 guided implementation; 25 capstone prep. Optional D05/D06 only within lab time if the core is complete; no additional mandatory scope. Day 2 already covered core AI, model choice, training and vLLM. Day 3 covered tool schemas and approval. Day 4 artifacts exist; reuse traces, golden sets and guards.
### Google Colab (recommended for D01, D02, D04; optional D05, D06)
[Launch all five notebooks](colab/README.md). Run all default cells in a CPU runtime; use the Azure Nuvepro guide for D03. Local default Python cells passed; cloud and optional dependency cells are unverified.
### Run in Python 3.12
Unzip, cd demo, run python d01_supervisor.py, python d02_governance.py, python d03_health.py, python d04_failure_eval.py, python d05_model_choice.py, python d06_provider.py. Run python d04_failure_eval.py --broken; exit 1 is expected. All six default runs use no cloud credentials. Optional: pip install -r requirements-optional.txt in an isolated venv, then python langgraph_extension.py (actual graph, synthetic nodes). This extension has not been installed/tested here. For cloud runs follow AZURE_NUVEPRO.md.
### Transfer to your existing app in 165 min
0–25: sync baseline manually, record branch and SHA, run current checks; fix wrong project ID and remove tracked .env. If credential exposed, revoke/rotate through owner.
25–70: extend the existing graph with supervisor, retriever, analyst, actioner; route only risky actions to approval. Write permission matrix; prove denied retriever write and analyst approval. Keep JWT verification in Express and authenticate service-to-service calls. Do not trust a browser-supplied role.
70–105: turn/token limits, retry only safe reads, durable checkpoint, idempotency and failure recovery; add UI agent-step view and reuse Day 4 trace.
105–140: run 20 domain-specific golden cases, ≥3 injection cases, zero critical failures and ≥80% accuracy as proposed Day 4 release gate; test a deliberately broken candidate. Do not submit fixture results as actual model results.
140–165: validate local app health/smoke, secret hygiene and identity/Key Vault design; optionally show cloud if permitted; share branch and SHA or approved evidence ZIP fallback, one-page model decision, permission matrix and rollback plan.
### Monday evidence
Plan and scope; clean repo, exact SHA; running domain-specific agent; positive/read-only case; pending approval with zero writes; manager rejection and approved write exactly once; permission, budget and timeout failures; trace tied to run ID; actual evaluation report + gate evidence; React/API evidence; model decision note; Optional Docker/Azure live evidence or documented blocker and local health, secret hygiene and least-privilege identity design evidence. Report mock vs live. Only approved environments, do not bypass lab policy. Individual defence: show request → Express role → graph node → tool args → checkpoint → approval → audit → response. Bring one unseen change and explain tests.

### Optional integrated Foundry application
[Enterprise Policy Exception Triage](foundry_starter/README.md): local Python web app (no Docker/pip), mock or Foundry inference, simulated approval and failure traces, evaluation, optional Azure App Service hosting. Extend your existing capstone rather than replacing it. Local mock tests passed; live cloud unverified.
