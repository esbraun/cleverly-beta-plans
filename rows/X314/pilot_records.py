"""X314 only. VM creates the private reference and validates rows. Operator stages bytes."""

import argparse
import hashlib
import io
import json
import subprocess
import sys
import tarfile
from pathlib import Path

COUNTS = {"smoke": 20, "pilot": 4000}
EXTENSION_COUNTS = {"smoke": 4, "pilot": 12800}
TERMINAL = {"summary.json", "failure.json"}
DATA = "rows/X314/pilot-data/"


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def encode(obj):
    return (json.dumps(obj, sort_keys=True, allow_nan=False, separators=(",", ":")) + "\n").encode()


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def decode(raw):
    obj = json.loads(raw)
    require(isinstance(obj, dict) and raw == encode(obj), "noncanonical record")
    return obj


def reference(extension=False):
    # Only on the clean locked VM. Never call the fitting or aggregation entry points.
    sys.path.insert(0, str(Path.cwd()))
    if extension:
        from tests.studies import drtmle_sparse_support_extension as driver
    else:
        from tests.studies import drtmle_sparse_support as driver

    jobs, boot = driver.schedule()
    env = driver._environment(8)
    ref, validators = {}, {}
    for phase, count in (EXTENSION_COUNTS if extension else COUNTS).items():
        queue = jobs[phase]
        records = {job.filename: job.metadata() for job in queue}
        require(len(records) == len(queue) == count, "schedule mismatch")
        if extension:
            manifest = driver.manifest(phase, queue, boot[phase], env)
        else:
            manifest = dict(phase=phase, environment=env, seed=driver.PRIMARY.seed,
                            bootstrap=boot[phase], schedule_sha256=driver._digest(list(records.values())),
                            draws_per_cell=driver.DEVELOPMENT[phase], cells=list(driver.CELLS))
        ref[phase] = dict(manifest=manifest, records=records)
        validators.update({f"{phase}/{job.filename}": job for job in queue})
    if extension:
        prior = Path.cwd().parent / "inputs/rows/X314/pilot-data/pilot/summary.json"
        raw = prior.read_bytes()
        require(digest(raw) == ref["pilot"]["manifest"]["prior"]["summary_sha256"], "prior summary")
        ref["pilot"]["original_sha256"] = digest(encode(decode(raw)["summaries"]))
    return ref, lambda name, row: driver._validate(validators[name], row)


def capture(root, phase):
    """Freeze terminal presence first. Published records are immutable."""
    phases = {"smoke", phase}
    require(all(p.name in phases and p.is_dir() and not p.is_symlink()
                for p in root.iterdir()), "unexpected phase")
    files = {}
    for part in sorted(phases):
        folder = root / part
        if not folder.exists():
            continue
        frozen = [folder / name for name in TERMINAL if (folder / name).exists()]
        paths = [p for p in folder.iterdir() if p.name not in TERMINAL and p.suffix != ".tmp"]
        for p in paths + frozen:
            require(p.is_file() and not p.is_symlink(), "unsafe source")
            files[f"{part}/{p.name}"] = p.read_bytes()
    return files


def pack(files, path):
    with tarfile.open(path, "x:gz", format=tarfile.USTAR_FORMAT) as archive:
        for name, data in sorted(files.items()):
            member = tarfile.TarInfo(name)
            member.size = len(data)
            archive.addfile(member, io.BytesIO(data))


def unpack(path, ref, phase, expected):
    blob = path.read_bytes()
    require(digest(blob) == expected, "wrong archive digest")
    require(path.with_suffix(".sha256").read_bytes() == f"{expected}  {path.name}\n".encode(),
            "wrong receipt")
    allowed = {f"{part}/{name}" for part in {"smoke", phase}
               for name in set(ref[part]["records"]) | TERMINAL | {"manifest.json"}}
    files = {}
    with tarfile.open(fileobj=io.BytesIO(blob), mode="r:gz") as archive:
        for item in archive:
            require(item.type == tarfile.REGTYPE and item.name in allowed and item.name not in files
                    and not item.linkname and not item.pax_headers, "unsafe member")
            files[item.name] = archive.extractfile(item).read()
    return files


