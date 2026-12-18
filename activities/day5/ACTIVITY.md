# Day 5 activity | 10 evidence items
Use the existing domain project, not the invoice fixture. Add app-specific tests, documents and sanitized run evidence. Complete one JSON item per row; status: not_started / in_progress / evidence_ready / blocked. Evidence_ready means a reviewer can inspect a file, not that it has passed evaluation.

| ID | Activity aligned to PTC | Evidence to capture |
|---|---|---|
| D5-01 | Supervisor routes to three specialists | Graph plus trace of each delegated node |
| D5-02 | Retriever cannot invoke write tool | Denial test and audit, permissions mapping |
| D5-03 | Turn limit stops loop | Actual app loop test and termination evidence |
| D5-04 | Token budget stops long run | Actual app budget test, separate measured/simulated units |
| D5-05 | Live health returns 200 | Approved URL and dated sanitized response; if restricted record blocker |
| D5-06 | Key Vault and no secrets | Redacted reference/secret scan, never secret value |
| D5-07 | Managed identity | Redacted identity/config and access verification or blocker |
| D5-08 | Per-agent permission table | docs/permissions.md, human approval path |
| D5-09 | React shows specialist steps | UI evidence tied to run ID |
| D5-10 | Rollback documented | docs/rollback.md and actual result if permitted |

Use evidence links as relative repo file paths only; keep private identifying details in approved lab channels. Record mode mock/live and blockers. Day 4 continuity: reuse golden cases, trace, CI gate and guard tests, run on actual app. Do not overwrite existing Day 4 work.
