# Day 5 activity | 7 core + 3 optional cloud checkpoints
Use your existing assigned domain project, not the invoice fixture. Docker and live Azure are optional today (19 Dec); show on Monday if feasible, otherwise document the blocker and demonstrate locally. Do not spend more than 10 minutes on provisioning.
Complete all ten JSON records. Core: not_started / in_progress / evidence_ready / blocked. Optional cloud: the same statuses plus deferred (give reason or Monday plan). Evidence_ready means a reviewer can inspect the file, not that it passes.

| ID | Priority | Activity | Evidence to capture |
|---|---|---|---|
| D5-01 | Core | Supervisor routes to three specialists | Graph plus actual app trace of each delegated node |
| D5-02 | Core | Retriever cannot invoke write tool | Denial test, audit and permissions mapping |
| D5-03 | Core | Turn limit stops loop | Actual app loop test and termination evidence |
| D5-04 | Core | Token budget stops long run | Actual app budget test; label measured/simulated units |
| D5-05 | Optional cloud | Live Azure health | Dated sanitized response; otherwise deferred/blocked with reason |
| D5-06 | Optional cloud | Key Vault reference | Redacted reference only; otherwise deferred/blocked |
| D5-07 | Optional cloud | Managed identity | Redacted configuration and verification; otherwise deferred/blocked |
| D5-08 | Core | Per-agent permissions, approval and secret hygiene | docs/permissions.md, human approval path, no tracked secrets, sanitized secret scan |
| D5-09 | Core | Running domain app and specialist steps | Local UI/API run, health or equivalent smoke proof, correlated run ID |
| D5-10 | Core | Rollback documented | docs/rollback.md; local rollback/recovery plan, execution only if permitted |

For the assessment's cloud-related checks, submit local app health/smoke proof (05), secret hygiene plus Key Vault reference design (06), and least-privilege managed identity/RBAC design (07) when cloud is unavailable. These are reviewer-assessed alternatives, not cloud deployment claims or automatic marks. Put these alternatives in notes/evidence even if cloud status is deferred/blocked. Docker is not required for any core checkpoint.
Reuse Day 4 golden cases, trace, CI gate and guard tests; run on your actual app. Include one-page SLM/LLM decision note. Record mock/live/mixed, exact branch and commit SHA, known gaps and blockers. Evidence paths must be relative repository paths; never commit secrets, raw client data or confidential logs. Do not overwrite Day 4 work.
