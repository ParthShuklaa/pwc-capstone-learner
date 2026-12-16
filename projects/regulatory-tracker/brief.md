# Regulatory Change Tracker

**Problem.** Summarises new regulatory circulars and maps them to internal policies and controls.

**Users.** Compliance analyst (role `analyst`) asks and runs checks. Chief compliance officer (role `manager`) also approves the risky action.

**Risky action (needs approval from Day 3).** `create_policy_task`

**Tools you will build (Day 3).** `search_circulars`, `get_policy`, `map_impact`, `create_policy_task`

**Day 2 data.** `questions.jsonl` has 20 labelled questions (labels: `circular_summary`, `policy_mapping`, `other`; 5 marked hard). `kb.jsonl` is a small knowledge base for the chain.

**Success at the panel (Day 6).** A user asks a question in React, the agent finds the facts, proposes `create_policy_task`, a manager approves it, and every step shows in the trace and the audit log.

**Stretch goals.** Port the agent to LangGraph.js · add one more tool · add a second SLM and compare.
