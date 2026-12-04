"""Offline tests of tools/scratch.py's keep and delete rules, and close-row's Scratch: lines.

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

sys.path.insert(0, str(Path(__file__).resolve().parent))

import plans  # noqa: E402
import scratch as sc  # noqa: E402

OPEN = {"X54", "Fix-18", "X131"}
CLOSED = {"X41", "X39", "R1"}
NOW = time.time()


class ScratchRules(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def make(self, name: str, age_days: float = 0.0, marker: str | None = None) -> Path:
        path = self.root / name
        (path / "ckpt").mkdir(parents=True)
        f = path / "ckpt" / "a.pkl.gz"
        f.write_bytes(b"x")
        if marker is not None:
            (path / sc.MARKER).write_text(marker, encoding="utf-8")
        stamp = NOW - age_days * 86400
        for p in [f, *path.rglob("*"), path]:
            os.utime(p, (stamp, stamp))
        return path

    def judge(self, path: Path, delete_idle: bool = False) -> sc.Entry:
        return sc.judge(path, OPEN, CLOSED, idle_days=14, delete_idle=delete_idle,
                        keep=set(), now=NOW)

    def test_row_ids(self) -> None:
        self.assertEqual(sc.row_of("x41"), "X41")
        self.assertEqual(sc.row_of("X54-l-shard3"), "X54")
        self.assertEqual(sc.row_of("fix-18_out"), "Fix-18")
        self.assertEqual(sc.row_of("r1"), "R1")
        self.assertIsNone(sc.row_of("notes"))
        self.assertEqual(sc.row_of("x410"), "X410")
        self.assertEqual(sc.base_id("X54(l)"), "X54")

    def test_closed_row_is_deleted_even_when_fresh(self) -> None:
        self.assertEqual(self.judge(self.make("x41")).verdict, "delete")

    def test_open_row_is_kept_even_when_idle(self) -> None:
        self.assertEqual(self.judge(self.make("x54-l", age_days=60)).verdict, "keep")

    def test_unknown_row_is_only_listed(self) -> None:
        self.assertEqual(self.judge(self.make("x999")).verdict, "list")

    def test_idle_untied_is_listed_unless_delete_idle(self) -> None:
        path = self.make("3fa9c1", age_days=20)
        self.assertEqual(self.judge(path).verdict, "list")
        self.assertEqual(self.judge(path, delete_idle=True).verdict, "delete")

    def test_recent_untied_is_kept(self) -> None:
        self.assertEqual(self.judge(self.make("3fa9c1", age_days=2), delete_idle=True).verdict, "keep")

    def test_marker_keeps_a_closed_row(self) -> None:
        e = self.judge(self.make("x41", marker="audit for Eric until 2026-12-20"))
        self.assertEqual(e.verdict, "keep")
        self.assertIn("audit for Eric", e.reason)

    def test_named_keeps(self) -> None:
        self.assertEqual(self.judge(self.make("uploads", age_days=90), delete_idle=True).verdict, "keep")

    def test_main_lists_without_apply_and_deletes_with_it(self) -> None:
        self.make("x41")
        self.make("x54")
        original = sc.row_sets
        sc.row_sets = lambda root=sc.ROOT: (OPEN, CLOSED)
        try:
            sc.main([str(self.root)])
            self.assertTrue((self.root / "x41").exists())
            sc.main([str(self.root), "--apply"])
        finally:
            sc.row_sets = original
        self.assertFalse((self.root / "x41").exists())
        self.assertTrue((self.root / "x54").exists())

    def test_row_sets_reads_the_live_tracker(self) -> None:
        open_ids, closed = sc.row_sets()
        self.assertTrue(open_ids)
        self.assertFalse(open_ids & closed)


class CloseRowScratchLines(unittest.TestCase):
    def test_finds_labelled_lines_only(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            (d / "brief.md").write_text(
                "- **Scratch:** ~/out/x1, %LOCALAPPDATA%/cleverly/runs/ab\n"
                "Scratch: /tmp/y\n"
                "scratch files go under {SCRATCH}\n", encoding="utf-8")
            self.assertEqual(plans.scratch_lines([d]),
                             ["~/out/x1, %LOCALAPPDATA%/cleverly/runs/ab", "/tmp/y"])


if __name__ == "__main__":
    unittest.main()
