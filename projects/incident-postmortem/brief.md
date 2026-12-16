# Incident Postmortem Agent

**Problem.** Reads logs and alerts, drafts a root-cause analysis and opens fix tickets after review.

**Users.** Site reliability engineer (role `analyst`) asks and runs checks. Engineering manager (role `manager`) also approves the risky action.

**Risky action (needs approval from Day 3).** `publish_postmortem`

**Tools you will build (Day 3).** `search_logs`, `get_incident`, `build_timeline`, `publish_postmortem`

**Day 2 data.** `questions.jsonl` has 20 labelled questions (labels: `incident_analysis`, `fix_tracking`, `other`; 5 marked hard). `kb.jsonl` is a small knowledge base for the chain.

**Success at the panel (Day 6).** A user asks a question in React, the agent finds the facts, proposes `publish_postmortem`, a manager approves it, and every step shows in the trace and the audit log.

**Stretch goals.** Port the agent to LangGraph.js · add one more tool · add a second SLM and compare.
