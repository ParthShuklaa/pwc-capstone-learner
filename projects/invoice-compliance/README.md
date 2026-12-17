# Invoice Compliance Agent · your capstone guide

**Learner:** L01 (trainer demo) · **Project id:** `invoice-compliance` · **Your branch:** `learner/l01` in [pwc-capstone-lab](https://github.com/nuveprogithub1796465779388_Nuvepro/pwc-capstone-lab)

Checks vendor invoices against contract terms and raises exception tickets for mismatches.

| | |
| --- | --- |
| Analyst | Finance analyst (role `analyst`): asks and runs checks |
| Manager | Finance manager (role `manager`): also approves the risky action |
| Read tools | `search_contracts`, `get_invoice`, `compare_terms` |
| Risky action | `create_exception_ticket` (needs manager approval from Day 3) |

Work only in **this folder** plus `docs/`, `reports/`, `ai-log/` and `progress/DAILY_LOG.md`. Leave other projects' folders alone.

## Set up once (lab GitHub account)

1. Accept the invite to the course repo: email, or https://github.com/notifications, signed in with your lab GitHub account.
2. Clone it and switch to **your** branch:
   ```bash
   git clone https://github.com/nuveprogithub1796465779388_Nuvepro/pwc-capstone-lab.git
   cd pwc-capstone-lab
   git checkout learner/l01
   ```
3. Copy `.env.example` to `.env` and set `PROJECT=invoice-compliance`. Never commit `.env` (`git check-ignore .env` must print `.env`).
4. Already have work from a zip or another folder? Copy in your own files (this folder, `docs/`, `reports/`, `ai-log/`, `progress/DAILY_LOG.md`, `.env`), then `git add -A && git commit -m "My work so far" && git push`.

Push only to `learner/l01`. Never push to `main`: it is locked and holds the course code.

## Every morning

```bash
git checkout learner/l01
git add -A && git commit -m "Before update"     # nothing uncommitted (skip if clean)
git branch backup-dayN                          # CHANGE: today's day, a restore point
git pull origin main                            # today's boilerplate; this folder keeps your changes
cd agent-service && pip install -r requirements.txt && cd ..
```

Conflict in your project folder? Keep yours: `git checkout --ours projects/invoice-compliance` then `git add` and `git commit`. Something went wrong? `git reset --hard backup-dayN`.
Then follow that day's lab in `docs/` (Day 3: `docs/DAY3_LAB.md`).

## Every evening, by 5:00 pm

Fill in today's section of `progress/DAILY_LOG.md` and `ai-log/day-N.md`, then:

```bash
python tools/check_progress.py --day 3          # CHANGE: today's day
git add -A
git commit -m "Day 3: domain tools, approval interrupt, RBAC, audit"
git tag day3-l01-submit                       # CHANGE: dayN-l01-submit
git push origin learner/l01 --tags
```

The trainer's tracker reads your branch at 5:15 pm. **Lab blocks git push?** Run `python tools/make_submission.py --day 3 --learner L01` and upload the zip, then push when you can.

## What you change in this folder, day by day

| Day | File | What |
| --- | --- | --- |
| 2 | `project.yaml` | `router.confidence_threshold` from your comparison |
| 3 | `tools.py` | Make `search_contracts`, `get_invoice`, `compare_terms` yours: domain docstrings that say when to call each, real lookups, errors as data; keep `create_exception_ticket` idempotent |
| 4 | `project.yaml` | `pii_fields` and `eval.pass_threshold` |
| 5 | `project.yaml` | `limits.max_turns` and `limits.token_budget` |

## Day 3: done looks like

- [ ] The agent finishes 3 sample requests from `questions.jsonl` end to end
- [ ] `search_contracts`, `get_invoice`, `compare_terms` each have a Pydantic schema and a description in your domain's words
- [ ] Asking for `create_exception_ticket` pauses the run (`awaiting_approval`)
- [ ] An analyst calling approve gets 403; the finance manager (manager) resumes the run
- [ ] Every model call, tool call and decision has an audit row
- [ ] A kill after a read tool resumes with no tool run twice
- [ ] `docs/day3_run_walkthrough.md`: one line per node, the tool-call JSON for `create_exception_ticket`, and the kill-and-resume note

## Files in this folder

| File | What it is |
| --- | --- |
| `brief.md` | The problem, users, tools and what success looks like at the panel |
| `data.json` | Starting data for your tools |
| `kb.jsonl` | Starting data for your tools |
| `project.yaml` | Your project's settings: roles, labels, tools, risky action, limits |
| `questions.jsonl` | 20 labelled questions for Day 2 and your sample requests |
| `tools.py` | Your agent's tools (Day 3) |
