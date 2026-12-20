"""Schedule the remaining numeric scale cells. See briefs/H-ladder-2.md."""
import json
import math
from pathlib import Path
from statistics import linear_regression
import subprocess
import sys
import tempfile

import ladder

ROOT = Path("runs/H-ladder-2").resolve()
PILOTS = ROOT.with_name("H-ladder-pilot")
FAMILIES = ("point", "cond", "tilt", "shift", "long", "surv", "med", "imed")
JOINT = ("point", "long", "surv")
# Coordinates here use thousands of observations and raw covariate count.
PILOT = (10, 100)
EARLY = [(30, 100), (100, 20), (100, 100)]
MID = [(300, 100), (100, 300)]
EDGE = [(1000, 100), (100, 1000)]
CROSS = [(300, 300), (1000, 300)]
BATCHES = {
    "light": ("L0", EARLY),
    "learn": ("L1", EARLY),
    "light-wide": ("L0", MID + EDGE + CROSS),
    "learn-mid": ("L1", MID),
    "learn-edge": ("L1", EDGE),
    "learn-joint": ("L1", CROSS),
}
# Each path ends at the nearest smaller observation. Use the last two when
# both have the same other dimension. There are two paths to the first joint.
PATHS = {
    (30, 100): [(PILOT,)],
    (100, 20): [(PILOT,)],
    (100, 100): [(PILOT, (30, 100))],
    (300, 100): [((30, 100), (100, 100))],
    (100, 300): [((100, 20), (100, 100))],
    (1000, 100): [((100, 100), (300, 100))],
    (100, 1000): [((100, 100), (100, 300))],
    (300, 300): [((30, 100), (100, 100), (100, 300)),
                 ((100, 20), (100, 100), (300, 100))],
    (1000, 300): [((100, 300), (300, 300))],
}


def cells(batch):
    level, coords = BATCHES[batch]
    for coord in coords:
        for family in (JOINT if coord in CROSS else FAMILIES):
            yield family, level, coord


def path(family, level, coord):
    k, p = coord
    root = PILOTS if coord == PILOT else ROOT
    return root / f"{family}-{level}-{k * 1000}-{p}.jsonl"


def check_grid():
    unique = [cell for batch in BATCHES for cell in cells(batch)]
    if len(unique) != 124 or len(set(unique)) != 124 or any(c == PILOT for _, _, c in unique):
        raise ValueError("unexpected grid")
    seen = {(family, level, PILOT) for family in FAMILIES for level in ("L0", "L1")}
    for family, level, coord in unique:
        for route in PATHS[coord]:
            if any((family, level, x) not in seen for x in route):
                raise ValueError("unreachable predecessor")
        seen.add((family, level, coord))


def read(family, level, coord):
    """Refuse missing, partial or off-protocol prior results."""
    file = path(family, level, coord)
    status = int(Path(str(file) + ".status").read_text())
    rows = [json.loads(line) for line in file.read_text().splitlines()]
    if status == 75 and len(rows) == 1 and rows[0].get("stage") == "hold":
        hold = rows[0]
        if (hold["family"], hold["level"], hold["n"], hold["p"]) != (
                family, level, coord[0] * 1000, coord[1]):
            raise ValueError(file)
        return None
    if (status == 1 and rows and rows[-1].get("stage") == "summary"
            and rows[-1].get("status") in ("guarded", "refused", "timed_out", "harness_guard")
            and (rows[0]["family"], rows[0]["level"], rows[0]["n"], rows[0]["p"], rows[0]["pin"])
            == (family, level, coord[0] * 1000, coord[1], ladder.PIN)):
        return None
    if status or [r["stage"] for r in rows] != ["environment", "plan"] + 4 * ["estimate"] + ["summary"]:
        raise ValueError(f"inspect predecessor before release: {file}")
    env, plan, *reps, summary = rows
    if ((env["family"], env["level"], env["n"], env["p"]) != (family, level, coord[0] * 1000, coord[1])
            or env["pin"] != ladder.PIN or env["threads"] != ladder.THREADS or env["affinity"] != 8
            or env["cap_s"] != ladder.CAP or plan["calls"] or not summary["counts_match"]
            or [r["i"] for r in reps] != [0, 1, 2, 3]
            or any(r["status"] != "completed" for r in rows[1:])
            or any(r["overhead"] < 0 or r["learner"] < 0 or not r["agrees"] for r in reps)):
        raise ValueError(f"invalid prior record: {file}")
    return dict(elapsed=summary["elapsed"], peak=max(plan["peak"], summary["process_tree_peak"]),
                overhead=summary["warm"]["overhead"], max_delta=summary["max_delta"])


