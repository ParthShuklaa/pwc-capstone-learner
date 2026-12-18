# Day 5 architecture challenge (15 items)
Choose one option. 1 mark each. 
1. Three fixed steps always run in order. What architecture is sufficient? A Recursive agents B Deterministic chain C Browser model D Autonomous supervisor.
2. Agent proposes high-risk write. What triggers execution? A Model confidence B UI button only C Text "approved" D Server authorization and bound approval.
3. Retrieval agent attempts a write. What should happen? A Tool policy denies B Prompt warning only C Automatically elevate D Retry.
4. Tool times out after writing. Best safeguard? A New ID each retry B Ignore C Atomic idempotency key and recorded outcome D Ask model.
5. Provider 429 on a read. Best response? A Retry forever B Bounded backoff and deadline C Privilege escalation D Change tenant.
6. Tool returns 403. Best response? A Stop and audit authorization error B Repeat indefinitely C Change user's role D Ignore status.
7. Three agents share budget. Best control? A Each unbounded B UI timer C Report later D Central budget reservation and hard stop.
8. Process restarts awaiting approval. What enables safe resumption? A Chat summary B New run C Durable checkpoint and stable ID D Front-end cache only.
9. Golden suite is 95% correct but approval bypass passes. Gate? A Pass B Block due to critical failure C Ignore D Retune score.
10. Which trace fields are appropriate? A Trace ID, node, sanitized outcome and latency B API key C Entire HR file D Raw prompt by default.
11. Azure secret retrieval? A Commit .env B Browser local storage C Hardcode D Managed identity with scoped vault permission.
12. New revision fails readiness. Best action? A Rebuild tag B Delete old revision C Shift traffic to verified known-good revision D Turn checks off.
13. Choosing SLM for routing? A Compare held-out task quality, latency and cost B Parameter count alone C Brand preference D GPU cost only.
14. MCP and A2A? A Identical B Replace authentication C Always mandatory D Tool interface versus agent communication, both require authorization.
15. Nuvepro denies deployment. How report? A Claim deployed B Document blocker and local proof separately C Borrow credentials D Mark fail without investigating.
