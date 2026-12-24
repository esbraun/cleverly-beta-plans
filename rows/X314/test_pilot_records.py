"""Offline checks only. Run python -B test_pilot_records.py with Bash on PATH."""

import shutil
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

import pilot_records as ops


def synthetic_cell(cell, phase, draws):
    def rate(n, total):
        return dict(count=n, denominator=total, fraction=n / total if total else None,
                    ci=[0, 1] if total else None)

    def group(n, main=False):
        scale = dict(truth=0, resolved=False)
        if n:
            scale.update(bias=0, se_quantiles=[1] * 5)
            if not main:
                scale.update(width_mean=1, width_quantiles=[1] * 3)
        if n > 1:
            boot = dict(attempted=10000, valid=9999)
            if phase == "pilot":
                boot.update(valid=10000, **{k: dict(ci=[0, 1], tau=1) for k in ("mean", "median", "rms")})
            scale.update(sd=1, standardized_bias=0, bias_ci=[0, 1], mean=1, median=1, rms=1,
                         bootstrap=boot, resolved="mean" in boot)
        result = dict(share=rate(n, draws), original=scale, inference=scale)
        if not main:
            result["coverage"] = rate(n, n)
        return result

    report = dict(phase=phase, setting=cell, n=8000, bootstrap_seed=7, draws=draws,
                  bypasses=min(20, draws), converged=rate(draws, draws), warned=rate(0, draws),
                  warnings={}, exits={"done": draws}, numerical_failures=0, fallbacks=0,
                  crossings=0, rounds_quantiles=[1] * 4)
    if cell == "DA":
        report["rmse_quantiles"] = dict(g=[1]*3, q0=[1]*3, q1=[1]*3)
    for target in ("EY1", "ATE"):
        groups = {"all": group(draws)}
        for rule in ("old", "calibrated", "floors", "final"):
            groups[rule + "_sparse"] = group(0)
            groups[rule + "_unlabelled"] = group(draws)
        arm = {k: [1] * 3 for k in "m raw calibrated coefficient t_calibrated t_coefficient".split()}
        report[target] = obj = dict(groups=groups, incremental=rate(0, draws), superseded=rate(0, draws),
                                    support={"ok": draws}, status={"ok": draws}, leverage_quantiles=[1]*3,
                                    arm_quantiles={k: arm for k in ("1" if target == "EY1" else "01")})
        if cell == "Dnegative":
            obj["negative"] = group(draws)
        if cell == "W":
            obj["main_only"] = group(draws, main=True)
        if cell in ("S", "SW", "S4000", "S16000"):
            obj.update(unlabelled_below_3000=True, median_below_band=False)
    return report


