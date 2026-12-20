"""Read-only review of committed Linux scale measurements. No learner runs."""
import json
import math
import os
from pathlib import Path
from statistics import median
import sys

import axis
from axis import ladder


def emit(kind, **values):
    print(json.dumps(dict(stage=kind, **values), allow_nan=False))


def require(condition, detail):
    if not condition:
        raise ValueError(detail)


def lines(file):
    return [json.loads(s) for s in file.read_text().splitlines()]


def controls():
    root = axis.ROOT
    items = lines(root / "controls.jsonl")
    require((root / "controls.status").read_text().strip() == "0" and len(items) == 15
            and items[-1]["stage"] == "done" and items[0]["observed"] == [1, 9], "controls")
    bounds = {}
    extra = {}
    for i, family in enumerate(axis.JOINT):
        low, near, at = items[1 + 3*i:4 + 3*i]
        bound = low["predicted"]
        expected = "PointMemoryError" if family == "point" else "LongitudinalMemoryError"
        for row, budget in ((low, 2**20), (near, bound - 1)):
            require(row["family"] == family and row["observed"] == expected
                    and row["budget"] == row["reported_budget"] == budget
                    and row["predicted"] == bound and row["calls"] == row["attempted"] == 0, family)
        require(at["family"] == family and at["budget"] == bound and at["observed"] == "completed"
                and at["attempted"] > 0 and 2**20 < bound <= ladder.GIB, family)
        bounds[family] = bound
    for row in items[1:-1]:
        if row["observed"] == "completed":
            require(row["observed_extra_blocks"] == len(row["sources"]), row["family"])
            extra[row["family"] + "-" + row["level"]] = row["observed_extra_blocks"]
    require(set(extra) == {f + "-L0" for f in axis.JOINT} |
            {f + "-" + level for f in ("med", "imed") for level in ("L0", "L1")}, "coverage")
    emit("controls", boundary_bytes=bounds, observed_extra_blocks=extra)


def verify(cell):
    family, level, coord = cell
    file = axis.path(*cell)
    data = axis.read(*cell)
    require(data is not None, file)
    env, plan, *reps, summary = lines(file)
    pilot = lines(axis.path(family, level, axis.PILOT))[0]
    for field in ("versions", "seed", "cat", "threads", "affinity", "n_jobs", "n_folds",
                  "python", "os", "poll_s", "cap_s"):
        require(pilot[field] == env[field], (file, field))
    for row in reps:
        require(row["actual"] == len(row["fits"]) and ladder.agrees(plan, row["actual"])
                and row["wall"] - row["learner"] == row["overhead"]
                and row["delta"] == row["peak"] - row["base"] >= 0
                and row["design_equiv"] == row["delta"] / row["design_bytes"], file)
    peak = max(reps, key=lambda r: r["peak"])
    require(peak["peak"] == summary["peak"] and peak["i"] == summary["peak_i"]
            and summary["cold"] == reps[0]["wall"]
            and max(r["delta"] for r in reps) == summary["max_delta"], file)
    for key in ("wall", "learner", "overhead"):
        require(median(r[key] for r in reps[1:]) == summary["warm"][key], file)
    return dict(file=file.name, elapsed=data["elapsed"], peak=data["peak"],
                cold_equiv=reps[0]["design_equiv"], peak_equiv=peak["design_equiv"],
                max_equiv=max(r["design_equiv"] for r in reps),
                warnings=sorted({w for r in [plan, *reps] for w in r["warnings"]}))


