# Invoice Compliance Agent

**Problem.** Checks vendor invoices against contract terms and raises exception tickets for mismatches.

**Users.** Finance analyst (role `analyst`) asks and runs checks. Finance manager (role `manager`) also approves the risky action.

**Risky action (needs approval from Day 3).** `create_exception_ticket`

**Tools you will build (Day 3).** `search_contracts`, `get_invoice`, `compare_terms`, `create_exception_ticket`

**Day 2 data.** `questions.jsonl` has 20 labelled questions (labels: `invoice_check`, `contract_question`, `other`; 5 marked hard). `kb.jsonl` is a small knowledge base for the chain.

**Success at the panel (Day 6).** A user asks a question in React, the agent finds the facts, proposes `create_exception_ticket`, a manager approves it, and every step shows in the trace and the audit log.

**Stretch goals.** Port the agent to LangGraph.js · add one more tool · add a second SLM and compare.
