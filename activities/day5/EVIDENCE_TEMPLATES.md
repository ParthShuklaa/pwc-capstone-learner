# Day 5 evidence worksheets — copy sections into your own project
Fill in concrete evidence with sanitized artifacts, not prose-only claims.

## Daily log (append to progress/DAILY_LOG.md)
- Day 5 | Learner ID / assigned project:
- Branch / baseline SHA:
- Done (files and commits):
- Readiness: evidence-ready __/10, blocked __/10, remaining __/10:
- Official automated checker result (if runnable; otherwise locked/pending):
- Live URL or Azure blocker, local health evidence:
- Remaining gaps and owner:
- Monday scope / next action:

## AI usage log (append to ai-log/day-5.md)
- Task / proposed prompt (sanitized):
- AI suggestion:
- What I changed or rejected and why:
- How I independently tested the code:
- What I can explain without AI:

## Permission matrix (docs/permissions.md)
| Agent/role | Allowed read tools | Allowed action | Denied action | Approval needed | Evidence test/run ID |
|---|---|---|---|---|---|
| Supervisor | | | | | |
| Retriever | | | | | |
| Analyst | | | | | |
| Actioner | | | | | |
| Human approver | | | | | |

## Failure evidence (reports/day5-failures.md)
| Fault | Expected behavior | Actual behavior | Trace/run ID | Test result | Fix |
|---|---|---|---|---|---|
| Loop | bounded termination | | | | |
| Token budget | stop before exceeding budget | | | | |
| Unauthorized tool | deny and log | | | | |
| Duplicate write | no duplicate | | | | |
| Timeout | bounded safe retry | | | | |
| Restart | checkpoint recovery | | | | |

## Release evidence (docs/rollback.md)
- Approved resource and deployment mode (live / local / blocked):
- Dated health result, sanitized trace:
- Existing healthy revision / candidate revision:
- Scoped managed identity and vault reference evidence:
- Rollback steps, health verification, evidence link:
- Access blocker (if any), owner and local fallback:

## Model decision
- Domain task and data constraints:
- Same held-out cases; model names and mode:
- Quality, p50/p95 latency, tokens, cost basis:
- Choice, threshold/fallback, limits:
- Real measurements vs synthetic fixture (explicitly label):