def project(family, level, coord):
    predictions = []
    for route in PATHS[coord]:
        data = [read(family, level, x) for x in route]
        if None in data:
            return "predecessor_incomplete", predictions
        last = data[-1]
        # With p decreasing (pilot to 100k x 20), assume no width saving.
        ratio = max(a / b for a, b in zip(coord, route[-1]))
        slope = 1.0
        if len(route) > 1:
            # For a joint crossing take the observed n or p slope from its
            # measured axis, then multiply the corresponding off-axis anchor.
            first, second = data[:2]
            step = max(b / a for a, b in zip(route[0], route[1]))
            slope = max(0., math.log(second["elapsed"] / first["elapsed"]) / math.log(step))
        predictions.append(dict(from_np=[[1000 * k, p] for k, p in route],
                                elapsed_power=slope, step=ratio,
                                extrap_s=last["elapsed"] * ratio**slope,
                                extrap_bytes=math.ceil(last["peak"] * ratio)))
    if max(r["extrap_s"] for r in predictions) >= ladder.CAP:
        return "projected_time", predictions
    if max(r["extrap_bytes"] for r in predictions) >= ladder.psutil.virtual_memory().total - 3 * ladder.GIB:
        return "projected_rss", predictions
    return None, predictions


def run(family, level, n, p):
    coord = (n // 1000, p)
    if n % 1000 or not any((family, level, coord) in cells(b) for b in BATCHES):
        raise ValueError("outside H-ladder-2")
    ROOT.mkdir(parents=True, exist_ok=True)
    file = path(family, level, coord)
    if file.exists() or Path(str(file) + ".status").exists() or (PILOTS / file.name).exists():
        raise FileExistsError(file)
    reason, predictions = project(family, level, coord)
    info = dict(family=family, level=level, n=n, p=p, pin=ladder.PIN, projections=predictions)
    if reason:
        with file.open("x") as out:
            print(json.dumps(dict(info, stage="hold", reason=reason)), file=out)
        print(file.read_text(), end="")
        return 75
    print(json.dumps(dict(info, stage="preflight")), flush=True)
    # Preserve the pilot script and its process boundaries unchanged. Only
    # its relative output directory is redirected, never an existing file.
    with tempfile.TemporaryDirectory() as scratch:
        staging = Path(scratch) / "runs"
        staging.mkdir()
        (staging / PILOTS.name).symlink_to(ROOT, target_is_directory=True)
        args = [sys.executable, "-B", "-u", str(Path(ladder.__file__).resolve()),
                family, level, str(n), str(p)]
        return subprocess.run(args, cwd=scratch).returncode


def report():
    for family in FAMILIES:
        for level in ("L0", "L1"):
            for axis, coords in (
                ("n", [(k, 100) for k in (10, 30, 100, 300, 1000)]),
                ("p", [(100, p) for p in (20, 100, 300, 1000)]),
            ):
                index = 0 if axis == "n" else 1
                valid = []
                held = []
                for coord in coords:
                    data = read(family, level, coord)
                    if data is None:
                        held.append(coord)
                    else:
                        valid.append((coord, data))
                row = dict(family=family, level=level, axis=axis,
                           measured_np=[[k * 1000, p] for (k, p), _ in valid],
                           unmeasured_np=[[k * 1000, p] for k, p in held])
                for key in ("overhead", "max_delta"):
                    if len(valid) < 3 or any(data[key] <= 0 for _, data in valid):
                        row[key] = None
                        continue
                    fit = linear_regression([math.log(coord[index]) for coord, _ in valid],
                                            [math.log(data[key]) for _, data in valid])
                    row[key] = dict(slope=fit.slope,
                                    extrap=[math.exp(fit.intercept + fit.slope * math.log(c[index]))
                                            for c in held])
                print(json.dumps(row))


if __name__ == "__main__":
    check_grid()
    match sys.argv[1:]:
        case ["list", batch]:
            for family, level, (k, p) in cells(batch):
                print(family, level, 1000 * k, p)
        case ["run", family, level, n, p]:
            sys.exit(run(family, level, int(n), int(p)))
        case ["report"]:
            report()
        case _:
            sys.exit("use list BATCH, run FAMILY LEVEL N P, or report")
