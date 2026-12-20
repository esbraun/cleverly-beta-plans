"""Production record format, deterministic checks and read-only receipt validation."""
import gzip
from hashlib import sha256
from importlib.metadata import version
import json
import math
import os
from pathlib import Path
import platform
import re
from statistics import mean
import subprocess

from scipy.stats import binom

import band_pilot as base
from band_pilot_checks import close, decision_ok, reading, tripwires
from band_pilot_watch import THREADS
from band_windows import check, folder, phase_counts, windows

REFS = {"nominal": .05, "gross": .10}
AUDIT = Path(__file__).resolve().parents[2]


def git(root, *args):
    return subprocess.check_output(["git", "-C", str(root), *args],
                                   text=True, timeout=12).strip()


def encode(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def metadata(revision, origin, phase, cell, endpoints, primary, lock_sha):
    root = Path(os.environ["G_BAND_ROOT"]).resolve()
    check(Path.cwd().resolve() == AUDIT and __debug__ and
          git(AUDIT, "rev-parse", "HEAD") == revision and
          git(root, "rev-parse", "HEAD") == base.PIN and not git(root, "status", "--porcelain")
          and Path(base.cleverly.__file__).resolve() == root / "src/cleverly/__init__.py"
          and Path(base.fixture.__file__).resolve() == root / "tests/studies/refuter_calibration_band.py",
          "checkout mismatch")
    check(re.fullmatch("[0-9a-f]{40}", origin), "invalid freeze")
    files = ["probes/G/band_" + name + ".py" for name in
             ("pilot", "pilot_checks", "pilot_draws", "pilot_watch", "windows", "main",
              "records", "read", "worker")]
    files += ["briefs/R_worker.py", "G-band-plan.md", "runs/wave-g-band-pilot.txt"]
    inputs = {name: sha256(Path(name).read_bytes()).hexdigest() for name in files}
    check(not git(AUDIT, "status", "--porcelain", "--", *files), "modified source")
    ref = Path("runs/wave-g-band-pilot.txt").read_text().splitlines()
    versions = {name: version(name) for name in ("cleverly", "numpy", "scipy", "pandas",
                                                  "scikit-learn")}
    check(platform.machine() == "x86_64" and platform.python_version() == ref[7].split()[0]
          and all(k + " " + v in ref for k, v in versions.items())
          and all(os.environ.get(k) == "1" for k in (*THREADS, "POLARS_MAX_THREADS")),
          "runtime change")
    suite = sha256(encode(inputs)).hexdigest()
    if phase == "confirmation":
        check(primary["pin"] == base.PIN and primary["suite"] == suite and
              origin != primary["origin"], "confirmation source or release mismatch")
        count = primary["clean"]["count"]
        for key, p in REFS.items():
            tail = float(binom.sf(count-1, 1250, p))
            decision = primary["decisions"][key]
            check(decision["tail"] == tail and decision["alarm"] == (tail < .001)
                  and decision["trigger"] == (.0001 <= tail <= .01), "primary decision mismatch")
    else:
        check(phase == "primary" and primary is None, "invalid phase")
    return dict(schema=1, phase=phase, cell=cell, stage_targets=endpoints, primary_sha=lock_sha,
                origin=origin, pin=base.PIN, suite=suite, python=platform.python_version(),
                packages=versions, threads=1, checks=tripwires())


def identity(meta, i):
    n, plants = phase_counts(meta["phase"])
    check(0 <= i < n, "invalid index")
    phase = 1 if meta["phase"] == "primary" else 2
    seed = 812000000 + 10000000*phase + 1000000*base.CASES.index(meta["cell"]) + 100*i
    return dict(index=i, seed=seed, fit_seed=seed+1, refute_seed=seed+2,
                mask_seeds=list(range(seed+10, seed+30)) if i < plants else [])


def number(x):
    return type(x) in (int, float) and math.isfinite(x)


def untag(x):
    if number(x):
        return x
    return {"NaN": math.nan, "+Inf": math.inf, "-Inf": -math.inf}[x]


def validate_call(cell, label, fit, obs):
    stale = label == "stale"
    panel = cell == "LJ1"
    check(obs["complete"] is True and obs["requested"] == obs["verified_refits"] == 20
          and obs["draws_seen"] == obs["verified_assignments"] == 40
          and obs["draw_digest"] == obs["replay_digest"]
          and re.fullmatch("[0-9a-f]{64}", obs["draw_digest"])
          and obs["complete_passes"] == 2 and obs["refits_seen"] == 20
          and obs["route"] == "classifier" and obs["max_error"] <= 1e-10
          and obs["swapped_rejected"] and obs["flipped_rejected"]
          and obs["controls"] == (["identity", "nearest_only", "wrong_history"] if panel
                                   else ["identity", "raw_doses"]), "draw audit")
    size = (300 if panel else 200) if stale else 0
    check(obs["per_mask"] == size and obs["administered_masks"] == len(obs["changed"])
          == (40 if stale else 0) and obs["changed"][:20] == obs["changed"][20:]
          and all(0 < x <= size for x in obs["changed"]), "mask checks")
    check(obs["target"] == base.TARGETS[cell] and obs["expectation"] == "~ 0"
          and obs["expected_draw"] == ("band_markov" if panel else "band_permute")
          and obs["expected_eligible"] and obs["original_support"] == fit["support"]
          and obs["study"] == ["refuter-calibration-band", f"refuter_size/{cell}__placebo",
                                f"refuter_power/{cell}__placebo_stale_rows"]
          and obs["scope"] and obs["conditions"] and obs["evidence"] and not obs["withheld"]
          and "declared band" in obs["detail"] and obs["failures"] == 0
          and len(obs["values"]) == len(obs["ses"]) == len(obs["folds"]) == 20
          and all(number(x) for x in obs["values"] + obs["ses"]), "public record")
    kind, score, p, reject = reading(obs["values"], fit["se"], fit["psi"])
    check(obs["kind"] == kind and close(obs["mean"], mean(obs["values"]))
          and close(untag(obs["t"]), score) and close(untag(obs["p"]), p)
          and decision_ok(obs["rung"], obs["passed"], obs["verdict"], True, reject),
          "verdict or t arithmetic")


def validate(row, meta, i, job):
    check(row["meta"] == meta and row["job"] == job and
          re.fullmatch("[0-9a-f]{40}", row["revision"])
          and all(row[k] == v for k, v in identity(meta, i).items()), "trial metadata")
    cell = meta["cell"]
    start, stop = next((a, b) for a, b in windows(meta["phase"], cell) if a <= i < b)
    check(row["window"] == [start, stop] and row["lane"] == (i-start) % 7,
          "wrong window or lane")
    expected = ["fit", "clean"] + (["stale"] if row["mask_seeds"] else [])
    stage = row["failure_at"]
    check(stage is None or (stage in expected and row["error"]["type"] and
                             isinstance(row["error"]["message"], str)), "failure record")
    done = expected if stage is None else expected[:expected.index(stage)]
    check(set(row["calls"]) == set(done[1:]) | ({stage} if stage in ("clean", "stale") else set()),
          "incomplete call inventory")
    if "fit" in done:
        fit = row["fit"]
        check(fit["route"] == "classifier" and fit["support"] and fit["inference"] == "influence_curve"
              and number(fit["psi"]) and number(fit["se"]) and row["position_error"] <= 1e-10
              and fit["axes"]["n"] == 2000 and fit["axes"]["cross_fitting"] == "folds=5"
              and (cell != "LJ1" or fit["axes"]["min_event_count"] >= 688), "fit audit")
        for label in done[1:]:
            validate_call(cell, label, fit, row["calls"][label])
        if "stale" in done:
            check(row["calls"]["clean"]["folds"] == row["calls"]["stale"]["folds"],
                  "plant changed folds")
    return done


def inventory(meta):
    phase, cell = meta["phase"], meta["cell"]
    directory = folder(phase, cell)
    entries = {}
    for path in sorted(directory.glob("*/main/*/*.json.gz")):
        job = path.parents[2].name
        check(re.fullmatch("rmain-gband-" + phase + "-[a-z0-9-]+", job)
              and path.parent.name == cell.lower() and re.fullmatch(r"[0-9]{5}\.json\.gz", path.name)
              and path.is_file() and not path.is_symlink(), "unexpected record path")
        i = int(path.name[:5])
        check(i not in entries and i < phase_counts(phase)[0], "duplicate or invalid trial")
        entries[i] = (job, path)
    return entries


def load_record(meta, i, entry):
    job, path = entry
    raw = path.read_bytes()
    row = json.loads(gzip.decompress(raw))
    done = validate(row, meta, i, job)
    return row, done, sha256(raw).hexdigest()
