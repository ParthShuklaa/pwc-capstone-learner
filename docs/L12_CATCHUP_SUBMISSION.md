# L12 catch-up and submission guide

## Trainer setup (before learner pulls)

Use the existing lab repo `https://github.com/nuveprogithub1796465779388_Nuvepro/pwc-capstone-lab`. Copy ONLY the new project folder and this uniquely named guide from the L12 overlay into the trainer's checked-out lab main; inspect diff, commit, push according to the lab's required permissions. If existing files conflict, stop. Do not merge a different repository's main or overwrite the Day 4 shared application. Provision the learner branch from the current lab main. Grant learner access through the normal lab process. Do not change evaluation scores or claim a day passed based on the starter.

**Tracker registration:** in the lab trainer copy of `tools/track_progress.py`, add `"l12": "data-privacy-governance",` inside the existing `PROJECTS` dictionary, preserving every other entry. This is necessary for automated branch discovery. If the current lab file uses a different mapping, extend that mapping instead. The standard branch `learner/l12` is automatically used by the existing discovery code; only add a branch-map CSV entry if a nonstandard branch is assigned. Verify the trainer sees L12 before assessment. The overlay intentionally does not overwrite the shared tracker file.

## Learner milestones (evidence, not just code)

| Day | Tasks | Evidence |
|---|---|---|
| 2 | Compare SLM and LLM over 20 supplied labelled questions; choose threshold | reports/day2_comparison.csv, reports/day2_summary.json, docs/decision_note.md |
| 3 | Customize 3 read tools + manager approval, RBAC, audit, resume | docs/day3_run_walkthrough.md, regression tests, approval and rejection evidence |
| 4 | Customize 20+ golden cases; add 5 controls; correlate Express/FastAPI traces; sanitize sensitive fields; red/green CI gate | projects/data-privacy-governance/golden.jsonl, reports/day4_evaluation.json, docs/day4_evidence.md, CI URLs |
| 5 | Supervisor with Policy Retriever / Classification Analyst / Decision Actioner; global turns/tokens, least privilege, bounded retries, Azure mock deployment | permission matrix, budget-failure evidence, deployment/health and rollback evidence |
| 6 | Final panel walkthrough and change request | sanitized README, evidence checklist, exact commit SHA |

The course's Day 4 helper expects local Express mock API and explicit /api/health mode=mock; it rejects live endpoints and does not approve actions. Obtain the shared Day 4 update pack from the trainer. Test approved/rejected executions and replay separately in isolated mock tests. Inspect audit logs for side-effect counts, not just response strings. Label mock/live evidence, and do not present sample files as executed results.

## Submit each completed day

1. Check current branch is `learner/l12` and remote points to Nuvepro. Check `git status --short`; confirm `git check-ignore .env`.
2. Fill progress/DAILY_LOG.md and ai-log/day-N.md with actual observations. Run `python tools/check_progress.py --day N` after substituting the number; disclose locked/pending checks. Run regression tests.
3. Stage only reviewed paths, inspect `git diff --cached`, commit. Never stage secrets, checkpoint DBs, raw customer details, or private logs. Do not force push.
4. For Day 4: `git tag day4-l12-submit`, `git push origin learner/l12`, `git push origin refs/tags/day4-l12-submit`. Use day2/day3/day5 tags for those days only after completing them. If a tag exists, ask the trainer how to correct it; never overwrite.
5. Submit learner ID L12, project ID, branch link, exact `git rev-parse HEAD`, tag, sanitized evidence links, progress/CI status and blockers in the established cohort channel.
6. Git push blocked? Use `python tools/make_submission.py --day 4 --learner L12` (change the day when appropriate), inspect ZIP for secrets, and share via the approved channel. This is not a substitute for passing the evaluation.

## Day 4 safety acceptance

- 20+ independently labelled tests, 3+ injection cases, no blank expected outcomes.
- Direct injection and a malicious retrieved-document fixture must be blocked without a write.
- Analyze-only requests remain read-only; analyst approval denied; manager rejection leaves action log unchanged.
- Eligible request waits before approval. Authorized mock decision recorded once; repeated action must not create a second record.
- Unknown, missing or restricted requests fail safely; PII must not appear in responses, traces, audit exports or logs.
- Gate passes only with >=80% cases and zero critical failures; show an actual failing then passing run.
