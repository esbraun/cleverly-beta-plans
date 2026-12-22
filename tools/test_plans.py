"""Offline tests that closing a row in a lean checkout also deletes the files it leaves out.

Run with ``python -m unittest discover -s tools -p "test_*.py"`` (the ``plans-check`` job does).
"""

from __future__ import annotations

import contextlib
import io
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))

import plans  # noqa: E402


class Untrack(unittest.TestCase):
    def git(self, *args: str) -> str:
        return subprocess.run(["git", "-C", str(self.root), *args], check=True,
                              capture_output=True, text=True).stdout

    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        for name in ("rows/X1/plan.md", "rows/X1/run.jsonl.gz", "rows/X2/plan.md",
                     "rows/X2/run.jsonl.gz"):
            path = self.root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text("reads rows/X1/run.jsonl.gz", encoding="utf-8")
        self.git("init", "-q")
        self.git("add", ".")
        self.git("-c", "user.name=t", "-c", "user.email=t@example.com", "commit", "-q", "-m", "a")
        self.git("sparse-checkout", "set", "--no-cone", "/*", "!*.gz")

    def test_left_out_files_go_with_the_row(self) -> None:
        folder = self.root / "rows" / "X1"
        shutil.rmtree(folder)
        # The witness: without untrack the data file stays tracked.
        self.git("add", "-A")
        self.assertIn("rows/X1/run.jsonl.gz", self.git("ls-files"))
        with mock.patch.object(plans, "ROOT", self.root):
            plans.untrack([folder])
        self.assertEqual(self.git("ls-files").split(), ["rows/X2/plan.md", "rows/X2/run.jsonl.gz"])

    def test_a_citation_of_a_left_out_file_is_still_found(self) -> None:
        with mock.patch.object(plans, "ROOT", self.root):
            files = plans.row_files("X1")
            self.assertIn(self.root / "rows/X1/run.jsonl.gz", files)
            self.assertEqual(plans.still_cited(files, ""),
                             {"rows/X1/run.jsonl.gz": ["rows/X2/plan.md"]})

    def test_more_names_than_a_windows_command_line_holds(self) -> None:
        paths = [self.root / "rows" / "X1" / f"{'n' * 100}-{i}.md" for i in range(20_000)]
        with mock.patch.object(plans, "ROOT", self.root):
            plans.untrack([*paths, self.root / "rows" / "X1"])
        self.assertNotIn("rows/X1/", self.git("ls-files"))

    def test_close_row_leaves_nothing_tracked(self) -> None:
        (self.root / "archive").mkdir()
        table = "| order | item | status | owner | next |\n| --- | --- | --- | --- | --- |\n"
        tracker = "".join(f"{heading}\n\n" + (table + "| 1 | X1 A row | done | t | none |\n\n"
                                              if heading == "## Open rows" else "")
                          for heading in plans.plans_check.TRACKER_HEADINGS)
        files = {"TRACKER": tracker, "HISTORY": f"# History\n{plans.HISTORY_TAIL}\n\n\n",
                 "INDEX": "| date | id | title | prs | commit |\n| --- | --- | --- | --- | --- |\n"}
        with contextlib.ExitStack() as stack:
            stack.enter_context(mock.patch.object(plans, "ROOT", self.root))
            stack.enter_context(contextlib.redirect_stdout(io.StringIO()))
            for name, text in files.items():
                path = self.root / "archive" / f"{name}.md"
                path.write_text(text, encoding="utf-8")
                stack.enter_context(mock.patch.object(plans, name, path))
            plans.close_row("X1", "", "2026-12-22", dry_run=False, force=True)
        self.assertNotIn("rows/X1/", self.git("ls-files"))


if __name__ == "__main__":
    unittest.main()