def fields(obj, names):
    require(isinstance(obj, dict) and set(obj) == set(names.split()), "incomplete summary fields")


def vector(values, size):
    require(isinstance(values, list) and len(values) == size, "incomplete interval or quantiles")


def rate(obj, total):
    fields(obj, "count denominator fraction ci")
    count = obj["count"]
    require(obj["denominator"] == total and 0 <= count <= total
            and obj["fraction"] == (count / total if total else None), "bad rate")
    if total:
        vector(obj["ci"], 2)
    else:
        require(obj["ci"] is None, "empty interval")
    return count


def group_fields(group, draws, *, main_only=False, full=False):
    fields(group, "share original inference" + ("" if main_only else " coverage"))
    n = rate(group["share"], draws)
    require(not full or n == draws, "incomplete all group")
    if not main_only:
        rate(group["coverage"], n)
    for scale in (group["original"], group["inference"]):
        # A constant subset lacks SD and bootstrap. A variable subset can
        # still be unresolved when some bootstrap resamples are degenerate.
        require(isinstance(scale, dict) and type(scale.get("resolved")) is bool, "bad scale")
        keys = "truth resolved"
        if n:
            keys += " bias se_quantiles"
            if not main_only:
                keys += " width_mean width_quantiles"
        if "bootstrap" in scale or scale["resolved"]:
            require(n >= 2, "undersized bootstrap")
            keys += " sd standardized_bias bias_ci mean median rms bootstrap"
        fields(scale, keys)
        if n:
            vector(scale["se_quantiles"], 5)
            if not main_only:
                vector(scale["width_quantiles"], 3)
        if "bootstrap" in scale:
            vector(scale["bias_ci"], 2)
            boot = scale["bootstrap"]
            fields(boot, "attempted valid" + (" mean median rms" if scale["resolved"] else ""))
            require(boot["attempted"] == 10000 and 0 <= boot["valid"] <= 10000, "bad bootstrap")
            if scale["resolved"]:
                require(boot["valid"] == 10000, "incomplete bootstrap")
                for leg in ("mean", "median", "rms"):
                    fields(boot[leg], "ci tau")
                    vector(boot[leg]["ci"], 2)


def cell_fields(report, cell, draws):
    keys = ("setting phase n draws bootstrap_seed bypasses converged warnings warned "
            "numerical_failures exits fallbacks crossings rounds_quantiles EY1 ATE")
    fields(report, keys + (" rmse_quantiles" if cell == "DA" else ""))
    rate(report["converged"], draws)
    rate(report["warned"], draws)
    vector(report["rounds_quantiles"], 4)
    if cell == "DA":
        fields(report["rmse_quantiles"], "g q0 q1")
        for values in report["rmse_quantiles"].values():
            vector(values, 3)
    for target in ("EY1", "ATE"):
        obj = report[target]
        extra = {"Dnegative": " negative", "W": " main_only"}.get(cell, "")
        if cell in ("S", "SW", "S4000", "S16000"):
            extra = " unlabelled_below_3000 median_below_band"
        fields(obj, "groups incremental superseded support status leverage_quantiles arm_quantiles" + extra)
        rate(obj["incremental"], draws)
        rate(obj["superseded"], draws)
        vector(obj["leverage_quantiles"], 3)
        fields(obj["arm_quantiles"], "1" if target == "EY1" else "0 1")
        for arm in obj["arm_quantiles"].values():
            fields(arm, "m raw calibrated coefficient t_calibrated t_coefficient")
            for values in arm.values():
                vector(values, 3)
        fields(obj["groups"], "all old_sparse old_unlabelled calibrated_sparse calibrated_unlabelled "
                              "floors_sparse floors_unlabelled final_sparse final_unlabelled")
        for name, group in obj["groups"].items():
            group_fields(group, draws, full=name == "all")
        if cell == "W":
            group_fields(obj["main_only"], draws, main_only=True, full=True)
        if cell == "Dnegative":
            group_fields(obj["negative"], draws, full=True)


