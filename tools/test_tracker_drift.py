"""Offline tests of tools/tracker_drift.py against a fake GitHub.

Run with ``python -m unittest discover -s tools -p "test_*.py"`` (the ``plans-check`` job does).
Each check has a case that must flag and a case that must not, so a check that silently stops
firing fails here.
"""

from __future__ import annotations

import argparse
import datetime as dt
import subprocess
import sys
import tempfile
import unittest
import urllib.error
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import tracker as view  # noqa: E402
import tracker_drift as td  # noqa: E402

NOW = dt.datetime(2026, 11, 28, 12, 0, tzinfo=dt.timezone.utc)


def iso(hours_ago: float) -> str:
    return (NOW - dt.timedelta(hours=hours_ago)).strftime("%Y-%m-%dT%H:%M:%SZ")


ROWS = {
    "X6": {"title": "survival", "owner": "t", "next": "register",
           "status": "merged #10; open: bootstrap on `claude/x6-runs` @ aaaaaaa1; draft cleverly-tmle #12; "
                     "results in plans #5 (open)"},
    "P1": {"title": "compositions", "owner": "t", "next": "run", "status": "code on `claude/p1-pr4b` (bbbbbbb2)"},
}
QUEUE = {
    "1": ("X6 boot", "`claude/x6-runs` @ aaaaaaa1", "running since 2026-11-20 (checked 2026-11-27)"),
    "2": ("X6 other", "b", "not started, checked 2026-11-20"),
    "3": ("P1 hte3", "b", "not started"),
}


def write_state(root: Path, rows=ROWS) -> None:
    """The row and queue files the checks read."""
    for row_id, fields in rows.items():
        (root / "rows" / row_id).mkdir(parents=True, exist_ok=True)
        (root / "rows" / row_id / "row.md").write_text(
            view.dump({k: [v] for k, v in fields.items()}, "## Log\n\n- 2026-11-27: something."), encoding="utf-8")
    (root / "queue").mkdir(exist_ok=True)
    for number, (study, branch, status) in QUEUE.items():
        (root / "queue" / f"{number}.md").write_text(view.dump(
            {"study": [study], "branch": [branch], "command": ["c"], "budget": ["b"], "reading": ["r"],
             "status": [status]}), encoding="utf-8")


