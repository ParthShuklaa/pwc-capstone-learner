# Monday capstone | individual presentation and technical defence
Use your existing assigned project and exact submitted SHA. The proposed 15-minute slot: 3 min problem and business value, 4 min live implementation, 4 min backend trace and failure test, 4 min unseen change and technical questions. No external AI assistance during defence. Final schedule and rubric subject to programme confirmation.

## Presentation outline (5 slides or equivalent)
1. Business context: user, workflow, business action and risk.
2. Architecture: React, API/auth, agent graph, models, tools, data, approvals.
3. Evidence: trace ID, state transitions, tool arguments (sanitized), audit, permission denial, persistent state.
4. Quality: at least 20 domain-specific golden cases, critical failures, gate output, broken regression, failure handling.
5. Deployment and decisions: actual Azure health/revision/rollback evidence or documented blocker; real SLM comparison evidence, limitations, next step.

## Evidence checklist
- [ ] Own project, branch and exact SHA; reproducible commands.
- [ ] Existing API contract and UI run.
- [ ] Supervisor and 3 specialists; permission matrix; validated tools.
- [ ] Read-only success; pending manager approval with no write; reject; approved write exactly once.
- [ ] Unauthorized tool/role denied; safe retry; turn and token budget tests.
- [ ] Correlated trace and audit; no PII/secrets.
- [ ] Domain evaluation results and actual gate, good and broken runs.
- [ ] Model decision note supported by real or explicitly labeled synthetic measurements.
- [ ] Azure health, identities and rollback or access blocker + local equivalent.
- [ ] Day 5 evidence JSON, supplemental report, daily log, AI log, known gaps.
- [ ] Explain how a request flows through auth, graph state, tool, approval, checkpoint, audit and response.
Do not use trainer fixture output as your own project proof. Never submit client data, token values, live credentials or raw confidential traces in a public repository.
