#!/usr/bin/env python3
"""For people who edit this template: copy the skills to where Claude looks for them.

.agents/skills is the master (ChatGPT and Codex read it). .claude/skills is an
exact copy. Run this after changing a skill, or with --check to compare.
"""
import filecmp
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MASTER, COPY = ROOT / ".agents" / "skills", ROOT / ".claude" / "skills"


def files(folder):
    return {p.relative_to(folder) for p in folder.rglob("*") if p.is_file() and p.name != ".DS_Store"}


def in_step():
    return files(MASTER) == files(COPY) and all(
        filecmp.cmp(MASTER / name, COPY / name, shallow=False) for name in files(MASTER))


if __name__ == "__main__":
    if "--check" not in sys.argv:
        shutil.rmtree(COPY, ignore_errors=True)
        shutil.copytree(MASTER, COPY, ignore=shutil.ignore_patterns(".DS_Store"))
    print("in step" if in_step() else "The two skill folders differ. Run: python3 scripts/sync_skills.py")
    sys.exit(0 if in_step() else 1)
