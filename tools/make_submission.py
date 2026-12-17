"""Make today's progress zip to share with the trainer.

    python tools/make_submission.py --day 3 --learner L05

What it does:
  1. Runs `python tools/check_progress.py --day N` so progress/PROGRESS.md is fresh (skip with --no-check).
  2. Zips your repo into submissions/pwc-<learner>-<project>-day<N>.zip, leaving out .env, .venv,
     node_modules, .git, build output and the trainer demos.
  3. Adds SUBMISSION.txt (learner, project, day, time, last commit) and prints any warnings.

Upload the zip it prints. Values you can change are marked # CHANGE.
"""
import argparse
import re
import subprocess
import sys
import zipfile
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# Folders and files never put in the zip
SKIP_DIRS = {".git", ".venv", "venv", "node_modules", "dist", "__pycache__", ".pytest_cache",
             "submissions", ".data", "demos", ".mypy_cache", ".ruff_cache"}
SKIP_FILES = {".env", "status.json"}
MAX_FILE_MB = 5  # CHANGE: files bigger than this are left out (datasets, model files)
SECRET_PATTERNS = [r"sk-[A-Za-z0-9]{20,}", r"ghp_[A-Za-z0-9]{20,}",
                   r"(?i)(api[_-]?key|secret|password)\s*[=:]\s*['\"]?[A-Za-z0-9/+_\-]{16,}"]


def read_project():
    env = ROOT / ".env"
    if env.exists():
        for line in env.read_text(encoding="utf-8", errors="ignore").splitlines():
            m = re.match(r"\s*PROJECT\s*=\s*([\w\-]+)", line)
            if m:
                return m.group(1)
    return None


def read_learner_from_log():
    log = ROOT / "progress" / "DAILY_LOG.md"
    if log.exists():
        m = re.search(r"Learner ID:\s*(L\d{2})", log.read_text(encoding="utf-8", errors="ignore"))
        if m:
            return m.group(1)
    return None


def last_commit():
    try:
        out = subprocess.run(["git", "log", "-1", "--format=%h %ad %s", "--date=iso"], cwd=ROOT,
                             capture_output=True, text=True, timeout=20)
        return out.stdout.strip() or "no commits"
    except Exception:
        return "git not available"


def files_to_zip():
    for p in sorted(ROOT.rglob("*")):
        rel = p.relative_to(ROOT)
        if any(part in SKIP_DIRS for part in rel.parts) or not p.is_file():
            continue
        if p.name in SKIP_FILES or (p.name.startswith(".env") and p.name != ".env.example"):
            continue
        if p.stat().st_size > MAX_FILE_MB * 1024 * 1024:
            print(f"  left out (over {MAX_FILE_MB} MB): {rel}")
            continue
        yield p, rel


def main():
    ap = argparse.ArgumentParser(description="Make today's progress zip")
    ap.add_argument("--day", type=int, required=True, help="training day, for example 3")
    ap.add_argument("--learner", help="your learner ID, for example L05 (read from DAILY_LOG.md if left out)")
    ap.add_argument("--no-check", action="store_true", help="do not run check_progress first")
    a = ap.parse_args()

    learner = (a.learner or read_learner_from_log() or "").upper()
    project = read_project()
    warnings = []
    if not re.fullmatch(r"L\d{2}", learner):
        sys.exit("Give your learner ID: python tools/make_submission.py --day 3 --learner L05")
    if not project:
        warnings.append("PROJECT is not set in .env (copy .env.example to .env and set PROJECT=<your project id>)")
        project = "unknown-project"
    elif not (ROOT / "projects" / project).is_dir():
        warnings.append(f"PROJECT={project} is not a folder in projects/")

    if not a.no_check:
        print(f"Running check_progress for Day {a.day} ...")
        subprocess.run([sys.executable, str(ROOT / "tools" / "check_progress.py"), "--day", str(a.day)], cwd=ROOT)

    progress = ROOT / "progress" / "PROGRESS.md"
    if not progress.exists():
        warnings.append("progress/PROGRESS.md is missing: run python tools/check_progress.py --day N")
    log = ROOT / "progress" / "DAILY_LOG.md"
    log_text = log.read_text(encoding="utf-8", errors="ignore") if log.exists() else ""
    m = re.search(rf"## Day {a.day}\b.*?(?=\n## Day |\Z)", log_text, re.S)
    if not m or re.search(r"- Done:\s*$", m.group(0), re.M):
        warnings.append(f"Fill in the Day {a.day} section of progress/DAILY_LOG.md (Done, Stuck on)")
    if not (ROOT / "ai-log" / f"day-{a.day}.md").exists():
        warnings.append(f"ai-log/day-{a.day}.md not found: add your prompts, what you kept and what you rejected")

    out_dir = ROOT / "submissions"
    out_dir.mkdir(exist_ok=True)
    zip_path = out_dir / f"pwc-{learner.lower()}-{project}-day{a.day}.zip"
    stamp = datetime.now().strftime("%Y-%m-%d %H:%M")
    count = 0
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as z:
        for p, rel in files_to_zip():
            if p.suffix in {".py", ".js", ".jsx", ".mjs", ".ts", ".json", ".yaml", ".yml", ".md", ".txt"}:
                text = p.read_text(encoding="utf-8", errors="ignore")
                if any(re.search(pat, text) for pat in SECRET_PATTERNS):
                    warnings.append(f"possible key or password in {rel}: remove it, then run this again")
            z.write(p, f"pwc-{learner.lower()}/{rel.as_posix()}")
            count += 1
        manifest = (f"Learner: {learner}\nProject: {project}\nDay: {a.day}\nMade: {stamp}\n"
                    f"Last commit: {last_commit()}\nFiles: {count}\n")
        if warnings:
            manifest += "Warnings:\n" + "".join(f"- {w}\n" for w in warnings)
        z.writestr(f"pwc-{learner.lower()}/SUBMISSION.txt", manifest)

    size_kb = zip_path.stat().st_size // 1024
    print(f"\nZip ready: {zip_path.relative_to(ROOT)} ({count} files, {size_kb} KB)")
    for w in warnings:
        print(f"  ! {w}")
    print("Upload this zip in the submission form before 5:00 pm.")


if __name__ == "__main__":
    main()
