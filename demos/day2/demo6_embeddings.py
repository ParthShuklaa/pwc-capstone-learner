"""Demo 1b: embeddings. Similar meaning = high similarity, even with no shared words.
Run from agent-service/:  python ../demos/day2/demo6_embeddings.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "agent-service"))
from app import config  # noqa: E402
from app.embeddings import cosine, embed, search  # noqa: E402
from app.project import load_project  # noqa: E402

SENTENCES = [                                       # CHANGE: try your own project's phrases
    "How many leave days do I have left?",
    "What is my remaining holiday balance?",
    "The printer on floor 4 shows an error",
]
vecs = embed(SENTENCES)
print(f"Mode: {config.MODE}  |  vector length: {len(vecs[0])}\n")
for i in range(len(SENTENCES)):
    for j in range(i + 1, len(SENTENCES)):
        print(f"{cosine(vecs[i], vecs[j]):.2f}  '{SENTENCES[i]}'  vs  '{SENTENCES[j]}'")

project = load_project()
query = "remaining holidays"                        # CHANGE: a phrase your users would type
print(f"\nSearch '{query}' in {project.id}/kb.jsonl by meaning:")
for doc, score in search(query, project.kb):
    print(f"   {score:.2f}  {doc['title']}: {doc['text'][:70]}")
if config.MODE == "mock":
    print("\nMock mode uses a small teaching vocabulary. MODE=live calls a real embedding model.")
