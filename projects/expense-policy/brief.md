# Expense Policy Checker

**Problem.** Reviews expense claims against the travel and expense policy before approval.

**Users.** Expense reviewer (role `analyst`) asks and runs checks. Expense approver (role `manager`) also approves the risky action.

**Risky action (needs approval from Day 3).** `decide_claim`

**Tools you will build (Day 3).** `search_policy`, `get_claim`, `check_limits`, `decide_claim`

**Day 2 data.** `questions.jsonl` has 20 labelled questions (labels: `claim_review`, `policy_question`, `other`; 5 marked hard). `kb.jsonl` is a small knowledge base for the chain.

**Success at the panel (Day 6).** A user asks a question in React, the agent finds the facts, proposes `decide_claim`, a manager approves it, and every step shows in the trace and the audit log.

**Stretch goals.** Port the agent to LangGraph.js · add one more tool · add a second SLM and compare.
