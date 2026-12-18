"""Trainer view: one table of every learner's progress, read from the learner/l0X branches.

Run in the lab repo (the trainer's private copy), from its top folder, after installing the packages once:
    pip install -r agent-service/requirements.txt pyyaml
    (cd api && npm ci) ; (cd web && npm ci)          # optional: needed for the JavaScript checks
    python tools/track_progress.py                    # today's day, cut-off 17:15 IST
    python tools/track_progress.py --day 4 --cutoff "2026-12-18T17:15:00+05:30"

For each learner branch it takes the last commit before the cut-off, runs tools/check_progress.py for the day
in a separate worktree, and writes progress/TRACKER.md (table) and progress/tracker.csv.
The GitHub workflow tracker.yml runs the same thing at 5:20 pm and saves the result on the `tracker` branch.
"""
import argparse
import csv
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
IST = timezone(timedelta(hours=5, minutes=30))
PILOT_DAYS = {"2026-12-15": 1, "2026-12-16": 2, "2026-12-17": 3, "2026-12-18": 4, "2026-12-19": 5, "2026-12-21": 6}  # CHANGE for a new batch
PROJECTS = {  # learner -> project, same as projects/<id>/README.md
    "l02": "audit-evidence", "l03": "expense-policy", "l04": "vendor-onboarding", "l05": "it-service-desk",
    "l06": "contract-clause-risk", "l07": "hr-policy-leave", "l08": "cloud-cost", "l09": "regulatory-tracker",
    "l10": "sales-proposal", "l11": "incident-postmortem", "l12": "data-privacy-governance",
}


def git(*args, cwd=ROOT, check=False):
    p = subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True)
    if check and p.returncode:
        raise RuntimeError(p.stderr.strip())
    return p.stdout.strip()


def load_map(path):
    """progress/branch-map.csv: learner,branch  (for learners who pushed to a branch with another name)."""
    out = {}
    if path and Path(path).exists():
        for row in csv.DictReader(open(path, encoding="utf-8")):
            lid, br = row.get("learner", "").strip().lower(), row.get("branch", "").strip()
            if lid and br:
                out[lid] = br
    return out


def learner_branches(branch_map):
    """learner id -> branch name on origin. learner/l0X by default, or the name in branch-map.csv."""
    git("fetch", "--quiet", "--prune", "origin", "+refs/heads/*:refs/remotes/origin/*")
    remote = set(git("for-each-ref", "--format=%(refname:strip=3)", "refs/remotes/origin").split())
    found = {}
    for lid in PROJECTS:
        for br in (branch_map.get(lid), f"learner/{lid}"):
            if br and br in remote:
                found[lid] = br
                break
    return found


def link_node_modules(src_root, dst_root):
    for js in ("api", "web"):
        src, dst = src_root / js / "node_modules", dst_root / js / "node_modules"
        if src.exists() and not dst.exists() and (dst_root / js).exists():
            try:
                dst.symlink_to(src, target_is_directory=True)
            except OSError:
                shutil.copytree(src, dst, symlinks=True)


def day_log_filled(tree, day):
    log = tree / "progress" / "DAILY_LOG.md"
    if not log.exists():
        return False
    m = re.search(rf"##\s*Day {day}\b.*?(?=\n##\s*Day |\Z)", log.read_text(errors="ignore"), re.S)
    return bool(m and re.search(r"- Done:[ \t]*\S", m.group(0)))