class FakeGitHub:
    """Answers the calls tracker_drift makes, from in-memory tables."""

    def __init__(self, repo, branches, dates, ahead, open_prs=(), closed_prs=(), prs=None,
                 activity=(), unrelated=(), issues=(), subjects=None):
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
        self.subjects = subjects or {}  # name -> subject lines of its own commits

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
            return {"status": "ahead" if name in self.ahead_set else "behind",
                    "commits": [{"commit": {"message": m + "\n\nbody X6"}}
                                for m in self.subjects.get(name, [])]}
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
        write_state(self.root)
        (self.root / "rows" / "X6" / "progress.md").write_text(
            "Merged #11. Shards on `claude/x6-shard-1`. Runners push to `claude/x6-sd-run-<k>`;\n"
            "the early shards were `claude/x6-a2-shard-1..4`. A template that names no row,\n"
            "`claude/project-thread-<id>`, protects nothing.", encoding="utf-8")
        (self.root / "tools").mkdir()
        (self.root / "archive").mkdir()
        (self.root / "archive" / "INDEX.md").write_text(
            "| date | id | title | PRs | commit |\n| --- | --- | --- | --- | --- |\n"
            "| 2026-11-15 | X70 | Hazard targeting | #638 | ec9823b |\n", encoding="utf-8")
        # A closed row's record names its run branch; the checkpoint branch goes with it.
        (self.root / "archive" / "tracker-history.md").write_text(
            "| 9 | X70 run | `claude/thread-cc` @ 1234567 | done |\n"
            "| 8 | X6 first time | `claude/x6-old` | done |\n", encoding="utf-8")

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
                      "claude/old": "3" * 40, "x70/closed-row-run": "4" * 40,
                      "claude/project-thread-aa-run-1": "5" * 40, "claude/project-thread-bb": "6" * 40,
                      "claude/x6-sd-run-3": "7" * 40, "claude/x6-a2-shard-2": "8" * 40,
                      "claude/thread-cc-ckpt": "9" * 40, "claude/x6-shard-1-ckpt": "a" * 40,
                      "claude/x6-old": "b" * 40},
            dates={"aaaaaaa9" + "0" * 32: iso(30), "1" * 40: iso(30), "2" * 40: iso(30),
                   "3" * 40: iso(24 * 30), "0" * 40: iso(1), "4" * 40: iso(30), "5" * 40: iso(30),
                   "6" * 40: iso(30), "7" * 40: iso(30), "8" * 40: iso(30), "9" * 40: iso(30),
                   "a" * 40: iso(30), "b" * 40: iso(30)},
            ahead=["claude/x6-shard-1", "claude/loose", "claude/old", "claude/x6-runs", "x70/closed-row-run",
                   "claude/project-thread-aa-run-1", "claude/project-thread-bb", "claude/x6-sd-run-3",
                   "claude/x6-a2-shard-2", "claude/thread-cc-ckpt", "claude/x6-shard-1-ckpt",
                   "claude/x6-old"],
            # A project-thread branch's row is in its commits' subjects: X70 is closed, X6 open.
            subjects={"claude/project-thread-aa-run-1": ["X70 shard 1 checkpoint", "X70 done"],
                      "claude/project-thread-bb": ["X70 probe", "X6 part D probe"]},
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

    def findings(self):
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
            ("unrecorded-branch", "`claude/project-thread-bb`"),
            # Archived for X6's first run, but X6 is open again: new work there must be named.
            ("unrecorded-branch", "`claude/x6-old`"),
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
        write_state(self.root, {"band-finite-sample": {"title": "wave", "status": "x", "owner": "t", "next": "y"}})
        got = self.findings()
        self.assertNotIn(("unrecorded-branch", "`claude/loose`"), got)
        self.assertIn(("unrecorded-merge", "cleverly-tmle #15"), got)

    def test_reopened_row_reads_its_archived_prs(self):
        index = self.root / "archive" / "INDEX.md"
        index.write_text(index.read_text(encoding="utf-8")
                         + "| 2026-11-10 | X6 | earlier parts | #15 | abc1234 |\n", encoding="utf-8")
        self.assertNotIn(("unrecorded-merge", "cleverly-tmle #15"), self.findings())
        self.assertIn(15, td.tmle_pr_numbers(td.row_text(self.root, view.render(self.root), "X6")))

    def test_queue_running_limit_is_half(self):
        later = (NOW + dt.timedelta(days=2)).date()  # item 1 last checked 2026-11-27: 3 days
        subjects = {f.subject for f in td.queue_findings(view.render(self.root), later, 4)}
        self.assertIn("queue item 1", subjects)
        self.assertNotIn("queue item 1", {f.subject for f in td.queue_findings(view.render(self.root), NOW.date(), 4)})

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
        self.assertEqual(td.sync_issue(plans, "## new head\nbody", clean=False), "updated #4")
        self.assertEqual(plans.posts[-1], ("PATCH", "/issues/4", {"body": "## new head\nbody"}))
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

    def test_commit_only_history_checks_ancestry_and_subjects_without_diffs(self):
        def sha(ref):
            return subprocess.check_output(["git", "-C", str(self.root), "rev-parse", ref], text=True).strip()

        self.git("config", "uploadpack.allowFilter", "true")
        self.git("checkout", "-q", "feat")
        self.git("commit", "--allow-empty", "-m", "X332 checkpoint", "-m", "mentions X6")
        self.git("branch", "ancestor", "main^")
        tips = {"main": sha("main"), "ancestor": sha("ancestor"), "claude/thread": sha("feat")}
        with tempfile.TemporaryDirectory() as folder:
            history = td.CommitHistory(folder, self.root.as_uri(), tips, "main")
            self.assertEqual(history.subjects(tips["main"]), [])
            self.assertEqual(history.subjects(tips["ancestor"]), [])
            self.assertEqual(history.subjects(tips["claude/thread"]), ["work", "X332 checkpoint"])
            # No dates or compare results in the API fixture. Only the subjects (not
            # the body mentioning X6) should govern the closed-row exclusion.
            repo = td.Repo(FakeGitHub(td.TMLE, branches=tips, dates={}, ahead=[]))
            now = history.tip_date(tips["claude/thread"]) + dt.timedelta(days=1)
            args = repo, "tmle", now, dt.timedelta(hours=6), dt.timedelta(days=14), set(), set()
            findings = td.branch_findings(*args, history=history)
            self.assertEqual([f.subject for f in findings], ["`claude/thread`"])
            self.assertEqual(td.branch_findings(*args, history=history, closed_ids=frozenset({"x332"}),
                                                open_norm=frozenset({"x6"})), [])
            with self.assertRaises(subprocess.CalledProcessError):
                history.subjects("0" * 40)

    def tearDown(self):
        self.tmp.cleanup()

    def test_only_new_content_counts(self):
        g = td.PlansGit(self.root, {"X6"})
        since = dt.datetime(2000, 1, 1, tzinfo=dt.timezone.utc)
        self.assertEqual(g.unlanded("feat", since), ["rows/X6/progress.md"])
        self.assertIsNone(g.unlanded("missing", since))

    def test_run_folder_at_the_top_belongs_to_its_row(self):
        self.git("checkout", "-q", "-b", "runs", "main")
        for path in ("x70-c1/s1/rows.csv", "x6-c1/s1/rows.csv", "tools/x70.py"):
            self.write(path, path)
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "runs")
        self.git("update-ref", "refs/remotes/origin/runs", "runs")
        since = dt.datetime(2000, 1, 1, tzinfo=dt.timezone.utc)
        # X70 is closed, X6 open; a shared file always counts.
        self.assertEqual(td.PlansGit(self.root, {"X6"}).unlanded("runs", since),
                         ["tools/x70.py", "x6-c1/s1/rows.csv"])

    def test_reads_only_the_branch_commits(self):
        """Merging main in adds no finding, and main's own commits are not read again."""
        self.git("checkout", "-q", "feat")
        self.git("merge", "-q", "-m", "sync", "main")
        self.git("update-ref", "refs/remotes/origin/feat", "feat")
        g = td.PlansGit(self.root, {"X6"})
        logs, real = [], g.git
        g.git = lambda *a: (logs.append(a) if a[0] == "log" else None, real(*a))[1]
        since = dt.datetime(2000, 1, 1, tzinfo=dt.timezone.utc)
        self.assertEqual(g.unlanded("feat", since), ["rows/X6/progress.md"])
        self.assertIn("^origin/main", logs[0])

    def test_a_failed_read_is_an_error(self):
        since = dt.datetime(2000, 1, 1, tzinfo=dt.timezone.utc)
        for broken in ("log", "ls-tree"):
            g = td.PlansGit(self.root, {"X6"})
            real = g.git
            g.git = lambda *a, b=broken, r=real: None if a[0] == b else r(*a)
            with self.assertRaises(RuntimeError):
                g.unlanded("feat", since)

    def test_main_deleted_or_changed_later(self):
        self.git("checkout", "-q", "feat")
        self.write("rows/X6/gone.md", "branch copy")
        self.write("rows/X6/shared.md", "branch version")
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "more", "--date=2001-01-01T00:00:00Z")
        self.git("checkout", "-q", "main")
        self.write("rows/X6/gone.md", "main copy")
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "add")
        self.git("rm", "-q", "rows/X6/gone.md")
        self.git("commit", "-q", "-m", "delete")
        self.write("rows/X6/shared.md", "main version, later")
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "change later")
        self.git("update-ref", "refs/remotes/origin/main", "main")
        self.git("update-ref", "refs/remotes/origin/feat", "feat")
        g = td.PlansGit(self.root, {"X6"})
        since = dt.datetime(2000, 1, 1, tzinfo=dt.timezone.utc)
        self.assertEqual(g.unlanded("feat", since), ["rows/X6/progress.md"])

    def test_git_calls_do_not_grow_with_files(self):
        # One git log per file made the workflow overrun its 10-minute timeout once study
        # branches carried thousands of files; the calls per branch must stay constant.
        self.git("checkout", "-q", "feat")
        for i in range(60):
            self.write(f"rows/X6/diag/cell{i}.csv", f"{i}")
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "data")
        self.git("checkout", "-q", "main")
        self.write("rows/X6/diag/cell0.csv", "main's")
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "main data")
        self.git("update-ref", "refs/remotes/origin/main", "main")
        self.git("update-ref", "refs/remotes/origin/feat", "feat")
        g = td.PlansGit(self.root, {"X6"})
        calls = []
        real = g.git

        def counted(*args):
            calls.append(args)
            return real(*args)

        g.git = counted
        since = dt.datetime(2000, 1, 1, tzinfo=dt.timezone.utc)
        paths = g.unlanded("feat", since)
        self.assertEqual(len(paths), 60)  # progress.md and 59 cells; main changed cell0 later
        self.assertLessEqual(len(calls), 6)

    def test_named_results_branch(self):
        """A plans results branch a live file names holds row data on purpose; TRACKER must merge."""
        for name, extra in (("results", None), ("results-state", "rows/X6/diag/notes.md")):
            self.git("checkout", "-q", "-b", name, "main")
            self.write("rows/X6/diag/cell.csv", name)
            if extra:
                self.write(extra, "tracker edit")
            self.git("add", "-A")
            self.git("commit", "-q", "-m", name)
            self.git("update-ref", f"refs/remotes/origin/{name}", name)
        self.git("checkout", "-q", "main")
        fake = FakeGitHub(td.PLANS, branches={"main": "m" * 40, "results": "r" * 40,
                                              "results-state": "s" * 40, "feat": "f" * 40},
                          dates={}, ahead=[])
        g = td.PlansGit(self.root, {"X6"})
        now = dt.datetime.now(dt.timezone.utc) + dt.timedelta(days=1)
        args = (td.Repo(fake), "plans", now, dt.timedelta(hours=6), dt.timedelta(days=14))
        named = td.branch_findings(*args, {"results", "results-state"}, set(), plans_git=g)
        self.assertEqual({f.subject for f in named}, {"`results-state`", "`feat`"})
        self.assertIn("rows/X6/diag/notes.md", next(f.message for f in named if f.subject == "`results-state`"))
        for path in ("rows/X6/run.sh", "rows/X6/decl.toml", "TRACKER.md"):
            self.assertIsNone(td.DATA_PATH.match(path))
        self.assertTrue(td.DATA_PATH.match("rows/X6/diag/cells.parquet"))
        unnamed = td.branch_findings(*args, set(), set(), plans_git=g)
        self.assertEqual({f.subject for f in unnamed}, {"`results`", "`results-state`", "`feat`"})

    def test_history_keeps_the_newest_change(self):
        raw = ("\x00200\n\n:100644 100644 a b M\tp\n:100644 000000 c 0 D\tq\n"
               "\x00100\n\n:100644 100644 d e M\tp\n:000000 100644 0 c A\tq\n")
        h = td.History.parse(raw)
        self.assertEqual(h.touched, {"p": 200, "q": 200})
        self.assertEqual(h.deleted, {"q"})
        self.assertEqual(h.blobs, {"b", "e", "c"})

    def test_merge_resolution_counts_on_main(self):
        # A merge that resolves a conflict changes main without any one parent's commit doing so.
        self.git("checkout", "-q", "-b", "side", "main")
        self.write("TRACKER.md", "side")
        self.git("commit", "-q", "-am", "side")
        self.git("checkout", "-q", "main")
        self.write("TRACKER.md", "main")
        self.git("commit", "-q", "-am", "main")
        with self.assertRaises(Exception):
            self.git("merge", "-q", "side")  # it conflicts
        self.write("TRACKER.md", "resolved")
        self.git("commit", "-q", "-am", "merge")
        self.git("update-ref", "refs/remotes/origin/main", "main")
        g = td.PlansGit(self.root, {"X6"})
        # Only the merge commit ever wrote the resolved blob.
        self.assertIn(g.git("rev-parse", "main:TRACKER.md"), g.history("origin/main").blobs)

    def test_closed_row_branch_names(self):
        import branches

        self.assertEqual(branches.expand_range("claude/x6-shard-01..03"),
                         ["claude/x6-shard-01", "claude/x6-shard-02", "claude/x6-shard-03"])
        self.assertEqual(branches.expand_range("x6-shard-1..2"), [])  # not a branch: no slash
        self.assertEqual(td.branch_row_ids("fix9/declared-p1"), {"fix9"})
        self.assertEqual(td.branch_row_ids("claude/p1-pr4b"), {"p1"})
        self.assertEqual(td.branch_row_ids("claude/x6-e2-shard-1"), {"x6"})
        self.assertEqual(td.branch_row_ids("claude/pgf-rule-rerun-hold"), set())


if __name__ == "__main__":
    unittest.main()
