"""Offline tests of tools/branches.py's stale-branch rules against a fake GitHub.

Run with ``python -m unittest discover -s tools -p "test_*.py"`` (the ``plans-check`` job does).
Each rule has a case that must delete and a case that must keep, so a rule that silently stops
firing, or starts sweeping, fails here.
"""

from __future__ import annotations

import argparse
import base64
import datetime as dt
import sys
import tempfile
import unittest
import unittest.mock
import urllib.error
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import branches as br  # noqa: E402

NOW = dt.datetime(2026, 11, 28, 12, 0, tzinfo=dt.timezone.utc)
MAIN_TREE = {"src/a.py": "blob-a", "results/r.csv": "blob-r", "docs/d.md": "blob-d"}


def iso(days_ago: float) -> str:
    return (NOW - dt.timedelta(days=days_ago)).strftime("%Y-%m-%dT%H:%M:%SZ")


class FakeGitHub(br.GitHub):
    """Serves the calls ``classify`` makes from a table of branches."""

    def __init__(self, branches: dict, repo_keep: str | None = None, truncated: bool = False,
                 open_prs: tuple = (), closed_prs: tuple = ()) -> None:
        super().__init__("esbraun/cleverly-tmle", None)
        self.branches = {"main": {"sha": "m0", "age": 0, "compare": {"status": "identical"}},
                         **branches}
        self.repo_keep = repo_keep
        self.truncated = truncated
        self.open_prs = open_prs
        self.closed_prs = closed_prs

    def pages(self, path: str) -> list:
        if path.startswith("/pulls?state=open"):
            return [self._pr(head) for head in self.open_prs]
        if path.startswith("/pulls?state=closed"):
            return [self._pr(head, self.branches[head]["sha"]) for head in self.closed_prs]
        if path == "/branches":
            return [{"name": n, "commit": {"sha": b["sha"]}} for n, b in self.branches.items()]
        raise AssertionError(path)

    def _pr(self, head: str, sha: str = "x") -> dict:
        repo = {"full_name": self.repo}
        return {"number": 7, "head": {"ref": head, "sha": sha, "repo": repo}, "base": {"ref": "main"}}

    def call(self, method: str, path: str, body: dict | None = None) -> object:
        assert method == "GET", (method, path)
        if path == "":
            return {"default_branch": "main"}
        if path.startswith("/commits/"):
            sha = path.rsplit("/", 1)[1]
            age = next(b["age"] for b in self.branches.values() if b["sha"] == sha)
            return {"commit": {"committer": {"date": iso(age)}}}
        if path.startswith("/compare/main..."):
            sha = path.rsplit("...", 1)[1]
            return next(b["compare"] for b in self.branches.values() if b["sha"] == sha)
        if path.startswith("/git/trees/"):
            tree = [{"path": p, "sha": s, "type": "blob"} for p, s in MAIN_TREE.items()]
            return {"truncated": self.truncated, "tree": tree}
        if path.startswith(f"/contents/{br.REPO_KEEP_PATH}"):
            if self.repo_keep is None:
                raise urllib.error.HTTPError(path, 404, "Not Found", None, None)
            return {"content": base64.b64encode(self.repo_keep.encode()).decode()}
        raise AssertionError(path)

    def last_push(self, name: str) -> dt.datetime | None:
        return None


def diverged(*files: tuple[str, str, str]) -> dict:
    """A comparison whose branch changed ``(filename, status, blob sha)`` files."""
    return {"status": "diverged",
            "files": [{"filename": f, "status": st, "sha": sha} for f, st, sha in files]}