def power_fields(power, reports):
    fields(power, "at_target first_400_step conditioning dependence bootstrap_order reviewed_shortfalls "
                  "search_ceiling plugin extend_or_diagnose convergence")
    require(power["convergence"] == {k: v["converged"] for k, v in reports.items()},
            "incomplete convergence")
    success = "r p required miss"
    ratio = "r ratio pilot_ratio tau pilot_tau miss"
    bias = "r bias sd_factor miss"
    calibration = dict(coverage="p miss worst_n first_n last_n low high", mean=ratio, median=ratio)
    expected = {"L/ATE": {"bias": bias}}
    for target in ("EY1", "ATE"):
        expected[f"S/{target}"] = dict(detection=success, incremental=success)
        expected[f"SW/{target}"] = dict(detection=success)
        expected[f"Dprimary/{target}"] = dict(coverage=success, mean=ratio, bias=bias)
        expected[f"Dnegative/{target}"] = dict(coverage="r p maximum miss", mean=ratio, median=ratio)
        for law in ("D", "W"):
            expected[f"{law}/{target}/yield"] = {"yield": success}
            for subset in ("all", "final_unlabelled"):
                expected[f"{law}/{target}/{subset}"] = calibration
    first = power["first_400_step"]
    require(first is None or (type(first) is int and first in range(800, 20_001, 400)),
            "invalid first_400_step")
    for name in ("at_target", "plugin"):
        projection = power[name]
        fields(projection, "main_r cells calibration_lower joint_lower below_90 meets_target")
        fields(projection["cells"], " ".join(expected))
        for key, legs in expected.items():
            cell = projection["cells"][key]
            fields(cell, "pass_lower legs")
            fields(cell["legs"], " ".join(legs))
            for leg, keys in legs.items():
                fields(cell["legs"][leg], keys)


