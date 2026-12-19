"""Supplemental evidence completeness checker, not an official evaluator."""
import argparse
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
IDS = {f"D5-{i:02d}" for i in range(1, 11)}
OPTIONAL = {"D5-05", "D5-06", "D5-07"}
CORE = IDS - OPTIONAL
STATUSES = {"not_started", "in_progress", "evidence_ready", "blocked", "deferred"}

def inspect(data, root):
    errors = []
    for field in ("learner_id", "project", "branch", "baseline_sha"):
        if not isinstance(data.get(field), str) or not data[field].strip():
            errors.append(f"Missing {field}")
    if not re.fullmatch(r"[0-9a-fA-F]{7,40}", data.get("baseline_sha", "")):
        errors.append("baseline_sha must be a commit SHA")
    if data.get("mode") not in ("mock", "live", "mixed"):
        errors.append("mode must be mock/live/mixed")
    items = data.get("items", [])
    if not isinstance(items, list) or any(not isinstance(x, dict) for x in items):
        return [], errors + ["items must be a list of objects"]
    if len(items) != 10 or {x.get("id") for x in items} != IDS:
        errors.append("Exactly ten unique D5 items are required")
    rows = []
    root = root.resolve()
    for item in items:
        ident, status = item.get("id"), item.get("status")
        notes, paths = item.get("notes", ""), item.get("evidence", [])
        valid = isinstance(paths, list) and all(isinstance(p, str) for p in paths)
        if not valid:
            errors.append(f"{ident}: evidence must be a list of paths")
            paths = []
        if status not in STATUSES:
            errors.append(f"{ident}: invalid status")
        if status == "deferred" and ident not in OPTIONAL:
            errors.append(f"{ident}: only optional cloud items may be deferred")
        if status in {"blocked", "deferred"} and (not isinstance(notes, str) or not notes.strip()):
            errors.append(f"{ident}: describe blocker or deferral plan")
        if status == "evidence_ready" and not paths:
            errors.append(f"{ident}: no evidence files")
        for path in paths:
            rel = Path(path)
            p = (root / rel).resolve()
            if rel.is_absolute() or not p.is_relative_to(root) or not p.is_file():
                errors.append(f"{ident}: missing or unsafe evidence path {path}")
            elif p.is_relative_to(root / "activities/day5") or p.name.startswith(".env") or ".git" in p.parts:
                errors.append(f"{ident}: fixture or prohibited evidence path {path}")
        rows.append((ident, status, len(paths)))
    return rows, errors

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--evidence", default="progress/day5-evidence.json")
    args = parser.parse_args()
    src = ROOT / args.evidence
    try:
        data = json.loads(src.read_text(encoding="utf-8"))
        if not isinstance(data, dict):
            raise ValueError("Expected a JSON object")
        rows, errors = inspect(data, ROOT)
    except (OSError, ValueError, TypeError) as exc:
        print(f"Cannot read evidence: {exc}")
        return 2
    ready = sum(i in CORE and status == "evidence_ready" for i, status, _ in rows)
    cloud_ready = sum(i in OPTIONAL and status == "evidence_ready" for i, status, _ in rows)
    cloud_deferred = sum(i in OPTIONAL and status in {"blocked", "deferred"} for i, status, _ in rows)
    lines = ["# Day 5 evidence completeness (self-reported; not marks)", "",
             f"Core evidence-ready declarations: {ready}/7 | Optional cloud ready: {cloud_ready}/3 | Optional blocked/deferred: {cloud_deferred}/3",
             "Docker and live Azure are optional; provide local/design alternatives for review. No scores are assigned.",
             "Evidence presence is not proof of correctness; trainer must review. Mock and live evidence are not interchangeable.",
             "", "| Item | Priority | Status | File count |", "|---|---|---|---:|"]
    lines += [f"| {i} | {'optional cloud' if i in OPTIONAL else 'core'} | {s} | {n} |" for i, s, n in rows]
    lines += ["", "## Validation"] + ([f"- {x}" for x in errors] if errors else ["- Evidence format valid; not a pass decision."])
    out = ROOT / "progress/DAY5_READINESS.md"
    out.parent.mkdir(exist_ok=True)
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    return 2 if errors else (0 if ready == len(CORE) else 1)

if __name__ == "__main__":
    raise SystemExit(main())
