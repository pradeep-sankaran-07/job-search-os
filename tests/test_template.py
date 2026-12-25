"""The folder must hang together, and must hold nobody's personal details."""
import re
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILLS = sorted((ROOT / ".agents" / "skills").glob("*/SKILL.md"))
TEXTS = [ROOT / "AGENTS.md", ROOT / "README.md", ROOT / "HOW_TO_USE.md", *SKILLS, *(ROOT / "routines").glob("*.md"),
         *(ROOT / "templates").glob("*.md"), ROOT / "docs" / "guide.html"]
NAMES = {p.parent.name for p in SKILLS}


class TemplateTest(unittest.TestCase):
    def test_every_skill_is_well_formed_and_listed(self):
        rules = (ROOT / "AGENTS.md").read_text(encoding="utf-8")
        for path in SKILLS:
            head = re.match(r"---\nname: ([a-z0-9-]+)\ndescription: >-\n  (.+)\n---\n", path.read_text(encoding="utf-8"))
            self.assertTrue(head, path)
            self.assertEqual(head.group(1), path.parent.name)
            self.assertLess(len(head.group(2)), 1024)
            self.assertIn(f"`{path.parent.name}`", rules)
            self.assertIn("`AGENTS.md`", path.read_text(encoding="utf-8"))
        self.assertLess(len(rules.encode()), 8192)

    def test_everything_mentioned_exists(self):
        for path in TEXTS:
            text = path.read_text(encoding="utf-8")
            for ref in re.findall(r"(?:scripts|routines|templates|docs)/[\w.-]+\.\w+", text):
                self.assertTrue((ROOT / ref).exists(), f"{path.name}: {ref}")
            for ref in re.findall(r"(?:skill |use |[Rr]un |with |in |is )`(?!my-search`)([a-z]+(?:-[a-z]+)+)`", text):
                self.assertIn(ref, NAMES, f"{path.name}: {ref}")

    def test_commands_in_the_instructions_are_real(self):
        for script in ("tracker.py", "job_boards.py"):
            out = subprocess.run([sys.executable, str(ROOT / "scripts" / script), "--help"], capture_output=True, text=True)
            known = set(re.search(r"\{([\w,]+)\}", out.stdout).group(1).split(","))
            for path in TEXTS:
                for used in re.findall(re.escape(script) + r" ([a-z]+)", path.read_text(encoding="utf-8")):
                    self.assertIn(used, known, f"{path.name}: {script} {used}")

    def test_claude_copy_is_in_step(self):
        self.assertEqual(subprocess.run([sys.executable, str(ROOT / "scripts" / "sync_skills.py"), "--check"],
                                        capture_output=True).returncode, 0)

    def test_nothing_personal_is_committed(self):
        listed = subprocess.run(["git", "ls-files", "-co", "--exclude-standard"], cwd=ROOT, capture_output=True, text=True)
        if listed.returncode:
            self.skipTest("not a git folder")
        files = [f for f in listed.stdout.splitlines() if (ROOT / f).is_file()]
        self.assertEqual([f for f in files if f.startswith("my-search/")], ["my-search/README.md"])
        secret = re.compile(r"[\w.+-]+@[\w-]+\.[a-z]{2,}|\+\d{2}[ \d]{8,}|/Users/\w+|gh[pousr]_\w{20,}|github_pat_\w+|sk-\w{20,}")
        for name in files:
            if name.endswith((".pdf", ".png")):
                continue
            hits = [h for h in secret.findall((ROOT / name).read_text(encoding="utf-8")) if not h.startswith("gh[")]
            self.assertEqual(hits, [], name)


if __name__ == "__main__":
    unittest.main()