def synthetic_power(reports):
    cells = {}

    def add(name, **legs):
        cells[name] = dict(pass_lower=1, legs=legs)

    success = dict(r=4400, p=1, required=4390, miss=0)
    ratio = dict(r=4400, ratio=1, pilot_ratio=1, tau=1, pilot_tau=1, miss=0)
    bias = dict(r=3200, bias=0, sd_factor=1, miss=0)
    coverage = dict(p=1, miss=0, worst_n=4400, first_n=4400, last_n=4400, low=4100, high=4300)
    add("L/ATE", bias=bias)
    for target in ("EY1", "ATE"):
        add("Dnegative/" + target, coverage=dict(r=1200, p=0.8, maximum=1000, miss=0),
            mean=ratio, median=ratio)
        add("Dprimary/" + target, coverage=success, mean=ratio, bias=bias)
        add("S/" + target, detection=success, incremental=success)
        add("SW/" + target, detection=success)
        for law in ("D", "W"):
            prefix = law + "/" + target + "/"
            add(prefix + "yield", **{"yield": success})
            for group in ("all", "final_unlabelled"):
                add(prefix + group, coverage=coverage, mean=ratio, median=ratio)
    projection = dict(main_r=4400, cells=cells, calibration_lower=1, joint_lower=1,
                      below_90=[], meets_target=True)
    return dict(at_target=projection, plugin=projection, first_400_step=None, conditioning="test",
                dependence="test", bootstrap_order=50, search_ceiling=20000, reviewed_shortfalls=[],
                extend_or_diagnose=[], convergence={k: v["converged"] for k, v in reports.items()})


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
        cell = synthetic_cell("A", "smoke", 20)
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

    def test_nested_summaries(self):
        cells = "Dprimary Dnegative S4000 S S16000 SW D W DA L".split()
        ref, files = {}, {}
        for phase, draws in (("smoke", 2), ("pilot", 400)):
            manifest = dict(cells=cells, draws_per_cell=draws, bootstrap=dict.fromkeys(cells, 7))
            records = {f"{cell}-{i:05d}.json": dict(draw=i) for cell in cells for i in range(draws)}
            ref[phase] = dict(records=records, manifest=manifest)
            files[phase + "/manifest.json"] = ops.encode(manifest)
            run = ops.digest(ops.encode(manifest))
            hashes = {}
            for name, row in records.items():
                hashes[name] = ops.digest(ops.encode(row))
                files[phase + "/" + name] = ops.encode(dict(run=run, row=row, sha256=hashes[name]))
            summaries = {cell: synthetic_cell(cell, phase, draws) for cell in cells}
            result = dict(run=run, draws_sha256=ops.digest(ops.encode(hashes)), summaries=summaries)
            if phase == "pilot":
                result["power"] = synthetic_power(summaries)
            files[phase + "/summary.json"] = ops.encode(result)
        ops.verify(files, ref, "pilot", True)
        power = result["power"]
        for step in range(800, 20_001, 400):
            ops.power_fields(power | {"first_400_step": step}, summaries)
        for bad_step in (power["at_target"], 400, 801, 20_400, 4400.0, True):
            with self.assertRaisesRegex(ValueError, "invalid first_400_step"):
                ops.power_fields(power | {"first_400_step": bad_step}, summaries)
        power["first_400_step"] = 4400
        files["pilot/summary.json"] = ops.encode(result)
        ops.verify(files, ref, "pilot", True)
        for path in (
            "summaries D EY1",
            "summaries S ATE groups old_sparse",
            "summaries Dnegative EY1 negative",
            "summaries W ATE main_only inference se_quantiles",
            "summaries DA rmse_quantiles q1",
            "summaries S16000 ATE median_below_band",
            "summaries SW EY1 groups all inference bootstrap median tau",
            "power plugin",
            "power at_target cells L/ATE",
            "power at_target cells D/EY1/all legs coverage high",
            "power plugin cells Dnegative/ATE legs coverage maximum",
        ):
            with self.subTest(path=path), self.assertRaises(ValueError):
                bad = ops.decode(files["pilot/summary.json"])
                obj = bad
                *parents, key = path.split()
                for name in parents:
                    obj = obj[name]
                if key == "EY1":
                    obj[key] = {}
                else:
                    del obj[key]
                ops.verify(files | {"pilot/summary.json": ops.encode(bad)}, ref, "pilot", True)

    def test_extension(self):
        ref, files = {}, {}
        for phase, draws in (("smoke", 2), ("pilot", 6400)):
            boot = dict.fromkeys(("D", "W", "pool_D", "pool_W"), 7)
            manifest = dict(cells=["D", "W"], draws_per_cell=draws, bootstrap=boot)
            records = {f"{cell}-{i:05d}.json": dict(draw=i) for cell in "DW" for i in range(draws)}
            ref[phase] = dict(records=records, manifest=manifest)
            files[phase + "/manifest.json"] = ops.encode(manifest)
            run = ops.digest(ops.encode(manifest))
            hashes = {}
            for name, row in records.items():
                hashes[name] = ops.digest(ops.encode(row))
                files[phase + "/" + name] = ops.encode(dict(run=run, row=row, sha256=hashes[name]))
            result = dict(run=run, draws_sha256=ops.digest(ops.encode(hashes)))
            if phase == "smoke":
                result["summaries"] = {k: synthetic_cell(k, "ext_smoke", 2) for k in "DW"}
                files["smoke/summary.json"] = ops.encode(result)
                ops.verify(files, ref, "smoke", True, extension=True)
        ops.verify(files, ref, "pilot", False, extension=True)
        with self.assertRaises(ValueError):
            ops.verify(files, ref, "pilot", False)
        cells = "Dprimary Dnegative S4000 S S16000 SW D W DA L".split()
        original = {k: synthetic_cell(k, "pilot", 400) for k in cells}
        fresh = {k: synthetic_cell(k, "extension", 6400) for k in "DW"}
        pooled = {k: synthetic_cell(k, "pooled", 6800) | {"bypasses": 40} for k in "DW"}
        ref["pilot"]["original_sha256"] = ops.digest(ops.encode(original))
        result.update(original=original, fresh=fresh, pooled=pooled, power=synthetic_power(original | fresh))
        reading = dict(value=1, ci=[0, 1], direction=0, excludes_reference=False)
        leg = dict(original=reading, fresh=reading, same_direction=False,
                   fresh_exclusion_in_original_direction=False)
        result["diagnostics"] = {
            f"{cell}/{target}/{group}": dict(
                flags=[], eligible=6400, plugin_lower=1,
                descriptive_checks={"yield": True, "all_calibration": False, "unlabelled_calibration": True},
                legs=dict.fromkeys(("mean", "median", "rms", "coverage"), leg))
            for cell in "DW" for target in ("EY1", "ATE") for group in ("all", "final_unlabelled")}
        result["exit_strata"] = {}
        for block in ("original", "fresh", "pooled"):
            by_cell = result["exit_strata"][block] = {}
            for cell, report in result[block].items():
                scores = dict(mean=[0]*5, reduction=[0]*5)
                if cell not in ("W", "SW"):
                    scores["mechanism"] = [0]*5
                item = dict(draws=report["draws"], exit_reason="done", converged=True,
                            share=report["converged"], warned=report["warned"], warnings={},
                            crossings=0, fallbacks=0, scores=scores, rounds_quantiles=[1]*5)
                for target in ("EY1", "ATE"):
                    item[target] = dict(coverage=report[target]["groups"]["all"]["coverage"],
                                        bias=0, sd=1, error_quantiles=[0]*5, se_quantiles=[1]*5,
                                        width_quantiles=[1]*5, score_over_se_quantiles=scores)
                by_cell[cell] = [item]
        files["pilot/summary.json"] = ops.encode(result)
        ops.verify(files, ref, "pilot", True, extension=True)
        for path in ("fresh D ATE", "original L", "pooled W EY1 main_only", "power plugin",
                     "diagnostics W/ATE/all", "exit_strata original W",
                     "diagnostics D/EY1/all descriptive_checks yield"):
            with self.subTest(path=path), self.assertRaises(ValueError):
                bad = ops.decode(files["pilot/summary.json"])
                obj = bad
                *parents, key = path.split()
                for name in parents:
                    obj = obj[name]
                del obj[key]
                ops.extension_fields(bad, ref["pilot"])
        bad = ops.decode(files["pilot/summary.json"])
        bad["diagnostics"]["W/ATE/all"]["descriptive_checks"]["all_calibration"] = 0
        with self.assertRaisesRegex(ValueError, "non-boolean descriptive check"):
            ops.extension_fields(bad, ref["pilot"])
        item["converged"] = False
        with self.assertRaisesRegex(ValueError, "inconsistent exit strata"):
            ops.extension_fields(result, ref["pilot"])

    def test_receipt(self):
        script = Path(__file__).with_name("pilot.sh").read_text()
        # Replace every external service and interpreter before invoking Bash.
        script = script.replace("gcloud storage cp", "fake_upload").replace("curl -fsS", "echo").replace("hostname -s", "echo vm")
        script = script.replace("flock -n", "true").replace("git ", "fake_git ")
        script = script.replace(".venv/bin/python", "fake_python")
        script = script.replace("timeout -k 10s 600s bash", "bash")
        (self.root / "stub.sh").write_bytes((r"""
HOME=$PWD
export X314_PROC=${@: -2:1} X314_SAVE=${@: -1} X314_OPT=$1
fake_git() { if [[ $1 == rev-parse ]]; then echo pinned; fi; }
fake_python() {
    if [[ $2 != pack ]]; then return "$X314_PROC"; fi
    if [[ $X314_OPT == --extension && ${@: -1} != --extension ]]; then return 2; fi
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
        for process, backup, code, options in [(10, "failed", 12, []), (11, "failed", 11, []),
                                               (10, "ok", 10, []), (10, "ok", 10, ["--extension"])]:
            result = subprocess.run([shutil.which("bash"), "stub.sh", *options, "check", "smoke", str(process), backup], cwd=self.root,

                                    text=True, capture_output=True)
            self.assertEqual(result.returncode, code, result.stderr + (base / "smoke.log.ckpt.log").read_text())
            self.assertNotIn("stale", result.stdout)
            self.assertIn("backup=" + backup, result.stdout)
            self.assertIn("stopped" if process == 11 else "finished", result.stdout)


if __name__ == "__main__":
    unittest.main()
