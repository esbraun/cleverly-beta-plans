"""Offline tests of tools/local_sweep.py's keep and delete rules.

Run with ``python -m unittest discover -s tools -p "test_*.py"`` (the ``plans-check`` job does).
Each delete rule has a case that must delete and cases that must keep; the worktree cases build
real git repositories in a temporary folder.
"""

from __future__ import annotations

import contextlib
import io
import os
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))

import local_sweep as ls  # noqa: E402

NOW = time.time()


def age(path: Path, days: float) -> None:
    stamp = NOW - days * 86400
    for p in [path, *path.rglob("*")]:
        os.utime(p, (stamp, stamp))


class Base(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.keep = self.root / "keep.txt"
        for name, value in (("KEEP", self.keep), ("QUEUE", self.root / "queue")):
            patcher = mock.patch.object(ls, name, value)
            patcher.start()
            self.addCleanup(patcher.stop)

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def folder(self, rel: str, days: float, *, marker: bool = False, depth: int = 1) -> Path:
        path = self.root / rel
        deep = path.joinpath(*[f"d{i}" for i in range(depth)])
        deep.mkdir(parents=True)
        (deep / "a.csv").write_text("x", encoding="utf-8")
        if marker:
            (path / ls.MARKER).write_text("audit until 2027-01", encoding="utf-8")
        age(path, days)
        return path


class OutputsRoots(Base):
    def sweep(self) -> None:
        ls.sweep_roots([self.root / "out"], idle=14, apply=True, now=NOW)

    def test_idle_output_folder_is_deleted(self) -> None:
        path = self.folder("out/x151-smoke-old", 20)
        self.sweep()
        self.assertFalse(path.exists())

    def test_recent_output_folder_is_kept(self) -> None:
        path = self.folder("out/x151-smoke-new", 3)
        self.sweep()
        self.assertTrue(path.exists())

    def test_a_recent_file_deep_inside_keeps_the_folder(self) -> None:
        path = self.folder("out/live-ckpt", 40, depth=5)
        deep = path.joinpath(*[f"d{i}" for i in range(5)], "new.pkl")
        deep.write_text("y", encoding="utf-8")
        self.sweep()
        self.assertTrue(path.exists())

    def test_folder_holding_a_nested_worktree_is_kept(self) -> None:
        path = self.folder("out/batch", 40, depth=2)
        (path / "d0" / ".git").write_text("gitdir: elsewhere", encoding="utf-8")
        age(path, 40)
        self.sweep()
        self.assertTrue(path.exists())

    def test_out_folder_stays_while_its_worktree_exists(self) -> None:
        self.folder("out/x151-regen-row", 1)
        out = self.folder("out/x151-regen-row-out", 40)
        out2 = self.folder("out/x151-regen-gone-out2", 40)
        self.sweep()
        self.assertTrue(out.exists())
        self.assertFalse(out2.exists())

    def test_marker_keeps_an_idle_folder(self) -> None:
        path = self.folder("out/audit", 40, marker=True)
        self.sweep()
        self.assertTrue(path.exists())

    def test_read_only_file_is_deleted(self) -> None:
        path = self.folder("out/readonly", 40)
        f = path / "d0" / "a.csv"
        os.chmod(f, 0o444)
        self.sweep()
        self.assertFalse(path.exists())


class KeepList(Base):
    def test_bom_and_home_expansion(self) -> None:
        path = self.folder("listed", 40)
        self.keep.write_bytes(f"\ufeff{path}  # X141 resume\n".encode())
        self.assertEqual(ls.kept(path), "keep.txt: X141 resume")
        with mock.patch.dict(os.environ, {"SWEEPTEST": str(self.root)}):
            self.keep.write_text("%SWEEPTEST%/listed  # via env\n" if os.name == "nt"
                                 else "$SWEEPTEST/listed  # via env\n", encoding="utf-8")
            self.assertEqual(ls.kept(path), "keep.txt: via env")

    def test_utf16_keep_list(self) -> None:
        path = self.folder("listed16", 40)
        self.keep.write_text(f"{path}  # utf16\n", encoding="utf-16")
        self.assertEqual(ls.kept(path), "keep.txt: utf16")

    def test_other_paths_do_not_match(self) -> None:
        path = self.folder("other", 40)
        self.keep.write_text(f"{self.root / 'listed'}  # X141\n", encoding="utf-8")
        self.assertIsNone(ls.kept(path))


class RunScratch(Base):
    def sweep(self) -> None:
        ls.sweep_runs(self.root / "runs", idle=14, apply=True, now=NOW)

    def test_idle_key_goes_and_live_key_of_the_same_study_stays(self) -> None:
        old = self.folder("runs/study/aaaa", 30, depth=4)
        live = self.folder("runs/study/bbbb", 0.1, depth=4)
        self.sweep()
        self.assertFalse(old.exists())
        self.assertTrue(live.exists())

    def test_listed_key_stays(self) -> None:
        key = self.folder("runs/study/cccc", 30)
        self.keep.write_text(f"{key}  # queued resume\n", encoding="utf-8")
        self.sweep()
        self.assertTrue(key.exists())

    def test_marked_study_stays_whole(self) -> None:
        key = self.folder("runs/held/dddd", 30)
        (self.root / "runs" / "held" / ls.MARKER).write_text("X141", encoding="utf-8")
        self.sweep()
        self.assertTrue(key.exists())

    def test_empty_runs_folder_is_fine(self) -> None:
        (self.root / "runs").mkdir()
        self.sweep()


class Worktrees(Base):
    def setUp(self) -> None:
        super().setUp()
        self.remote = self.root / "remote.git"
        self.repo = self.root / "repo"
        self.sh("git", "init", "-q", "--bare", str(self.remote))
        self.sh("git", "init", "-q", "-b", "main", str(self.repo))
        self.git("config", "user.email", "t@example.com")
        self.git("config", "user.name", "t")
        (self.repo / ".gitignore").write_text(".venv/\nresults/\n", encoding="utf-8")
        (self.repo / "a.txt").write_text("a", encoding="utf-8")
        self.git("add", ".")
        self.git("commit", "-q", "-m", "a")
        self.git("remote", "add", "origin", str(self.remote))
        self.git("push", "-q", "origin", "main")
        self.git("fetch", "-q", "origin")

    def sh(self, *cmd: str) -> None:
        subprocess.run(cmd, check=True, capture_output=True)

    def git(self, *args: str) -> None:
        self.sh("git", "-C", str(self.repo), *args)

    def tree(self, name: str, *, days: float = 30, push: bool = True) -> ls.Tree:
        path = self.root / name
        self.git("worktree", "add", "-q", "--detach", str(path), "main")
        if not push:
            (path / "b.txt").write_text("b", encoding="utf-8")
            self.sh("git", "-C", str(path), "add", "b.txt")
            self.sh("git", "-C", str(path), "commit", "-q", "-m", "b")
        (path / ".venv").mkdir()
        (path / ".venv" / "python.exe").write_text("x", encoding="utf-8")
        age(path, days)
        out = subprocess.run(["git", "-C", str(self.repo), "worktree", "list", "--porcelain"],
                             capture_output=True, text=True, check=True).stdout
        return next(t for t in ls.parse_worktrees(out) if t.path.name == name)

    def verdict(self, tree: ls.Tree) -> str | None:
        return ls.worktree_verdict(self.repo, tree, main=self.repo, idle=14, now=NOW)

    def test_clean_pushed_idle_worktree_may_go(self) -> None:
        self.assertIsNone(self.verdict(self.tree("wt-clean")))

    def test_recent_worktree_stays(self) -> None:
        self.assertIn("changed", self.verdict(self.tree("wt-recent", days=1)) or "")

    def test_uncommitted_change_stays(self) -> None:
        t = self.tree("wt-dirty")
        (t.path / "a.txt").write_text("changed", encoding="utf-8")
        age(t.path, 30)
        self.assertIn("uncommitted", self.verdict(t) or "")

    def test_ignored_results_stay(self) -> None:
        t = self.tree("wt-results")
        (t.path / "results").mkdir()
        (t.path / "results" / "r.csv").write_text("r", encoding="utf-8")
        age(t.path, 30)
        self.assertIn("ignored", self.verdict(t) or "")

    def test_unpushed_head_stays(self) -> None:
        self.assertEqual(self.verdict(self.tree("wt-local", push=False)), "HEAD is on no remote branch")

    def test_failing_git_status_keeps(self) -> None:
        t = self.tree("wt-broken")
        (t.path / ".git").unlink()
        (t.path / ".git").write_text("gitdir: /nowhere", encoding="utf-8")
        age(t.path, 30)
        self.assertIn("git status failed", self.verdict(t) or "")

    def test_main_checkout_and_listed_worktree_stay(self) -> None:
        main = ls.Tree(self.repo, "", False, False)
        self.assertEqual(self.verdict(main), "main checkout")
        t = self.tree("wt-listed")
        self.keep.write_text(f"{t.path}  # queued\n", encoding="utf-8")
        self.assertEqual(self.verdict(t), "keep.txt: queued")

    def test_session_worktree_stays(self) -> None:
        t = ls.Tree(self.root / ".claude" / "worktrees" / "s1", "", False, False)
        self.assertEqual(self.verdict(t), "a session's worktree")

    def test_sweep_removes_only_through_git(self) -> None:
        clean = self.tree("wt-go")
        dirty = self.tree("wt-stay")
        (dirty.path / "a.txt").write_text("changed", encoding="utf-8")
        age(dirty.path, 30)
        with mock.patch.object(ls, "idle_days", return_value=30.0):
            ls.sweep_worktrees(self.repo, idle=14, apply=True, now=NOW)
        self.assertFalse(clean.path.exists())
        self.assertTrue(dirty.path.exists())
        self.assertTrue((self.repo / ".git").exists())

    def listed(self, big: int = 1) -> list[str]:
        out = io.StringIO()
        with mock.patch.object(ls, "BIG", big), contextlib.redirect_stdout(out):
            ls.list_checkouts([self.repo], [self.root])
        return out.getvalue().splitlines()

    def test_a_full_worktree_is_listed_and_a_lean_one_is_not(self) -> None:
        self.tree("wt-full")
        lean = self.tree("wt-lean")
        self.sh("git", "-C", str(lean.path), "sparse-checkout", "set", "--no-cone", "/*", "!*.gz")
        full = [line for line in self.listed() if line.startswith("full")]
        self.assertTrue(any("wt-full" in line for line in full))
        self.assertFalse(any("wt-lean" in line for line in full))

    def test_only_extra_clones_of_the_repos_are_listed(self) -> None:
        for rel, name in (("second", "repo"), ("work/third", "repo"), ("work/other", "unrelated")):
            self.sh("git", "clone", "-q", str(self.remote), str(self.root / rel))
            self.sh("git", "-C", str(self.root / rel), "remote", "set-url", "origin",
                    f"https://github.com/o/{name}.git")
        self.git("remote", "set-url", "origin", "https://github.com/o/repo.git")
        clones = [line.split("  ")[-2] for line in self.listed() if line.startswith("clone")]
        self.assertEqual(sorted(Path(c).name for c in clones), ["second", "third"])

    def test_large_untracked_and_ignored_entries_and_history_are_listed(self) -> None:
        for name, size in (("_cache", 5000), ("results", 5000), ("small", 10)):
            (self.repo / name).mkdir()
            (self.repo / name / "a.pkl").write_text("x" * size, encoding="utf-8")
        text = "\n".join(self.listed(big=4000))
        self.assertRegex(text, r"untracked .*_cache")
        self.assertRegex(text, r"untracked .*results")
        self.assertRegex(text, r"history .*\.git")
        self.assertNotIn("small", text)
        self.assertTrue((self.repo / "_cache" / "a.pkl").exists())

    def test_an_unreadable_repo_is_named_and_skipped(self) -> None:
        (self.repo / ".git" / "HEAD").unlink()
        self.assertIn("git cannot read", self.listed()[0])

    def test_parse_marks_main_first_and_flags(self) -> None:
        porcelain = ("worktree C:/a b/main\nHEAD 1\nbranch refs/heads/main\n\n"
                     "worktree C:/x\nHEAD 2\ndetached\nlocked reason here\n\n"
                     "worktree C:/y\nHEAD 3\nprunable gitdir file points to non-existent location\n")
        trees = ls.parse_worktrees(porcelain)
        self.assertEqual([t.path for t in trees], [Path("C:/a b/main"), Path("C:/x"), Path("C:/y")])
        self.assertEqual([(t.locked, t.prunable) for t in trees], [(False, False), (True, False), (False, True)])


class Steps(unittest.TestCase):
    def test_the_sweep_runs_the_checkouts_step(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            with (mock.patch.object(ls, "HOLD", Path(tmp) / "HOLD"),
                  mock.patch.object(ls, "step") as step):
                ls.main([])
        self.assertIn("checkouts", [call.args[0] for call in step.call_args_list])


class Hold(unittest.TestCase):
    def test_hold_file_skips_the_sweep(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            hold = Path(tmp) / "HOLD"
            hold.write_text("X138 calibration until 2026-12-15", encoding="utf-8")
            with mock.patch.object(ls, "HOLD", hold), mock.patch.object(ls, "sweep_roots") as roots:
                self.assertEqual(ls.main(["--apply"]), 0)
                roots.assert_not_called()


if __name__ == "__main__":
    unittest.main()
