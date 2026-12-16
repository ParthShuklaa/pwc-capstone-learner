# HR Policy and Leave Assistant

**Problem.** Answers HR policy questions, checks leave balances and submits leave or exception requests.

**Users.** Employee (role `analyst`) asks and runs checks. HR business partner (role `manager`) also approves the risky action.

**Risky action (needs approval from Day 3).** `submit_leave_request`

**Tools you will build (Day 3).** `search_policy`, `get_leave_balance`, `check_calendar`, `submit_leave_request`

**Day 2 data.** `questions.jsonl` has 20 labelled questions (labels: `leave_request`, `policy_question`, `other`; 5 marked hard). `kb.jsonl` is a small knowledge base for the chain.

**Success at the panel (Day 6).** A user asks a question in React, the agent finds the facts, proposes `submit_leave_request`, a manager approves it, and every step shows in the trace and the audit log.

**Stretch goals.** Port the agent to LangGraph.js · add one more tool · add a second SLM and compare.
