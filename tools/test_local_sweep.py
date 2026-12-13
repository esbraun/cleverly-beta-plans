"""Offline tests of tools/local_sweep.py's keep rules for outputs roots and the keep list.

Run with ``python -m unittest discover -s tools -p "test_*.py"`` (the ``plans-check`` job does).
Each rule has a case that must delete and a case that must keep.
"""

from __future__ import annotations

import os
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))

import local_sweep as ls  # noqa: E402

NOW = time.time()


class OutputsRoots(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.keep = self.root / "keep.txt"
        patcher = mock.patch.object(ls, "KEEP", self.keep)
        patcher.start()
        self.addCleanup(patcher.stop)

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def make(self, name: str, age_days: float, *, git: bool = False, marker: bool = False) -> Path:
        path = self.root / "out" / name
        (path / "sub").mkdir(parents=True)
        (path / "sub" / "a.csv").write_text("x", encoding="utf-8")
        if git:
            (path / ".git").write_text("gitdir: elsewhere", encoding="utf-8")
        if marker:
            (path / ls.MARKER).write_text("audit until 2027-01", encoding="utf-8")
        stamp = NOW - age_days * 86400
        for p in [path, *path.rglob("*")]:
            os.utime(p, (stamp, stamp))
        return path

    def sweep(self) -> None:
        ls.sweep_roots([self.root / "out"], idle=14, apply=True, now=NOW)

    def test_idle_output_folder_is_deleted(self) -> None:
        path = self.make("x151-regen-old-out", 20)
        self.sweep()
        self.assertFalse(path.exists())

    def test_recent_output_folder_is_kept(self) -> None:
        path = self.make("x151-regen-new-out", 3)
        self.sweep()
        self.assertTrue(path.exists())

    def test_worktree_in_an_outputs_root_is_left_to_the_worktree_step(self) -> None:
        path = self.make("x151-regen-row", 40, git=True)
        self.sweep()
        self.assertTrue(path.exists())

    def test_marker_keeps_an_idle_folder(self) -> None:
        path = self.make("audit-out", 40, marker=True)
        self.sweep()
        self.assertTrue(path.exists())

    def test_keep_list_keeps_an_idle_folder(self) -> None:
        path = self.make("listed-out", 40)
        self.keep.write_text(f"# header\n{path}  # X141 resume\n", encoding="utf-8")
        self.sweep()
        self.assertTrue(path.exists())
        self.assertEqual(ls.kept(path), "X141 resume")

    def test_keep_list_does_not_match_other_paths(self) -> None:
        path = self.make("other-out", 40)
        self.keep.write_text(f"{self.root / 'listed-out'}  # X141\n", encoding="utf-8")
        self.assertIsNone(ls.kept(path))

    def test_idle_days_sees_a_recent_file_two_levels_down(self) -> None:
        path = self.make("deep-out", 40)
        (path / "sub" / "a.csv").write_text("y", encoding="utf-8")
        self.assertLess(ls.idle_days(path, time.time()), 1)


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