class ClassifyTest(unittest.TestCase):
    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        (root / "rows" / "X6").mkdir(parents=True)
        (root / "TRACKER.md").write_text("runner branch `claude/x6-held` @ abc\n", encoding="utf-8")
        (root / "tools").mkdir()
        (root / "tools" / "branch-keep.txt").write_text(
            "cleverly-tmle  claude/plans-kept  audit copy\n", encoding="utf-8")
        for name, value in (("ROOT", root), ("KEEP_FILE", root / "tools" / "branch-keep.txt")):
            patcher = unittest.mock.patch.object(br, name, value)
            patcher.start()
            self.addCleanup(patcher.stop)
        self.args = argparse.Namespace(grace_days=14, done_grace_days=3)

    def judge(self, gh: FakeGitHub) -> dict[str, br.Branch]:
        _, out = br.classify(gh, self.args, NOW)
        return {b.name: b for b in out}

    def test_results_copied_to_main_are_stale(self) -> None:
        gh = FakeGitHub({"runner/done": {"sha": "s1", "age": 5, "compare": diverged(
            ("results/r.csv", "modified", "blob-r"), ("docs/d.md", "added", "blob-d"))}})
        self.assertIn("same in main", self.judge(gh)["runner/done"].why)

    def test_one_file_not_on_main_keeps_a_young_branch(self) -> None:
        gh = FakeGitHub({"runner/open": {"sha": "s1", "age": 5, "compare": diverged(
            ("results/r.csv", "modified", "blob-r"), ("results/new.csv", "added", "blob-n"))}})
        b = self.judge(gh)["runner/open"]
        self.assertEqual(b.why, "")
        self.assertIn("within 14 days", b.keep)

    def test_removed_file_still_on_main_is_not_content_on_main(self) -> None:
        gh = FakeGitHub({"part/rm": {"sha": "s1", "age": 5, "compare": diverged(
            ("src/a.py", "removed", "0" * 40))}})
        self.assertIn("within 14 days", self.judge(gh)["part/rm"].keep)

    def test_file_cap_rename_and_null_sha_keep_the_branch(self) -> None:
        many = [(f"results/{i}.csv", "added", "blob-r") for i in range(br.COMPARE_FILE_LIMIT)]
        renamed = diverged(("results/r.csv", "renamed", "blob-r"))
        renamed["files"][0]["previous_filename"] = "src/a.py"
        gh = FakeGitHub({"capped": {"sha": "s1", "age": 5, "compare": diverged(*many)},
                         "renamed": {"sha": "s2", "age": 5, "compare": renamed},
                         "null-sha": {"sha": "s3", "age": 5, "compare": diverged(
                             ("results/none.csv", "added", None))}})
        got = self.judge(gh)
        for name in ("capped", "renamed", "null-sha"):
            self.assertIn("within 14 days", got[name].keep, name)

    def test_removing_a_file_main_also_lacks_is_done(self) -> None:
        gh = FakeGitHub({"part/rm-done": {"sha": "s1", "age": 5, "compare": diverged(
            ("src/gone.py", "removed", "0" * 40))}})
        self.assertIn("same in main", self.judge(gh)["part/rm-done"].why)

    def test_truncated_tree_disables_the_rule(self) -> None:
        gh = FakeGitHub({"runner/done": {"sha": "s1", "age": 5, "compare": diverged(
            ("results/r.csv", "modified", "blob-r"))}}, truncated=True)
        self.assertIn("within 14 days", self.judge(gh)["runner/done"].keep)

    def test_content_on_main_waits_for_the_done_grace(self) -> None:
        gh = FakeGitHub({"runner/fresh": {"sha": "s1", "age": 1, "compare": diverged(
            ("results/r.csv", "modified", "blob-r"))}})
        self.assertIn("within 3 days", self.judge(gh)["runner/fresh"].keep)

    def test_protections_win_over_content_on_main(self) -> None:
        same = diverged(("results/r.csv", "modified", "blob-r"))
        gh = FakeGitHub(
            {"claude/x6-held": {"sha": "s1", "age": 20, "compare": same},
             "claude/plans-kept": {"sha": "s2", "age": 20, "compare": same},
             "outside/held": {"sha": "s3", "age": 20, "compare": same},
             "outside/pr": {"sha": "s4", "age": 20, "compare": same}},
            repo_keep="# comment\noutside/*  an outside contributor's audit branch\n",
            open_prs=("outside/pr",))
        got = self.judge(gh)
        self.assertEqual(got["claude/x6-held"].keep, "named in a live plans file")
        self.assertIn("audit copy", got["claude/plans-kept"].keep)
        self.assertIn(".github/branch-keep.txt: an outside contributor", got["outside/held"].keep)
        self.assertEqual(got["outside/pr"].keep, "open PR #7")

    def test_missing_repo_keep_file_keeps_nothing_extra(self) -> None:
        gh = FakeGitHub({"old/idle": {"sha": "s1", "age": 20, "compare": diverged(
            ("results/new.csv", "added", "blob-n"))}})
        self.assertIn("no activity for 14 days", self.judge(gh)["old/idle"].why)

    def test_tip_in_main_and_closed_pr_tip(self) -> None:
        gh = FakeGitHub({"merged": {"sha": "s1", "age": 5, "compare": {"status": "behind"}},
                         "closed": {"sha": "s2", "age": 5, "compare": diverged(
                             ("results/new.csv", "added", "blob-n"))}},
                        closed_prs=("closed",))
        got = self.judge(gh)
        self.assertEqual(got["merged"].why, "tip already in main")
        self.assertIn("closed at this tip", got["closed"].why)


if __name__ == "__main__":
    unittest.main()
