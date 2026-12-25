"""Synthetic checkpoint controls. No package imports, draws or fits."""

from concurrent.futures import Future
import io
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import route_driver as driver
from test_route_compare import panel, record


class TestResume(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.root = Path(scratch.name)
        self.plans = "a" * 40
        self.role = self.root / "smoke" / "D"
        self.role.mkdir(parents=True)
        self.meta = driver.manifest(self.plans, "smoke", 8, "D")
        self.row = record("mar", 0)
        name = next(k for k, v in driver.schedule("smoke").items() if v == ("mar", 0))
        self.key = self.role / name
        (self.role / "manifest.json").write_bytes(driver.encode(self.meta))
        self.key.write_bytes(driver.envelope(self.meta, self.row, "mar", 0))

    def load(self, workers=8):
        return driver.load_records(self.root, self.plans, "smoke", workers)

    def test_resume_exact(self):
        self.assertEqual(self.load(), {"D": [self.row], "R": [], "C": []})
        self.assertEqual(len(driver.schedule("smoke")), 18)
        self.assertEqual(len(driver.schedule("full")), 360)

    def test_settings(self):
        with self.assertRaises(driver.Invalid):
            self.load(4)
        with self.assertRaises(driver.Invalid):
            driver.load_records(self.root, "b" * 40, "smoke")
        self.meta["phase"] = "full"
        (self.role / "manifest.json").write_bytes(driver.encode(self.meta))
        with self.assertRaises(driver.Invalid):
            self.load()

    def test_swapped_role(self):
        wrong = driver.manifest(self.plans, "smoke", 8, "R")
        self.key.write_bytes(driver.envelope(wrong, self.row, "mar", 0))
        with self.assertRaises(driver.Invalid):
            self.load()

    def test_thread_limit(self):
        with patch.dict(os.environ, driver.THREADS, clear=True):
            driver.check_threads()
            os.environ["CLEVERLY_THREAD_LIMIT"] = "4"
            with self.assertRaises(driver.Invalid):
                driver.check_threads()
        self.assertEqual(self.meta["threads"]["CLEVERLY_THREAD_LIMIT"], "1")
        self.meta["threads"]["CLEVERLY_THREAD_LIMIT"] = "4"
        (self.role / "manifest.json").write_bytes(driver.encode(self.meta))
        with self.assertRaisesRegex(driver.Invalid, "changed manifest"):
            self.load()

    def test_corruption_and_misfiled_key(self):
        changed = json.loads(self.key.read_bytes())
        changed["record"]["input_hash"] = "f" * 64 if self.row["input_hash"] != "f" * 64 else "0" * 64
        for bad in (b"{", driver.encode(changed),
                    driver.envelope(self.meta, record("mar", 1), "mar", 1)):
            self.key.write_bytes(bad)
            with self.assertRaises(driver.Invalid):
                self.load()

    def test_missing_manifest(self):
        (self.role / "manifest.json").unlink()
        with self.assertRaises(driver.Invalid):
            self.load()

    def test_worker_failure_and_success_in_same_batch(self):
        self.check_mixed_batch(broken_streams=False)

    def test_broken_stdout_and_closed_stderr_still_drain(self):
        self.check_mixed_batch(broken_streams=True)

    def check_mixed_batch(self, broken_streams):
        tasks = {}
        for name, key in driver.schedule("smoke").items():
            if key[1] == 1 and key[0] in ("mar", "multimar", "ord_Q_only"):
                future = Future()
                if key[0] == "mar":
                    future.set_exception(RuntimeError("private details"))
                else:
                    future.set_result(record(*key))
                tasks[future] = (name, key)
        order = sorted(tasks, key=lambda f: f.exception() is None)
        log = io.StringIO()
        if broken_streams:
            # Deliver success, failure, success with both channels down.
            order[0], order[1] = order[1], order[0]
            log.close()
        with patch.object(driver, "as_completed", return_value=order), \
                patch("sys.stderr", log), patch("sys.stdout") as out, \
                self.assertRaisesRegex(driver.Invalid, "diagnosis"):
            if broken_streams:
                out.write.side_effect = BrokenPipeError()
            driver.drain(self.root, self.role, self.meta, tasks, [])
        out.write.assert_not_called()
        marker, = self.role.glob("*.failure.json")
        if not broken_streams:
            self.assertEqual(marker.read_bytes(), log.getvalue().encode())
        self.assertNotIn(b"private details", marker.read_bytes())
        failure = json.loads(marker.read_bytes())
        self.assertEqual([failure[k] for k in ("phase", "role", "sc", "i", "stage")],
                         ["smoke", "D", "mar", 1, "worker"])
        for future, (name, key) in tasks.items():
            if future.exception() is None:
                self.assertEqual((self.role / name).read_bytes(),
                                 driver.envelope(self.meta, record(*key), *key))
        with self.assertRaisesRegex(driver.Invalid, "diagnosis"):
            self.load()

    def test_publication_failure_preserves_marker_and_log(self):
        name = next(n for n, k in driver.schedule("smoke").items() if k == ("mar", 1))
        future = Future()
        future.set_result(record("mar", 1))
        with patch.object(driver, "publish", side_effect=OSError("private path")), \
                patch("sys.stderr", new_callable=io.StringIO) as log, \
                self.assertRaisesRegex(driver.Invalid, "diagnosis"):
            driver.drain(self.root, self.role, self.meta, {future: (name, ("mar", 1))}, [])
        marker, = self.role.glob("*.failure.json")
        self.assertEqual(marker.read_bytes(), log.getvalue().encode())
        self.assertEqual(json.loads(log.getvalue())["stage"], "publication")
        self.assertNotIn("private path", log.getvalue())
        with self.assertRaisesRegex(driver.Invalid, "diagnosis"):
            self.load()

    def test_storage_failure_keeps_independent_log(self):
        future = Future()
        future.set_result({})
        with patch.object(Path, "open", side_effect=OSError("private path")), \
                patch("sys.stderr", new_callable=io.StringIO) as log, \
                self.assertRaisesRegex(driver.Invalid, "marker write failed"):
            driver.drain(self.root, self.role, self.meta,
                         {future: (self.key.name, ("mar", 0))}, [])
        self.assertEqual(json.loads(log.getvalue())["stage"], "validation")
        self.assertNotIn("private path", log.getvalue())

    def test_smoke_loss_blocks_full(self):
        smoke = panel()
        driver.check_smoke(smoke)
        target = next(iter(smoke["C"][0]["targets"].values()))
        target["ci"] = None
        with self.assertRaisesRegex(driver.Invalid, "new loss"):
            driver.check_smoke(smoke)

    def test_common_missing_contrast_blocks_full(self):
        smoke = panel()
        for rows in smoke.values():
            row = next(r for r in rows if r["sc"] == "multimar" and r["i"] == 0)
            del row["targets"]["or[mid vs high]"]
        with self.assertRaisesRegex(driver.Invalid, "shape defect"):
            driver.check_smoke(smoke)


if __name__ == "__main__":
    unittest.main()
