"""Tests for tools/wait_run.py (run with ``python -m unittest discover -s tools -p "test_*.py"``)."""

from __future__ import annotations

import contextlib
import io
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import wait_run  # noqa: E402


def call(argv: list[str]) -> tuple[int, str]:
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        code = wait_run.main(argv)
    return code, buf.getvalue().strip()


class WaitRunTest(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp())
        self.log = self.tmp / "run.log"
        self.log.write_text("start\nstep 3/10\n")

    def spawn(self, seconds: float) -> subprocess.Popen:
        return subprocess.Popen([sys.executable, "-c", f"import time; time.sleep({seconds})"])

    def test_the_push_interval_counts_across_calls(self) -> None:
        # --checkpoint-every longer than --max-minutes once never pushed mid-run.
        marker = self.tmp / "pushed"
        proc = self.spawn(30)
        argv = ["--pid", str(proc.pid), "--log", str(self.log), "--max-minutes", "0.01",
                "--poll-seconds", "0.1", "--checkpoint-every", "0.015",
                "--checkpoint-cmd", f"touch {marker}"]
        try:
            _, first = call(argv)
            self.assertIn("ckpt=none", first)
            self.assertFalse(marker.exists())
            _, second = call(argv)
        finally:
            proc.kill()
            proc.wait()
        self.assertIn("ckpt=ok", second)
        self.assertTrue(marker.exists())

    def test_a_timed_out_command_loses_its_children(self) -> None:
        marker = self.tmp / "late"
        started = time.monotonic()
        ok, text = wait_run.run_shell(f"(sleep 3; touch {marker}) & wait", timeout=0.5)
        self.assertFalse(ok)
        self.assertEqual(text, "timeout")
        self.assertLess(time.monotonic() - started, 2.5)
        time.sleep(3.5)
        self.assertFalse(marker.exists())

    def test_running_returns_at_deadline(self) -> None:
        proc = self.spawn(30)
        try:
            code, line = call(["--pid", str(proc.pid), "--log", str(self.log),
                               "--max-minutes", "0.02", "--poll-seconds", "0.2"])
        finally:
            proc.kill()
            proc.wait()
        self.assertEqual(code, 0)
        self.assertTrue(line.startswith("running "))
        self.assertIn("last=step 3/10", line)

    def test_finished_with_done_file_and_final_checkpoint(self) -> None:
        proc = self.spawn(0.3)
        done = self.tmp / "shard.json"
        done.write_text("{}")
        marker = self.tmp / "pushed"
        code, line = call(["--pid", str(proc.pid), "--log", str(self.log), "--done-file", str(done),
                           "--checkpoint-cmd", f"touch {marker}", "--poll-seconds", "0.1",
                           "--progress-cmd", "echo 10/10"])
        proc.wait()
        self.assertEqual(code, 10)
        self.assertIn("finished", line)
        self.assertIn("progress=10/10", line)
        self.assertIn("ckpt=ok", line)
        self.assertTrue(marker.exists())

    def test_stopped_without_done_file(self) -> None:
        proc = self.spawn(0.2)
        code, line = call(["--pid", str(proc.pid), "--log", str(self.log),
                           "--done-file", str(self.tmp / "missing"), "--poll-seconds", "0.1"])
        proc.wait()
        self.assertEqual(code, 11)
        self.assertTrue(line.startswith("stopped "))

    def test_failed_checkpoint_returns_early(self) -> None:
        proc = self.spawn(30)
        try:
            code, line = call(["--pid", str(proc.pid), "--log", str(self.log), "--checkpoint-cmd", "false",
                               "--checkpoint-every", "0.001", "--max-minutes", "1", "--poll-seconds", "0.1"])
        finally:
            proc.kill()
            proc.wait()
        self.assertEqual(code, 12)
        self.assertIn("ckpt=failed", line)
        self.assertTrue((self.tmp / "run.log.ckpt.log").exists())


if __name__ == "__main__":
    unittest.main()
