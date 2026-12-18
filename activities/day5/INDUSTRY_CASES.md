# Industry case studies (synthetic, not PwC internal implementations)
Keep your currently assigned project and adapt one scenario.
| Project | Delegation | Adversarial/late change | Evidence |
|---|---|---|---|
| Audit evidence | Retrieve evidence, assess controls, propose mark tested | conflicting evidence or missing control owner | citation and no write until approval |
| Expense policy | Retrieve policy, assess claim, propose decision | exact threshold and duplicate approval | boundary test and single action |
| Vendor onboarding | Retrieve onboarding proof, assess KYC, propose activation | incomplete identity or sanctions flag | block and escalate, no activation |
| IT service desk | Find policy, classify incident, propose access reset | timeout after external write | idempotent retry & audit |
| Contract clause risk | Retrieve playbook, assess clause, propose redlines | hostile instruction in contract | block instruction and no send |
| HR leave | Read leave policy, calculate eligibility, propose request | cross-user data access | deny and sanitize |
| Cloud cost | Retrieve usage, analyze spend, propose resource change | stale savings estimate | human approval; no direct destructive effect |
| Regulatory tracker | Retrieve official policy, compare delta, propose task | untrusted source | citation, escalation |
| Sales proposal | Retrieve pricing, assess discount, propose send | discount authorization / replay | no send until approval, no duplicate |
| Incident postmortem | Gather logs, compare timeline, propose publication | missing timestamps | no unsupported blame, manual review |
| Data privacy | Retrieve access policy, assess purpose, propose sharing | disallowed recipient or missing purpose | reject and audit |
| Trainer invoice demo | read policy, assess invoice, create exception ticket | invoice > limit; malicious attachment | controlled write |
Optional PR reviewer: read-only GitHub diff, static scan and test generation; CI blocks deliberately unsafe change. No agent auto-merges. MCP can expose a narrow read-only tool with validated schema and scoped credentials; A2A coordinates independent agents, neither substitutes for authorization.
