"""Offline test that closing a row in a lean checkout also deletes the files it leaves out.

Run with ``python -m unittest discover -s tools -p "test_*.py"`` (the ``plans-check`` job does).
"""

from __future__ import annotations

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
        for name in ("rows/X1/plan.md", "rows/X1/run.jsonl.gz", "rows/X2/run.jsonl.gz"):
            path = self.root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text("x", encoding="utf-8")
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
        self.assertEqual(self.git("ls-files").split(), ["rows/X2/run.jsonl.gz"])


if __name__ == "__main__":
    unittest.main()