def extension_fields(result, spec):
    original, fresh = result["original"], result["fresh"]
    require(digest(encode(original)) == spec["original_sha256"], "changed original evidence")
    bootstrap = spec["manifest"]["bootstrap"]
    for block, phase, draws, prefix in (("fresh", "extension", 6400, ""), ("pooled", "pooled", 6800, "pool_")):
        fields(result[block], "D W")
        for cell, report in result[block].items():
            cell_fields(report, cell, draws)
            require(report["phase"] == phase and report["setting"] == cell
                    and report["bootstrap_seed"] == bootstrap[prefix + cell]
                    and report["draws"] == draws and report["n"] == 8000
                    and report["bypasses"] == (40 if prefix else 20), "wrong extension cell")
    power_fields(result["power"], original | fresh)
    for name in ("at_target", "plugin"):
        require(result["power"][name]["main_r"] == 4400, "wrong projection")
    paths = [f"{cell}/{target}/{group}" for cell in ("D", "W") for target in ("EY1", "ATE")
             for group in ("all", "final_unlabelled")]
    diagnostics = result["diagnostics"]
    fields(diagnostics, " ".join(paths))
    for path, reading in diagnostics.items():
        fields(reading, "flags legs eligible plugin_lower descriptive_checks")
        checks = reading["descriptive_checks"]
        fields(checks, "yield all_calibration unlabelled_calibration")
        require(all(type(value) is bool for value in checks.values()), "non-boolean descriptive check")
        cell, target, name = path.split("/")
        require(reading["eligible"] == fresh[cell][target]["groups"][name]["share"]["count"]
                and reading["plugin_lower"] == result["power"]["plugin"]["cells"][path]["pass_lower"],
                "inconsistent diagnostic")
        require(isinstance(reading["flags"], list), "missing flags")
        fields(reading["legs"], "coverage mean median rms")
        for leg in reading["legs"].values():
            fields(leg, "original fresh same_direction fresh_exclusion_in_original_direction")
            for source in ("original", "fresh"):
                fields(leg[source], "value ci direction excludes_reference")
    fields(result["exit_strata"], "original fresh pooled")
    for block, by_cell in result["exit_strata"].items():
        fields(by_cell, " ".join(result[block]))
        for cell, strata in by_cell.items():
            report = result[block][cell]
            exits, converged, seen = {}, 0, set()
            for row in strata:
                fields(row, "draws exit_reason converged share rounds_quantiles warnings warned "
                            "crossings fallbacks scores EY1 ATE")
                reason, flag, n = row["exit_reason"], row["converged"], row["draws"]
                require(type(n) is int and n > 0 and type(flag) is bool
                        and (reason, flag) not in seen, "invalid exit stratum")
                seen.add((reason, flag))
                exits[reason] = exits.get(reason, 0) + n
                if flag:
                    converged += n
                for target in ("EY1", "ATE"):
                    detail = row[target]
                    fields(detail, "coverage bias sd error_quantiles se_quantiles width_quantiles "
                                   "score_over_se_quantiles")
                    rate(detail["coverage"], n)
                    for name in ("error_quantiles", "se_quantiles", "width_quantiles"):
                        vector(detail[name], 5)
                require(rate(row["share"], report["draws"]) == n, "bad stratum share")
                rate(row["warned"], n)
                vector(row["rounds_quantiles"], 5)
                for series in (row["scores"], row["EY1"]["score_over_se_quantiles"],
                               row["ATE"]["score_over_se_quantiles"]):
                    fields(series, "mean reduction" + ("" if cell in ("W", "SW") else " mechanism"))
                    for values in series.values():
                        vector(values, 5)
            require(exits == report["exits"] and converged == report["converged"]["count"],
                    "inconsistent exit strata")


def verify(files, ref, phase, final, validate=None, preserve_failure=False, extension=False):
    counts = EXTENSION_COUNTS if extension else COUNTS
    for part in ("smoke", "pilot") if phase == "pilot" else ("smoke",):
        spec = ref[part]
        manifest = spec["manifest"]
        records = spec["records"]
        require(len(records) == counts[part], "wrong stream")
        prefix = part + "/"
        rows = {k.removeprefix(prefix): v for k, v in files.items() if k.startswith(prefix)}
        require(rows.pop("manifest.json", None) == encode(manifest), "manifest mismatch")
        run = digest(encode(manifest))
        summary = rows.pop("summary.json", None)
        if "failure.json" in rows:
            require(preserve_failure and part == phase and summary is None and not final,
                    "failure evidence: preserve privately and stop")
            failure = decode(rows.pop("failure.json"))
            require(failure["run"] == run and isinstance(failure["error"], str)
                    and (set(failure) == {"run", "stage", "error"} and failure["stage"] == "summary"
                         or set(failure) == {"run", "job", "error"}
                         and failure["job"] in records.values()), "wrong failure")
        hashes = {}
        for name, data in rows.items():
            entry = decode(data)
            row = entry["row"]
            require(set(entry) == {"row", "run", "sha256"} and entry["run"] == run
                    and entry["sha256"] == digest(encode(row)), "invalid row digest or run")
            meta = records[name]
            require(encode({k: row[k] for k in meta}) == encode(meta), "wrong draw metadata")
            if validate:
                validate(prefix + name, row)
            hashes[name] = entry["sha256"]
        require(summary is not None or (part == phase and not final), "summary missing")
        if summary is not None:
            result = decode(summary)
            keys = {"run", "draws_sha256", "summaries"}
            if extension and part == "pilot":
                keys = set("run draws_sha256 original fresh pooled power diagnostics exit_strata".split())
            elif part == "pilot":
                keys.add("power")
            require(hashes.keys() == records.keys() and len(hashes) == counts[part]
                    and set(result) == keys and result["run"] == run
                    and result["draws_sha256"] == digest(encode(hashes)), "bad summary")
            if extension and part == "pilot":
                extension_fields(result, spec)
                print(part, "files", len(rows) + 2)
                continue
            require(set(result["summaries"]) == set(manifest["cells"]), "wrong summary cells")
            for cell, report in result["summaries"].items():
                cell_fields(report, cell, manifest["draws_per_cell"])
                require(report["phase"] == ("ext_smoke" if extension else part) and report["setting"] == cell
                        and report["bootstrap_seed"] == manifest["bootstrap"][cell]
                        and report["draws"] == manifest["draws_per_cell"]
                        and {"EY1", "ATE"} <= report.keys(), "wrong cell")
            if part == "pilot":
                power_fields(result["power"], result["summaries"])
        print(part, "files", len(rows) + 1 + int(summary is not None))


