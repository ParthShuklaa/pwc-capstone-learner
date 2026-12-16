# Vendor Onboarding Agent

**Problem.** Checks vendor KYC documents and sanctions-list matches before activation in the ERP.

**Users.** Procurement analyst (role `analyst`) asks and runs checks. Procurement manager (role `manager`) also approves the risky action.

**Risky action (needs approval from Day 3).** `activate_vendor`

**Tools you will build (Day 3).** `search_vendor_docs`, `get_vendor`, `screen_sanctions`, `activate_vendor`

**Day 2 data.** `questions.jsonl` has 20 labelled questions (labels: `kyc_check`, `onboarding_status`, `other`; 5 marked hard). `kb.jsonl` is a small knowledge base for the chain.

**Success at the panel (Day 6).** A user asks a question in React, the agent finds the facts, proposes `activate_vendor`, a manager approves it, and every step shows in the trace and the audit log.

**Stretch goals.** Port the agent to LangGraph.js · add one more tool · add a second SLM and compare.
