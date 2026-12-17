"""Print PROJECT=<id> for GitHub Actions, so CI checks the learner's own project.

Order: a project id in the PR title ("L05 · it-service-desk"), then the learner ID in the title
or in the fork's name (pwc-l05), then the course default (invoice-compliance).
Used as:  python tools/ci_project.py >> "$GITHUB_ENV"
"""
import json
import os
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BY_LEARNER = {  # same as projects/<id>/README.md
    "L01": "invoice-compliance", "L02": "audit-evidence", "L03": "expense-policy", "L04": "vendor-onboarding",
    "L05": "it-service-desk", "L06": "contract-clause-risk", "L07": "hr-policy-leave", "L08": "cloud-cost",
    "L09": "regulatory-tracker", "L10": "sales-proposal", "L11": "incident-postmortem",
}
DEFAULT = "invoice-compliance"


def main():
    projects = {p.name for p in (ROOT / "projects").iterdir() if (p / "project.yaml").exists()}
    title, repo = "", os.environ.get("GITHUB_REPOSITORY", "").split("/")[-1]
    event = os.environ.get("GITHUB_EVENT_PATH")
    if event and Path(event).exists():
        data = json.loads(Path(event).read_text(encoding="utf-8"))
        pr = data.get("pull_request") or {}
        title = pr.get("title", "")
        repo = (pr.get("head") or {}).get("repo", {}).get("name", repo) if pr else repo
    project = next((p for p in sorted(projects, key=len, reverse=True) if p in title.lower()), None)
    if not project:
        m = re.search(r"\bL(\d{2})\b", title.upper()) or re.search(r"pwc-l(\d{2})", repo.lower())
        project = BY_LEARNER.get(f"L{m.group(1)}") if m else None
    print(f"PROJECT={project or DEFAULT}")


if __name__ == "__main__":
    main()
