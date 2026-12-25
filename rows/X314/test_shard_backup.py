"""Synthetic byte fixtures only. Run from this directory with python -B -m unittest test_shard_backup."""
import gzip
import json
import os
import pickle
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import shard_backup as b


def outcome(value, failure=None):
    return gzip.compress(pickle.dumps((value, failure), protocol=5), mtime=0)


class Backup(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name)
        self.out = self.base / "out"
        self.private = self.base / "private"
        self.public = self.base / "public"
        self.new = self.base / "new"
        paths = [f"cleverly/properties/{i:024x}.pkl.gz" for i in range(3)]
        self.ref = dict(identity=dict(slug=b.SLUG, shard="1/2", keys=3,
                                      machine={"cpu": "private-test"}), paths=paths)
        self.files = [self.out / "checkpoints" / p for p in paths]
        self.files[0].parent.mkdir(parents=True)
        self.files[0].write_bytes(outcome(b"opaque"))
        self.stamp(False)
        self.mock = patch.object(b, "reference", return_value=self.ref)
        self.mock.start()
        self.addCleanup(self.mock.stop)

    def stamp(self, final):
        if final:
            start = b.digest((self.out / "shard.json").read_bytes())
        runs = [dict(started="time", seconds=1.1)] if final else []
        record = dict(self.ref["identity"], complete=final, runs=runs, seconds=1.1 if final else 0)
        raw = json.dumps(record, indent=1, sort_keys=True) + "\n"
        (self.out / "shard.json").write_bytes(raw.encode())
        if final:
            (self.out / "run.log").write_bytes(
                f"=== {b.SLUG} shard 1/2\ncommand: private-test\nexit code: 0\n"
                f"sha256 shard.json: {start}\n\n".encode())

    def capture(self, parent="root", final=False):
        return b.capture(self.out, self.private, parent, self.ref, final)

    def verify(self, tip, parent="root"):
        return b.verify(self.public, parent, self.ref, self.private / tip, tip)

    def restore(self, tip, final=False):
        b.restore(self.new, self.private, tip, self.ref, "head", final)

    def test_incremental_and_final(self):
        b.check_paths(self.ref)
        marker = self.files[1].with_suffix("").with_suffix(".started")
        kills = marker.with_suffix(".kills")
        kills.write_bytes(b"1\n")
        marker.write_bytes(b"42\n")
        os.utime(kills, (100, 100))
        tmp = marker.with_suffix(".tmp")
        tmp.write_bytes(b"partial")
        first = self.capture()
        self.assertEqual(self.verify(first)["completed"], 1)
        self.verify(first)  # interrupted after staging
        self.restore(first)
        for f in (marker, kills, self.files[0], self.out / "shard.json"):
            self.assertEqual((self.new / f.relative_to(self.out)).read_bytes(), f.read_bytes())
        self.assertFalse((self.new / tmp.relative_to(self.out)).exists())
        self.assertFalse((self.new / "run.log").exists())
        tmp.unlink()
        marker.unlink()
        self.files[1].write_bytes(outcome(b"A" * 1200))
        self.files[2].write_bytes(outcome(b"B" * 1200))
        self.stamp(True)
        second = self.capture(first, True)
        with self.assertRaises(ValueError):
            self.verify(second)
        self.assertTrue(self.verify(second, first)["final"])
        self.assertEqual((self.public / second / "000000.bin").read_bytes(),
                         self.files[1].read_bytes() + self.files[2].read_bytes())
        for p in self.public.rglob("*"):
            if p.is_file():
                self.assertNotEqual(p.name, "private.bin")
                self.assertNotIn(b"private-test", p.read_bytes())
                self.assertEqual(p.read_bytes(), (self.private / p.relative_to(self.public)).read_bytes())
        self.new = self.base / "final"
        with self.assertRaises(ValueError):
            self.restore(second)
        self.restore(second, True)
        for f in self.out.rglob("*"):
            if f.is_file():
                self.assertEqual((self.new / f.relative_to(self.out)).read_bytes(), f.read_bytes())

    def test_incomplete_upload_corruption_and_earlier_loss(self):
        first = self.capture()
        folder = self.private / first
        for name in ("000000.bin", "receipt.json", "private.bin"):
            p = folder / name
            raw = p.read_bytes()
            p.unlink()
            with self.assertRaises(ValueError):
                self.verify(first)
            p.write_bytes(raw + b"x")
            with self.assertRaises(ValueError):
                self.verify(first)
            p.write_bytes(raw)
        extra = folder / "stray"
        extra.touch()
        with self.assertRaises(ValueError):
            self.verify(first)
        extra.unlink()
        self.verify(first)
        second = self.capture(first)
        self.verify(second, first)
        (folder / "000000.bin").write_bytes(b"wrong")
        with self.assertRaises(ValueError):
            self.restore(second)
        self.assertFalse(self.new.exists())

    def test_interrupted_kill_accounting(self):
        path = self.files[1]
        started = path.with_suffix("").with_suffix(".started")
        kills = started.with_suffix(".kills")
        for previous in (0, 1):
            for retry in (False, True):
                kills.unlink(missing_ok=True)
                if previous:
                    kills.write_bytes(b"1\n")
                    os.utime(kills, (100, 100))
                started.write_bytes(b"42\n")
                os.utime(started, (200, 200))
                original = b.version
                transitioned = False

                def transition(p):
                    nonlocal transitioned
                    observed = original(p)
                    if p == started and not transitioned:
                        kills.write_bytes(f"{previous + 1}\n".encode())
                        os.utime(kills, (300, 300))
                        started.unlink()
                        if retry:
                            started.write_bytes(b"43\n")
                            os.utime(started, (400, 400))
                        transitioned = True
                    return observed

                with patch.object(b, "version", side_effect=transition):
                    tip = self.capture()
                self.verify(tip)
                self.new = self.base / f"resume-{previous}-{retry}"
                self.restore(tip)
                saved = self.new / kills.relative_to(self.out)
                active = self.new / started.relative_to(self.out)
                self.assertEqual(saved.read_bytes(), kills.read_bytes())
                self.assertEqual(active.exists(), retry)
                # Driver adds one for interrupted work and one for this attempt.
                self.assertEqual(1 + int(saved.read_bytes()) + active.exists(),
                                 previous + 2 + retry)

    def test_transition_and_tie_fail_closed(self):
        started = self.files[1].with_suffix("").with_suffix(".started")
        kills = started.with_suffix(".kills")
        started.write_bytes(b"42\n")
        kills.write_bytes(b"1\n")
        os.utime(kills, (300, 300))
        for timestamp in (200, 300):
            os.utime(started, (timestamp, timestamp))
            with self.assertRaisesRegex(ValueError, "ambiguous"):
                self.capture()

    def test_identity_and_unsafe_paths(self):
        first = self.capture()
        self.ref["identity"]["machine"]["cpu"] = "other"
        with self.assertRaises(ValueError):
            self.capture()
        with self.assertRaises(ValueError):
            self.verify(first)
        with patch.object(b, "reference", return_value={}):
            with self.assertRaisesRegex(ValueError, "incompatible"):
                self.restore(first)
        self.ref["paths"][0] = "../outside"
        with self.assertRaises(ValueError):
            b.check_paths(self.ref)
        with self.assertRaises(ValueError):
            b.history(self.private, "../unsafe", self.ref)

    def test_immutable_keys_and_terminal_exactness(self):
        first = self.capture()
        self.files[0].write_bytes(outcome(b"changed"))
        with self.assertRaises(ValueError):
            self.capture(first)
        self.stamp(True)
        with self.assertRaises(ValueError):
            self.capture(final=True)
        for f in self.files[1:]:
            f.write_bytes(outcome(b"new"))
        for name in ("unexpected.pkl.gz", "0" * 24 + ".started", "0" * 24 + ".tmp"):
            extra = self.files[0].parent / name
            extra.write_bytes(b"1\n")
            with self.assertRaises(ValueError):
                self.capture(final=True)
            extra.unlink()
        (self.out / "run.log").unlink()
        with self.assertRaises(ValueError):
            self.capture(final=True)

    def test_corrupt_gzip_and_log_binding(self):
        self.files[0].write_bytes(self.files[0].read_bytes()[:-3])
        with self.assertRaises(EOFError):
            self.capture()
        for f in self.files:
            f.write_bytes(outcome(b"synthetic"))
        self.stamp(True)
        log = self.out / "run.log"
        log.write_bytes(log.read_bytes().replace(b"shard.json: ", b"shard.json: 0"))
        with self.assertRaisesRegex(ValueError, "wrong final log"):
            self.capture(final=True)

    def test_private_failure_withholds_entire_snapshot(self):
        first = self.capture()
        self.verify(first)
        self.files[1].write_bytes(outcome(b"OK"))
        sentinel = "private-test/account/exception"
        failure = outcome(None, dict(message=sentinel, misleading=b"N\x86\x94."))
        self.files[2].write_bytes(failure)
        with patch.object(pickle, "load", side_effect=AssertionError), \
                patch.object(pickle, "loads", side_effect=AssertionError):
            tip = self.capture(first)
            folder = self.private / tip
            self.assertIn(sentinel.encode(), gzip.decompress(failure))
            self.assertTrue((folder / "000000.bin").read_bytes().endswith(failure))
            with self.assertRaisesRegex(ValueError, "verified private-only"):
                self.verify(tip, first)
            self.assertEqual(list(self.public.iterdir()), [self.public / first])
            with self.assertRaisesRegex(ValueError, "private-only"):
                self.restore(tip)
            with self.assertRaisesRegex(ValueError, "private-only"):
                self.capture(tip)
            (folder / "000000.bin").write_bytes(b"tampered")
            with self.assertRaisesRegex(ValueError, "checksum"):
                self.verify(tip, first)

    def test_structural_screen(self):
        self.assertTrue(b.publishable(outcome([{"value": b"x" * 150000}])))
        self.assertFalse(b.publishable(gzip.compress(b"unknown")))
        self.assertFalse(b.publishable(outcome(None) + gzip.compress(b"extra")))

    def test_split_and_duplicate_refusal(self):
        for i, f in enumerate(self.files):
            f.write_bytes(outcome(bytes(range(256)) * 12 + bytes([i])))
        with patch.object(b, "LIMIT", 800):
            tip = self.capture()
            self.verify(tip)
            self.assertTrue((self.public / tip / "000001.bin").is_file())
        bad = b.decode((self.private / tip / "receipt.json").read_bytes())
        bad["parent"] = tip
        raw = b.encode(bad)
        path = self.private / b.digest(raw)
        path.mkdir()
        (path / "receipt.json").write_bytes(raw)
        with self.assertRaisesRegex(ValueError, "repeated"):
            self.restore(path.name)


if __name__ == "__main__":
    unittest.main()
