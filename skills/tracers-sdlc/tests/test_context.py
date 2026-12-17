"""Exercise the installed helper against disposable Git repositories."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

HELPER = Path(__file__).resolve().parents[1] / "scripts" / "context.py"


class ContextTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.repo = Path(tmp.name) / "project"
        self.repo.mkdir()
        self.env = dict(os.environ, GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1")
        self.git("init", "-q")
        self.git("config", "user.name", "Test")
        self.git("config", "user.email", "test@example.invalid")

    def git(self, *args):
        return subprocess.check_output(["git", *args], cwd=self.repo, env=self.env).strip()

    def save(self, name, body):
        (self.repo / name).write_text(body, encoding="utf-8")
        self.git("add", "--", name)
        self.git("commit", "-qm", "Decision", "-m", body)
        return self.git("rev-parse", "HEAD").decode()

    def call(self, *args, error=False, cwd=None, env=None):
        r = subprocess.run([sys.executable, str(HELPER), *args],
                           cwd=cwd or self.repo, capture_output=True, env=env or self.env)
        if error:
            self.assertNotEqual(r.returncode, 0)
            self.assertFalse(r.stdout)
            return
        self.assertEqual(r.returncode, 0, r.stderr)
        return json.loads(r.stdout)

    def test_relevant_history_and_limits(self):
        for n in range(9):
            self.save("report", "revision %d" % n)
        latest = self.save("report", "OPS-8 overrides OPS-5\n" + "x" * 1300)
        base = self.save("other", "unrelated")
        result = self.call("report", "report")
        self.assertEqual(result["base"], base)
        self.assertEqual(result["paths"], ["report"])
        self.assertEqual(len(result["commits"]), 8)
        self.assertTrue(result["more"])
        head = result["commits"][0]
        self.assertEqual(head["commit"], latest)
        self.assertIn("OPS-8 overrides OPS-5", head["message"])
        self.assertTrue(head["truncated"])
        self.assertEqual(len(head["message"]), 1200)

    def test_staged_rename_and_no_mutation(self):
        self.save("old name", "Original policy")
        self.save("unrelated", "Unrelated policy")
        self.git("mv", "old name", "new name")
        (self.repo / "unrelated").write_text("draft")
        before = self.git("status", "--porcelain"), self.git("diff", "--cached"), self.git("diff")
        result = self.call("--staged")
        self.assertEqual(set(result["paths"]), {"old name", "new name"})
        self.assertEqual(len(result["commits"]), 1)
        self.assertIn("Original policy", result["commits"][0]["message"])
        self.assertEqual(before, (self.git("status", "--porcelain"),
                                  self.git("diff", "--cached"), self.git("diff")))

    def test_review_includes_governing_spec_outside_diff(self):
        self.save("report", "Original credit")
        revision = self.save("policy.md", "Supersede the original credit")
        (self.repo / "report").write_text("proposed logic")
        self.git("add", "report")
        result = self.call("--staged", "--", "policy.md")
        self.assertEqual(result["paths"], ["report", "policy.md"])
        self.assertEqual(result["commits"][0]["commit"], revision)
        self.assertEqual(len(result["commits"]), 2)

    def test_literal_path_and_new_file(self):
        self.save("a1", "No")
        self.save("a[1]", "Yes")
        self.assertEqual(len(self.call("--", "a[1]")["commits"]), 1)
        self.assertEqual(self.call("not-yet-created")["commits"], [])
        self.assertEqual(self.call("--", ":(exclude)a1")["commits"], [])

    def test_unavailable_history_and_limits(self):
        self.call("no-commit", error=True)
        self.save("report", "some rule")
        for args in [(), ("--staged",), ("../other",), (".",),
                     (str(self.repo),), tuple(str(i) for i in range(41))]:
            self.call(*args, error=True)
        self.call("report", error=True, cwd=self.repo.parent)
        self.call("report", error=True, env=dict(self.env, PATH=""))

    def test_shallow_history(self):
        self.save("report", "first")
        self.save("report", "second")
        clone = self.repo.parent / "copy"
        self.git("clone", "--depth=1", "-q", self.repo.as_uri(), str(clone))
        result = self.call("report", cwd=clone)
        self.assertTrue(result["shallow"])
        self.assertEqual(len(result["commits"]), 1)


if __name__ == "__main__":
    unittest.main()
