"""Offline tests of tools/tracker_drift.py against a fake GitHub.

Run with ``python -m unittest discover -s tools -p "test_*.py"`` (the ``plans-check`` job does).
Each check has a case that must flag and a case that must not, so a check that silently stops
firing fails here.
"""

from __future__ import annotations

import argparse
import datetime as dt
import sys
import tempfile
import unittest
import urllib.error
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import tracker_drift as td  # noqa: E402

NOW = dt.datetime(2026, 11, 28, 12, 0, tzinfo=dt.timezone.utc)


def iso(hours_ago: float) -> str:
    return (NOW - dt.timedelta(hours=hours_ago)).strftime("%Y-%m-%dT%H:%M:%SZ")


TRACKER = """# Tracker

## Priority

## In flight

None.

## Open rows

| order | row | status | owner | next step |
| ---: | --- | --- | --- | --- |
| 1 | X6 survival | merged #10; open: bootstrap on `claude/x6-runs` @ aaaaaaa1; draft cleverly-tmle #12; results in plans #5 (open) | t | register |
| 2 | P1 compositions | code on `claude/p1-pr4b` (bbbbbbb2) | t | run |

## Study queue

| # | row / study | branch @ commit | command | budget | reading | status |
| ---: | --- | --- | --- | --- | --- | --- |
| 1 | X6 boot | `claude/x6-runs` @ aaaaaaa1 | c | b | r | running since 2026-11-20 (checked 2026-11-27) |
| 2 | X6 other | b | c | b | r | not started, checked 2026-11-20 |
| 3 | P1 hte3 | b | c | b | r | not started |

## IDs

Next free: **X9**.

## Log

- 2026-11-27: something.
"""


class FakeGitHub:
    """Answers the calls tracker_drift makes, from in-memory tables."""

    def __init__(self, repo, branches, dates, ahead, open_prs=(), closed_prs=(), prs=None,
                 activity=(), unrelated=(), issues=()):
        self.repo = repo
        self.token = None
        self._next = None
        self.branches = branches  # name -> sha
        self.dates = dates  # sha -> iso
        self.ahead_set = set(ahead)  # names ahead of main
        self.open_prs = list(open_prs)
        self.closed_prs = list(closed_prs)
        self.prs = prs or {}  # number -> {"state", "merged_at"}
        self.posts: list[tuple[str, str, dict | None]] = []
        self.activity = list(activity)  # (branch, iso)
        self.unrelated = set(unrelated)  # names with no common history with main
        self.issues = list(issues)

    def call(self, method, path, body=None):
        self._next = None
        if method != "GET":
            self.posts.append((method, path, body))
            return {"number": 99}
        path = path.replace(f"https://api.github.com/repos/{self.repo}", "")
        if path == "":
            return {"default_branch": "main"}
        if path.startswith("/pulls?state=closed"):
            return self.closed_prs
        if path.startswith("/activity"):
            return [{"ref": f"refs/heads/{n}", "timestamp": t} for n, t in self.activity]
        if path.startswith("/commits/"):
            return {"commit": {"committer": {"date": self.dates[path.split("/")[2]]}}}
        if path.startswith("/compare/"):
            sha = path.split("...")[1].split("?")[0]
            name = next(n for n, s in self.branches.items() if s == sha)
            if name in self.unrelated:
                raise urllib.error.HTTPError(path, 404, "No common ancestor", {}, None)
            return {"status": "ahead" if name in self.ahead_set else "behind"}
        if path.startswith("/pulls/"):
            number = int(path.split("/")[2])
            if number not in self.prs:
                raise urllib.error.HTTPError(path, 404, "nf", {}, None)
            return self.prs[number]
        raise AssertionError(path)

    def pages(self, path):
        if path.startswith("/pulls?state=open"):
            return self.open_prs
        if path.startswith("/branches"):
            return [{"name": n, "commit": {"sha": s}} for n, s in self.branches.items()]
        if path.startswith("/issues"):
            return self.issues
        raise AssertionError(path)



def pr(number, ref, sha="f" * 40, title="t", body="", merged=None, created=48.0):
    return {"number": number, "title": title, "body": body, "merged_at": merged,
            "created_at": iso(created), "head": {"ref": ref, "sha": sha,
                                                 "repo": {"full_name": "esbraun/x"}}}


class DriftTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        (self.root / "TRACKER.md").write_text(TRACKER, encoding="utf-8")
        (self.root / "rows" / "X6").mkdir(parents=True)
        (self.root / "rows" / "X6" / "progress.md").write_text(
            "Merged #11. Shards on `claude/x6-shard-1`.", encoding="utf-8")
        (self.root / "tools").mkdir()
        (self.root / "archive").mkdir()
        (self.root / "archive" / "INDEX.md").write_text(
            "| date | id | title | PRs | commit |\n| --- | --- | --- | --- | --- |\n"
            "| 2026-11-15 | X70 | Hazard targeting | #638 | ec9823b |\n", encoding="utf-8")

    def tearDown(self):
        self.tmp.cleanup()

    def fakes(self):
        plans = FakeGitHub(
            td.PLANS,
            branches={"main": "m" * 40, "claude/thread-a": "a" * 40, "claude/thread-b": "b" * 40,
                      "claude/thread-new": "c" * 40, "claude/thread-pr": "d" * 40,
                      "claude/thread-merged": "e" * 40, "claude/thread-repushed": "9" * 40,
                      "claude/thread-orphan": "8" * 40, "claude/thread-closed": "7" * 40},
            dates={"a" * 40: iso(30), "b" * 40: iso(30), "c" * 40: iso(1), "d" * 40: iso(30),
                   "e" * 40: iso(30), "m" * 40: iso(1), "9" * 40: iso(24 * 40), "8" * 40: iso(30),
                   "7" * 40: iso(30)},
            ahead=["claude/thread-a", "claude/thread-new", "claude/thread-pr", "claude/thread-repushed",
                   "claude/thread-closed"],
            unrelated=["claude/thread-orphan"],
            activity=[("claude/thread-repushed", iso(20)), ("claude/thread-new", iso(1))],
            closed_prs=[pr(6, "claude/thread-closed", sha="7" * 40)],
            open_prs=[pr(7, "claude/thread-pr")],
            prs={5: {"state": "closed", "merged_at": iso(3)}},
        )
        for p in plans.open_prs:
            p["head"]["repo"]["full_name"] = td.PLANS
        tmle = FakeGitHub(
            td.TMLE,
            branches={"main": "0" * 40, "claude/x6-runs": "aaaaaaa9" + "0" * 32,
                      "claude/x6-shard-1": "1" * 40, "claude/loose": "2" * 40,
                      "claude/old": "3" * 40, "x70/closed-row-run": "4" * 40},
            dates={"aaaaaaa9" + "0" * 32: iso(30), "1" * 40: iso(30), "2" * 40: iso(30),
                   "3" * 40: iso(24 * 30), "0" * 40: iso(1), "4" * 40: iso(30)},
            ahead=["claude/x6-shard-1", "claude/loose", "claude/old", "claude/x6-runs", "x70/closed-row-run"],
            open_prs=[pr(12, "claude/x6-d"), pr(13, "claude/untracked"), pr(14, "claude/fresh", created=1)],
            closed_prs=[pr(10, "claude/x6-a", merged=iso(40), title="X6 part A"),
                        pr(11, "claude/x6-b", merged=iso(40)),
                        pr(15, "claude/x6-part-c", merged=iso(40), title="Add part C"),
                        pr(16, "claude/docs", merged=iso(40), title="Unrelated docs"),
                        pr(17, "claude/x6-e", merged=iso(2), title="X6 just now"),
                        pr(18, "claude/docs-2", merged=iso(40), title="Docs", body="See X6 for context."),
                        pr(19, "claude/thread-q", merged=iso(40), title="Stage 2", body="Part of row P1.")],
            prs={12: {"state": "closed", "merged_at": iso(3)}},
        )
        for p in tmle.open_prs + tmle.closed_prs:
            p["head"]["repo"]["full_name"] = td.TMLE
        return plans, tmle

    def findings(self, tracker=TRACKER):
        (self.root / "TRACKER.md").write_text(tracker, encoding="utf-8")
        plans, tmle = self.fakes()
        import branches

        branches.KEEP_FILE = self.root / "tools" / "branch-keep.txt"
        args = argparse.Namespace(root=self.root, grace_hours=6.0, window_days=14, queue_days=4,
                                  local_git=False)
        found, _ = td.run(args, NOW, repos={"plans": td.Repo(plans), "tmle": td.Repo(tmle)})
        return {(f.check, f.subject) for f in found}

    def test_each_check(self):
        got = self.findings()
        expected = {
            ("unlanded-plans-work", "`claude/thread-a`"),
            ("unrecorded-branch", "`claude/loose`"),
            ("unlanded-plans-work", "`claude/thread-repushed`"),
            ("unlanded-plans-work", "`claude/thread-orphan`"),
            ("unrecorded-merge", "cleverly-tmle #15"),
            ("unrecorded-merge", "cleverly-tmle #19"),
            ("untracked-pr", "cleverly-tmle #13"),
            ("closed-pr-listed-open", "cleverly-tmle #12"),
            ("closed-pr-listed-open", "plans #5"),
            ("moved-pin", "`claude/x6-runs` @ aaaaaaa1"),
            ("moved-pin", "`claude/p1-pr4b` @ bbbbbbb2"),
            ("stale-queue-status", "queue item 2"),
            ("stale-queue-status", "queue item 3"),
        }
        self.assertEqual(got, expected)

    def test_row_filter_and_keep_list(self):
        (self.root / "tools" / "branch-keep.txt").write_text("cleverly-tmle claude/loose kept\n",
                                                            encoding="utf-8")
        extra = TRACKER.replace("| 2 | P1 compositions", "| 3 | band-finite-sample wave | x | t | y |\n| 2 | P1 compositions")
        got = self.findings(extra)
        self.assertNotIn(("unrecorded-branch", "`claude/loose`"), got)
        self.assertIn(("unrecorded-merge", "cleverly-tmle #15"), got)

    def test_queue_running_limit_is_half(self):
        later = (NOW + dt.timedelta(days=2)).date()  # item 1 last checked 2026-11-27: 3 days
        subjects = {f.subject for f in td.queue_findings(TRACKER, later, 4)}
        self.assertIn("queue item 1", subjects)
        self.assertNotIn("queue item 1", {f.subject for f in td.queue_findings(TRACKER, NOW.date(), 4)})

    def test_parsers(self):
        self.assertEqual(td.tmle_pr_numbers("plans #870, cleverly-tmle #875, (#12), plans PR #3"), {875, 12})
        self.assertTrue(td.id_pattern("X6").search("claude/x6-part-f"))
        self.assertFalse(td.id_pattern("X6").search("X61 and X106"))
        self.assertFalse(td.id_pattern("P1").search("P1x"))
        self.assertEqual(td.newest_date("checked 2026-11-20; `progress.md` 11-21", NOW.date()),
                         dt.date(2026, 11, 20))
        self.assertEqual(td.newest_date("since 2026-11-20, done about 2026-11-30", NOW.date()),
                         dt.date(2026, 11, 20))
        self.assertEqual(td.newest_date("running since 2026-11-24 (check 2026-11-26)", NOW.date()),
                         dt.date(2026, 11, 26))
        row73 = "every part done (plans #645, review procedure #646); merge #870 with the reading"
        self.assertEqual(td.tmle_pr_numbers(row73), {870})

    def test_issue_sync(self):
        plans, _ = self.fakes()
        self.assertEqual(td.sync_issue(plans, "x", clean=True), "no issue open")
        self.assertEqual(td.sync_issue(plans, "## head\nbody", clean=False), "opened #99")
        self.assertEqual([m for m, p, _ in plans.posts], ["POST", "POST"])  # label, then issue
        plans.issues = [{"number": 4, "title": td.ISSUE_TITLE, "body": "## old head\nbody", "labels": []}]
        self.assertEqual(td.sync_issue(plans, "## new head\nbody", clean=False), "#4 unchanged")
        self.assertEqual(td.sync_issue(plans, "## new head\nother", clean=False), "updated #4")
        self.assertEqual(td.sync_issue(plans, "clean", clean=True), "closed 1 issue(s)")
        self.assertEqual(plans.posts[-1], ("PATCH", "/issues/4", {"state": "closed", "state_reason": "completed"}))

    def test_rate_limit_is_not_no_drift(self):
        plans, _ = self.fakes()
        repo = td.Repo(plans)

        def limited(method, path, body=None):
            raise urllib.error.HTTPError(path, 403, "rate limit", {}, None)

        plans.call = limited
        with self.assertRaises(urllib.error.HTTPError):
            repo.state(5)


