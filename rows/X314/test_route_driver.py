"""Synthetic checkpoint controls. No package imports, draws or fits."""

import json
from pathlib import Path
import tempfile
import unittest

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

    def test_smoke_loss_blocks_full(self):
        smoke = panel()
        driver.check_smoke(smoke)
        target = next(iter(smoke["C"][0]["targets"].values()))
        target["ci"] = None
        with self.assertRaisesRegex(driver.Invalid, "new loss"):
            driver.check_smoke(smoke)


if __name__ == "__main__":
    unittest.main()
