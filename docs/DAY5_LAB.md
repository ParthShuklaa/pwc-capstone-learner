# Day 5 — Saturday | Multi-agent orchestration, failure handling and Azure
**Keep your existing assigned project and Day 1–4 commits.** This branch is a resource-only extension of the reference Day 3 baseline; do not reset your lab branch to it. The lab copy may contain newer Day 4 code. Do not overwrite baseline files or project evidence.

**Docker and live Azure deployment are optional on Saturday and Monday.** If feasible demonstrate on Monday; otherwise submit a blocker, local app health/smoke proof, secret hygiene plus Key Vault reference design and least-privilege identity/RBAC design. No penalty solely for unavailable infrastructure; evidence still requires review.

## Get only the new resources
In your own existing repository, first commit/stash your changes and confirm your branch:
```bash
git status --short
git branch --show-current
git remote -v
git remote add training-reference https://github.com/ParthShuklaa/pwc-capstone-learner.git
git fetch training-reference day5
# Copy only newly introduced paths; do not overwrite any existing learner-specific files.
git restore --source=training-reference/day5 -- activities/day5 docs/DAY5_LAB.md docs/DAY6_PANEL.md tools/check_day5_readiness.py
```
If the remote already exists, skip the add command after verifying its URL. Review the paths for conflicts first, especially if you have already made a Day 5 attempt. If Git is unavailable, download the Day 5 branch ZIP and copy those same files only. Do not copy the whole repo over your work.

## 330-minute activity plan (breaks excluded)
- 15 min: Day 4 baseline, outstanding evaluation/trace evidence; capture commit SHA.
- 40 min: run D01; implement supervisor, retriever, analyst, actioner in your existing LangGraph agent. Retain FastAPI/Express/React contract.
- 20 min: D02; explicit tool allow-lists, manager approval, durable checkpoint, idempotent write.
- 30 min: D04; inject timeout/loop/injection/unauthorized action; investigate traces and budget.
- 35 min: D03 and [Azure lab](../activities/day5/AZURE_NUVEPRO.md), managed identity, secret references, health and rollback. Trainer demonstration; learners attempt only if lab access is confirmed.
- 165 min: build and test your actual domain-specific app. Optional D05 model-choice and D06 GCP comparison only if core work is complete.
- 25 min: finish progress evidence and Monday scope.

## Resources
- [Six runnable demos and execution instructions](../activities/day5/START_HERE.md)
- [Azure Nuvepro guide](../activities/day5/AZURE_NUVEPRO.md)
- [Optional model choice and GCP](../activities/day5/OPTIONAL_MODELS_AND_GCP.md)
- [Synthetic enterprise cases](../activities/day5/INDUSTRY_CASES.md)
- [Scenario MCQs (15)](../activities/day5/Supplemental_MCQ_Questions.md)
- [Activity checklist and evidence template](../activities/day5/ACTIVITY.md)
- [Monday panel preparation](DAY6_PANEL.md)

## Track your own progress
Copy activities/day5/evidence.template.json to progress/day5-evidence.json. Complete all 10 records using real evidence from your own implementation. Seven core checkpoints are required; D5-05/06/07 are optional cloud execution. For deferred/blocked cloud entries record the reason and link local/design alternatives; do not claim cloud success. The supplemental checker validates status, evidence paths and generates a report; it does not award marks or execute the existing assessment suite.
```bash
python tools/check_day5_readiness.py --evidence progress/day5-evidence.json
python tools/check_progress.py --day 5
```
The original evaluator may still report locked/pending (reference Day 5 automated tests are not wired). Do not create dummy tests to unlock it. Report that separately. A fixture demo pass is not an app pass. The supplemental checker returns 0 when all seven core evidence declarations are valid; optional cloud is tracked separately. This does not assign marks or unlock the official evaluator. Record permission errors or Monday plan; do not mark deployed.

## Submission
Attach actual app run/test output, golden-case counts, gate result, permission/approval/audit trace and model decision note. Update the Day 5 section of progress/DAILY_LOG.md and ai-log/day-5.md. Record exact SHA and branch using git rev-parse HEAD and git branch --show-current. Review git diff --cached for secrets before committing selected paths. Push your own assigned branch only; tag day5-<your learner ID lower case>-submit only after checks. If push is blocked use tools/make_submission.py --day 5 --learner YOUR_ID and review the ZIP for secrets before approved upload. Existing trainer evaluator may report locked; submit supplemental report and evidence separately. See Monday guide.
