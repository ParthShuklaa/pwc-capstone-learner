# Contract Clause Risk Reviewer

**Problem.** Compares contract clauses with the standard playbook and proposes redlines for legal.

**Users.** Contract analyst (role `analyst`) asks and runs checks. Legal counsel (role `manager`) also approves the risky action.

**Risky action (needs approval from Day 3).** `send_redlines`

**Tools you will build (Day 3).** `search_playbook`, `get_clause`, `compare_clause`, `send_redlines`

**Day 2 data.** `questions.jsonl` has 20 labelled questions (labels: `clause_review`, `playbook_question`, `other`; 5 marked hard). `kb.jsonl` is a small knowledge base for the chain.

**Success at the panel (Day 6).** A user asks a question in React, the agent finds the facts, proposes `send_redlines`, a manager approves it, and every step shows in the trace and the audit log.

**Stretch goals.** Port the agent to LangGraph.js · add one more tool · add a second SLM and compare.