def write_files(root, files):
    require(not root.is_symlink(), "unsafe destination")
    for name, raw in files.items():
        path = root / name
        require(not path.parent.is_symlink() and not path.is_symlink(), "unsafe path")
        path.parent.mkdir(parents=True, exist_ok=True)
        if path.exists():
            require(path.read_bytes() == raw, "changed record")
        else:
            with path.open("xb") as stream:
                stream.write(raw)


def stage(files, extension=False):
    data = "rows/X314/extension-data/" if extension else DATA
    branch = "codex/x314-extend-ckpt" if extension else "codex/x314-pilot-ckpt"
    def git(*args):
        return subprocess.check_output(["git", *args]).decode().splitlines()

    require(git("branch", "--show-current") == [branch]
            and not git("status", "--porcelain"), "use a clean checkpoint worktree root")
    expected = {}
    for name, raw in files.items():
        header = f"blob {len(raw)}\0".encode()
        expected[data + name] = hashlib.sha1(header + raw).hexdigest()
    for entry in git("ls-tree", "-r", "HEAD", "--", data):
        info, name = entry.split("\t")
        require(info == f"100644 blob {expected[name]}", "changed or missing prior record")
    write_files(Path(data), files)
    git("add", "-f", "--sparse", "--", data)
    index = set(git("ls-files", "--stage", "--", data))
    require(index == {f"100644 {oid} 0\t{name}" for name, oid in expected.items()},
            "unexpected staged paths or bytes")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=("reference", "pack", "restore", "stage", "audit"))
    parser.add_argument("ref", type=Path)
    parser.add_argument("--phase", choices=COUNTS)
    parser.add_argument("--archive", type=Path)
    parser.add_argument("--sha")
    parser.add_argument("--root", type=Path)
    parser.add_argument("--final", action="store_true")
    parser.add_argument("--extension", action="store_true")
    args = parser.parse_args()
    validate = None
    if args.mode == "stage":
        ref = decode(args.ref.read_bytes())
    else:
        ref, validate = reference(args.extension)
        if args.mode == "reference":
            with args.ref.open("xb") as stream:
                stream.write(encode(ref))
            return
        require(encode(ref) == args.ref.read_bytes(), "changed environment or schedule")
    if args.mode == "pack":
        files = capture(args.root, args.phase)
        verify(files, ref, args.phase, args.final, validate, preserve_failure=True, extension=args.extension)
        pack(files, args.archive)
        return
    files = unpack(args.archive, ref, args.phase, args.sha)
    verify(files, ref, args.phase, args.final, validate, extension=args.extension)
    if args.mode == "stage":
        stage(files, args.extension)
    if args.mode == "restore":
        require(not any(args.root.iterdir()), "restore into empty output only")
        write_files(args.root, files)


if __name__ == "__main__":
    main()
