# Day 2 lab: SLM vs LLM, router, and the MERN seam

Goal by 5:00 pm: your project answers questions through React -> Express -> agent, you know which model to use for which request, and you can prove it with numbers.

Read first: [glossary](GLOSSARY.md) · stuck? [troubleshooting](TROUBLESHOOTING.md)

## Before you start (5 min)
1. `git fetch && git merge origin/day2`
2. `cp .env.example .env` and set `PROJECT=<your project id>`
3. Start the 3 terminals from the README and log in at http://localhost:5173

## Step 1: Sampling and tokens (10 min)
```bash
cd agent-service
python -m app.sampling "Summarise our policy in one line"
```
Write down: how many distinct outputs at temperature 0 and at 1.2, and what happened with the long prompt.

## Step 1b: Embeddings (5 min)
```bash
python ../demos/day2/demo6_embeddings.py
```
Change `query` to a phrase your users would type and see which knowledge-base facts it finds.

## Step 2: Compare SLM and LLM on your 20 questions (20 min)
```bash
python -m app.compare
```
Open `reports/day2_comparison.csv`. Look at the rows where `slm_correct` is 0. What do they have in common?

## Step 3: Set your router threshold (10 min)
Change `router.confidence_threshold` in `projects/<id>/project.yaml`. Run `python -m app.compare` again and watch `router_accuracy`, `router_share_on_slm` and the router cost in `reports/day2_summary.json`. Keep the value that gives the accuracy you need at the lowest cost.

## Step 4: Write the decision note (10 min)
Fill in `docs/decision_note.md` with your numbers and delete the `STATUS: TEMPLATE` line.

## Step 5: Check the seam (5 min)
In React, ask 3 questions from `projects/<id>/questions.jsonl`: one easy, one hard and one off-topic. Check that the badge shows SLM or LLM as the router decided, with tokens and latency.

## Step 6: Live mode (when your trainer says the endpoints are ready)
Set `MODE=live` and the model settings in `.env`, restart the agent, run `python -m app.compare` again and update your note with the real numbers. From Node: `cd api && npm run bridge:vllm`.

## Before 5:00 pm
```bash
python tools/check_progress.py --day 2
git add -A && git commit -m "Day 2: comparison, router threshold, decision note"
git tag day2-submit && git push && git push --tags
```

Your Day 2 artifact: `reports/day2_comparison.csv`, `reports/day2_summary.json`, `docs/decision_note.md`, and your threshold in `project.yaml`.
