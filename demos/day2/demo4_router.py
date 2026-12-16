"""Demo 4: SLM router with LLM fallback on 4 example questions from your project.
Run from agent-service/:  python ../demos/day2/demo4_router.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "agent-service"))
from app.llm import LLMClient  # noqa: E402
from app.project import load_project  # noqa: E402
from app.router import route  # noqa: E402

project = load_project()
slm, llm = LLMClient("slm"), LLMClient("llm")
easy = [q for q in project.questions if q["difficulty"] == "easy" and q["label"] != "other"][:2]
hard = [q for q in project.questions if q["difficulty"] == "hard"][:1]
other = [q for q in project.questions if q["label"] == "other"][:1]
print(f"Project: {project.name}  |  threshold {project.router['confidence_threshold']}\n")
for q in easy + hard + other:
    d = route(q["question"], project, slm, llm, q["label"])
    print(f"{q['question']}\n   -> {d['model_used'].upper()} | label {d['label']} (expected {q['label']}) | {d['reason']}\n")
