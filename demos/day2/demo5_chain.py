"""Demo 5: LCEL multi-chain. Prints each step with tokens and latency, like the trace view.
Run from agent-service/:  python ../demos/day2/demo5_chain.py "your question"
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "agent-service"))
from app.chain import run_chain  # noqa: E402
from app.llm import LLMClient  # noqa: E402
from app.project import load_project  # noqa: E402

project = load_project()
question = " ".join(sys.argv[1:]) or project.questions[0]["question"]
state = run_chain(question, project, LLMClient("slm"), LLMClient("llm"))
print(f"Question: {question}\n")
for s in state["steps"]:
    print(f"[{s['name']}] tokens={s['tokens']} latency={s['latency_ms']} ms models={s['models']}")
    print("   " + json.dumps(s["output"])[:200])
print(f"\nAnswer: {state['answer']}")