def check_one(lid, branch, day, cutoff, work):
    ref = f"refs/remotes/origin/{branch}"
    sha = git("rev-list", "-1", f"--before={cutoff}", ref)
    row = {"learner": lid.upper(), "project": PROJECTS.get(lid, "?"), "branch": branch, "commit": sha[:7] if sha else "",
           "commits_today": 0, "auto": "", "review_ready": "", "daily_log": "", "ai_log": "", "tag": "", "notes": ""}
    if not sha:
        row["notes"] = "no commit before cut-off"
        return row
    day_start = cutoff.replace(hour=0, minute=0, second=0).isoformat()
    own = git("log", "--format=%h", f"--since={day_start}", f"--before={cutoff.isoformat()}", sha, "^refs/remotes/origin/main")
    row["commits_today"] = len(own.split()) if own else 0
    tags = git("tag", "--points-at", sha)
    row["tag"] = "yes" if re.search(rf"day{day}-{lid}-submit|{lid}-day{day}-submit", tags, re.I) else "no"
    tree = work / lid
    if tree.exists():
        git("worktree", "remove", "--force", str(tree))
    git("worktree", "add", "--detach", "--force", str(tree), sha, check=True)
    try:
        link_node_modules(ROOT, tree)
        env = {**os.environ, "PROJECT": PROJECTS.get(lid, "invoice-compliance"), "MODE": "mock"}
        subprocess.run([sys.executable, "tools/check_progress.py", "--day", str(day)], cwd=tree, env=env,
                       capture_output=True, text=True, timeout=900)
        status = tree / "progress" / "status.json"
        if status.exists():
            d = json.loads(status.read_text())["days"][0]
            if d["status"] == "locked":
                row["notes"] = f"day{day} code not merged (git pull origin main)"
            auto = [c for c in d["checks"] if c["kind"] == "automated"]
            rev = [c for c in d["checks"] if c["kind"] == "reviewer"]
            row["auto"] = f"{d['auto_points']}/{d['auto_max']}"
            row["review_ready"] = f"{sum(c['status'] in ('pass', 'review') for c in rev)}/{len(rev)}"
            failing = [str(c["n"]) for c in auto if c["status"] != "pass"]
            if failing and not row["notes"]:
                row["notes"] = "automated checks failing: " + ", ".join(failing)
        else:
            row["notes"] = "check_progress did not run"
        row["daily_log"] = "yes" if day_log_filled(tree, day) else "no"
        ai = tree / "ai-log" / f"day-{day}.md"
        template = git("show", f"refs/remotes/origin/main:ai-log/day-{day}.md")
        row["ai_log"] = "yes" if ai.exists() and ai.read_text(errors="ignore").strip() != template.strip() else "no"
    finally:
        git("worktree", "remove", "--force", str(tree))
    return row


def main():
    now = datetime.now(IST)
    ap = argparse.ArgumentParser()
    ap.add_argument("--day", type=int, default=PILOT_DAYS.get(now.date().isoformat()))
    ap.add_argument("--cutoff", default=now.replace(hour=17, minute=15, second=0, microsecond=0).isoformat())
    ap.add_argument("--map", default=str(ROOT / "progress" / "branch-map.csv"), help="learner,branch CSV for branches with other names")
    a = ap.parse_args()
    if not a.day:
        sys.exit("Not a pilot day: pass --day N")
    cutoff = datetime.fromisoformat(a.cutoff)
    work = Path(tempfile.mkdtemp(prefix="track-"))
    branches = learner_branches(load_map(a.map))
    rows = [check_one(lid, br, a.day, cutoff, work) for lid, br in sorted(branches.items())]
    missing = sorted(set(PROJECTS) - set(branches))
    rows += [{"learner": m.upper(), "project": PROJECTS[m], "notes": "no branch found (add it to progress/branch-map.csv)"} for m in missing]
    rows.sort(key=lambda r: r["learner"])

    cols = ["learner", "project", "branch", "commit", "commits_today", "auto", "review_ready", "daily_log", "ai_log", "tag", "notes"]
    out = ROOT / "progress"
    with open(out / "tracker.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        w.writerows({c: r.get(c, "") for c in cols} for r in rows)
    md = [f"# Day {a.day} progress (cut-off {cutoff:%d %b %H:%M} IST, made {now:%d %b %H:%M})", "",
          "| Learner | Project | Branch | Commit | Own commits today | Automated | Reviewer checks ready | Daily log | AI log | Tagged | Notes |",
          "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
    md += [f"| {r['learner']} | {r['project']} | {r.get('branch', '')} | {r.get('commit', '')} | {r.get('commits_today', '')} | {r.get('auto', '')} | "
           f"{r.get('review_ready', '')} | {r.get('daily_log', '')} | {r.get('ai_log', '')} | {r.get('tag', '')} | {r.get('notes', '')} |" for r in rows]
    (out / "TRACKER.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))
    shutil.rmtree(work, ignore_errors=True)


if __name__ == "__main__":
    main()