def early():
    for level in ("L0", "L1"):
        pilots = {family: verify((family, level, axis.PILOT)) for family in axis.FAMILIES}
        total = forecast = 0.
        for coord in axis.EARLY:
            group = []
            n, p = coord[0] / 10, coord[1] / 100
            factor = n * max(1, p) if level == "L0" else (0.7 + 0.3*n) * p
            for family, pilot in pilots.items():
                record = verify((family, level, coord))
                record["budget_s"] = min(ladder.CAP, 11 + (pilot["elapsed"] - 11) * factor)
                reason, projection = axis.project(family, level, coord)
                require(reason is None and len(projection) == 1, record["file"])
                record["extrap_s"] = projection[0]["extrap_s"]
                record["actual_over_projection"] = record["elapsed"] / record["extrap_s"]
                group.append(record)
            elapsed = sum(r["elapsed"] for r in group)
            budget = sum(r["budget_s"] for r in group)
            total += elapsed
            forecast += budget
            emit("observed", level=level, n=1000*coord[0], p=coord[1], records=group,
                 elapsed_s=elapsed, pilot_budget_s=budget, peak_bytes=max(r["peak"] for r in group))
        emit("early_total", level=level, elapsed_s=total, pilot_budget_s=forecast,
             pilot_observed_s=sum(r["elapsed"] for r in pilots.values()))


def existing(cell):
    file = axis.path(*cell)
    require(file.exists() == Path(str(file) + ".status").exists(), f"partial: {file.name}")
    if file.exists():
        axis.read(*cell)
        return True
    return False


def price(batch, cells):
    # These records are forecasts only. The supervisor still calls axis.run
    # on each assigned key so actual holds are recorded by the frozen driver.
    remaining = [cell for cell in cells if not existing(cell)]
    if not remaining:
        emit("finished_assignment", batch=batch)
        return
    records = []
    for family, level, coord in remaining:
        entry = dict(file=axis.path(family, level, coord).name)
        needed = {(family, level, x) for path in axis.PATHS[coord] for x in path}
        missing = [dep for dep in needed if not existing(dep)]
        if any(dep not in remaining for dep in missing):
            emit("wait", batch=batch, reason="prior assignment outstanding")
            return
        if missing:
            # Budget only for downstream cells that need fresh measurements
            # inside this assignment. Never use this placeholder for a hold.
            anchor = (100, 100) if level == "L0" else (100, 300)
            base = axis.read(family, level, anchor)
            if base is None:
                entry.update(hold="predecessor_incomplete", seconds=0)
            else:
                growth = (coord[0] / anchor[0]) * (coord[1] / anchor[1])
                seconds = 11 + max(0., base["elapsed"] - 11) * growth
                entry.update(budget_only_from_np=[anchor[0]*1000, anchor[1]],
                             seconds=min(ladder.CAP, seconds))
        else:
            reason, paths = axis.project(family, level, coord)
            entry.update(hold=reason, extrap=paths,
                         seconds=0 if reason else max(r["extrap_s"] for r in paths))
        records.append(entry)
    seconds = sum(r["seconds"] for r in records)
    # In addition to one hour for setup and transfers, display a separate
    # boundary check. The 3500 s supervisor check occurs before the final
    # cell, so that cell's own duration overlaps the remaining reserve.
    hours = math.ceil(seconds / 3600) + 1 if seconds else 0
    boundary = 300 + 8 * (len(records)-1) + seconds - records[-1]["seconds"] + 3500 + 120
    safe_hours = max(hours, math.ceil(boundary / 3600)) if seconds else 0
    emit("budget", batch=batch, remaining=len(records), cells=records,
         extrap_cell_s=seconds, brief_hours=hours, last_start_scenario_s=boundary,
         scenario_hours=safe_hours, scenario_allowance_usd=round(0.13*safe_hours, 2),
         over_twelve_hours=safe_hours > 12)


if __name__ == "__main__":
    require(sys.platform == "linux" and len(os.sched_getaffinity(0)) == 8, "Linux worker only")
    require(30*ladder.GIB <= ladder.psutil.virtual_memory().total <= 33*ladder.GIB, "check RAM")
    axis.check_grid()
    controls()
    early()
    for batch in ("light-wide", "learn-mid", "learn-edge", "learn-joint"):
        jobs = list(axis.cells(batch))
        if batch == "learn-edge":
            price(batch + "-n", jobs[:8])
            price(batch + "-p", jobs[8:])
        else:
            price(batch, jobs)
    emit("done", pin=ladder.PIN)