class PlansGitTests(unittest.TestCase):
    """PlansGit on a real throwaway repo: each way a branch can hold nothing new, and one that does."""

    def git(self, *args):
        import subprocess

        subprocess.run(["git", "-C", str(self.root), *args], check=True, capture_output=True,
                       env={"GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t", "GIT_COMMITTER_NAME": "t",
                            "GIT_COMMITTER_EMAIL": "t@t", "PATH": __import__("os").environ["PATH"],
                            "HOME": str(self.root)})

    def write(self, path, text):
        p = self.root / path
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.git("init", "-q", "-b", "main")
        self.write("TRACKER.md", "t")
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "root")
        self.git("checkout", "-q", "-b", "feat")
        self.write("rows/X6/progress.md", "new work")       # unlanded: main never had it
        self.write("rows/X70/old.md", "closed row")          # closed row: ignored
        self.write("rows/X6/copied.md", "copied")            # landed at another path
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "work")
        self.git("checkout", "-q", "main")
        self.write("rows/X6/elsewhere.md", "copied")
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "copy")
        self.git("update-ref", "refs/remotes/origin/main", "main")
        self.git("update-ref", "refs/remotes/origin/feat", "feat")

    def tearDown(self):
        self.tmp.cleanup()

    def test_only_new_content_counts(self):
        g = td.PlansGit(self.root, {"X6"})
        since = dt.datetime(2000, 1, 1, tzinfo=dt.timezone.utc)
        self.assertEqual(g.unlanded("feat", since), ["rows/X6/progress.md"])
        self.assertIsNone(g.unlanded("missing", since))

    def test_closed_row_branch_names(self):
        self.assertEqual(td.branch_row_ids("fix9/declared-p1"), {"fix9"})
        self.assertEqual(td.branch_row_ids("claude/p1-pr4b"), {"p1"})
        self.assertEqual(td.branch_row_ids("claude/x6-e2-shard-1"), {"x6"})
        self.assertEqual(td.branch_row_ids("claude/pgf-rule-rerun-hold"), set())


if __name__ == "__main__":
    unittest.main()
