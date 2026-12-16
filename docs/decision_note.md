STATUS: TEMPLATE  (delete this line when you have filled the note in)

# Day 2 decision note: SLM vs LLM for <your project name>

Fill each section with numbers from `reports/day2_comparison.csv` and `reports/day2_summary.json`.

## 1. Results
| Model | Accuracy (%) | Avg latency (ms) | Cost for 20 questions (USD) |
| --- | --- | --- | --- |
| SLM (<model>) | | | |
| LLM (<model>) | | | |
| Router | | | |

## 2. Router threshold
Chosen threshold: <value>. Why: <which wrong SLM answers it stops, and what share of requests still stay on the SLM>.

## 3. Temperature and tokens
What changed when you raised the temperature, and why the router uses temperature 0.
How many tokens a typical request uses, and what that means for cost per 1,000 requests.

## 4. Decision
Which requests go to the SLM, which go to the LLM, and one risk of this choice.
