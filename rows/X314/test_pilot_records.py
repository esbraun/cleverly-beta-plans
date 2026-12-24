"""Offline checks only. Run python -B test_pilot_records.py with Bash on PATH."""

import shutil
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

import pilot_records as ops


class Checks(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.folder = self.root / "smoke"
        self.folder.mkdir()

    def test_boundary(self):
        (self.folder / "manifest.json").touch()
        original = Path.iterdir

        def publish(folder):
            items = list(original(folder))
            if folder == self.folder:
                (folder / "late.json").touch()
                (folder / "summary.json").touch()
                items.append(folder / "summary.json")
            return iter(items)

        with patch.object(Path, "iterdir", publish):
            self.assertEqual(set(ops.capture(self.root, "smoke")), {"smoke/manifest.json"})
        self.assertEqual(len(ops.capture(self.root, "smoke")), 3)

    def test_records(self):
        manifest = dict(cells=["A"], draws_per_cell=20, bootstrap={"A": 7})
        records = {f"A-{i:05d}.json": {"draw": i} for i in range(20)}
        ref = {"smoke": dict(records=records, manifest=manifest)}
        files = {"smoke/manifest.json": ops.encode(manifest)}
        run = ops.digest(ops.encode(manifest))
        hashes = {}
        for name, row in records.items():
            hashes[name] = ops.digest(ops.encode(row))
            files["smoke/" + name] = ops.encode(dict(run=run, row=row, sha256=hashes[name]))
        cell = dict(phase="smoke", setting="A", bootstrap_seed=7, draws=20, EY1={}, ATE={})
        files["smoke/summary.json"] = ops.encode(dict(
            run=run, draws_sha256=ops.digest(ops.encode(hashes)), summaries={"A": cell}))
        path = self.root / "sample.tgz"
        ops.pack(files, path)
        sha = ops.digest(path.read_bytes())
        path.with_suffix(".sha256").write_bytes(f"{sha}  sample.tgz\n".encode())
        self.assertEqual(ops.unpack(path, ref, "smoke", sha), files)
        ops.verify(files, ref, "smoke", True)
        for key in files:
            copy = files.copy()
            del copy[key]
            with self.assertRaises(ValueError):
                ops.verify(copy, ref, "smoke", True)
        for key in ("smoke/failure.json", "smoke/A-00000.json"):
            with self.assertRaises(ValueError):
                ops.verify(files | {key: b"{}\r\n"}, ref, "smoke", False)
        with self.assertRaises(ValueError):
            ops.unpack(path, ref, "smoke", "0" * 64)
        for name in ("../escape", "smoke//manifest.json", "pilot/manifest.json"):
            bad = self.root / f"unsafe{len(name)}.tgz"
            ops.pack({name: b""}, bad)
            sha = ops.digest(bad.read_bytes())
            bad.with_suffix(".sha256").write_bytes(f"{sha}  {bad.name}\n".encode())
            with self.assertRaises(ValueError):
                ops.unpack(bad, ref, "smoke", sha)

    def test_receipt(self):
        script = Path(__file__).with_name("pilot.sh").read_text()
        # Replace every external service and interpreter before invoking Bash.
        script = script.replace("gcloud storage cp", "fake_upload").replace("curl -fsS", "echo").replace("hostname -s", "echo vm")
        script = script.replace("flock -n", "true").replace("git ", "fake_git ")
        script = script.replace(".venv/bin/python", "fake_python")
        script = script.replace("timeout -k 10s 600s bash", "bash")
        (self.root / "stub.sh").write_bytes((r"""
HOME=$PWD
export X314_PROC=$3 X314_SAVE=$4
fake_git() { if [[ $1 == rev-parse ]]; then echo pinned; fi; }
fake_python() {
    if [[ $2 != pack ]]; then return "$X314_PROC"; fi
    while [[ $1 != --archive ]]; do shift; done
    echo archive > "$2"
}
fake_upload() { [[ $1 == *.tgz || $X314_SAVE == ok ]]; }
export -f fake_python fake_upload
""" + script).encode())
        base = self.root / "x314"
        (base / "lib").mkdir(parents=True)
        (base / "out").mkdir()
        (base / "commit").write_text("pinned")
        (base / "smoke.pid").write_text("42")
        (base / "snapshots").write_text("stale")
        for process, backup, code in [(10, "failed", 12), (11, "failed", 11), (10, "ok", 10)]:
            result = subprocess.run([shutil.which("bash"), "stub.sh", "check", "smoke", str(process), backup], cwd=self.root,

                                    text=True, capture_output=True)
            self.assertEqual(result.returncode, code, result.stderr + (base / "smoke.log.ckpt.log").read_text())
            self.assertNotIn("stale", result.stdout)
            self.assertIn("backup=" + backup, result.stdout)
            self.assertIn("stopped" if process == 11 else "finished", result.stdout)


if __name__ == "__main__":
    unittest.main()
