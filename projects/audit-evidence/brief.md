# Audit Evidence Assistant

**Problem.** Matches audit controls to evidence files and flags gaps before fieldwork.

**Users.** Audit associate (role `analyst`) asks and runs checks. Audit manager (role `manager`) also approves the risky action.

**Risky action (needs approval from Day 3).** `mark_control_tested`

**Tools you will build (Day 3).** `search_evidence`, `get_control`, `compare_evidence`, `mark_control_tested`

**Day 2 data.** `questions.jsonl` has 20 labelled questions (labels: `control_testing`, `evidence_request`, `other`; 5 marked hard). `kb.jsonl` is a small knowledge base for the chain.

**Success at the panel (Day 6).** A user asks a question in React, the agent finds the facts, proposes `mark_control_tested`, a manager approves it, and every step shows in the trace and the audit log.

**Stretch goals.** Port the agent to LangGraph.js · add one more tool · add a second SLM and compare.
