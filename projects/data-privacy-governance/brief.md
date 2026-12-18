# Data Privacy & Access Governance Agent

**Learner:** L12 | **Project ID:** data-privacy-governance | **Branch:** learner/l12

A governance analyst receives a request to share a dataset internally or externally. The agent retrieves a fictional playbook, looks up the immutable synthetic request, classifies eligibility, and explains its evidence. Eligible execution requests pause for a manager decision; ineligible or incomplete requests never proceed. The action only appends a mock decision, never transfers data.

## Three read tools + one risky tool

- `search_governance_policy`: evidence lookup.
- `get_sharing_request`: exact lookup with private metadata removed.
- `assess_sharing_risk`: pure policy decision using persisted fixture facts, not user claims.
- `approve_data_sharing`: manager-gated, idempotent mock decision record.

Day 5 supervisor delegates to Policy Retriever, Classification Analyst and Decision Actioner. Retriever and Analyst are read-only. Actioner may propose the mock write; the service must validate the exact target and authorization before execution. Limits apply globally.

The fictional learning policies DGP-001–006 are not actual PwC policies or legal guidance. All records are synthetic; use no client data. The capstone is not a production data-sharing system.
