"""Read-only check of 16 middle L1 cells and pricing of the next three assignments."""
import math
import os
import sys

import axis
from axis import ladder
from axis_release import controls, emit, lines, price, require, verify


def released():
    """Recover the original pre-launch projections, preserving their denominators."""
    root = axis.ROOT
    report = lines(root / "release-early.jsonl")
    require((root / "release-early.status").read_text().strip() == "0"
            and not (root / "release-early.stderr").read_text().strip()
            and len(report) == 15 and report[-1] == dict(stage="done", pin=ladder.PIN),
            "early review checkpoint")
    batch, = [r for r in report if r.get("batch") == "learn-mid"]
    require(batch["stage"] == "budget" and batch["remaining"] == len(batch["cells"]) == 16,
            "early assignment count")
    expected = {axis.path(*c).name for c in axis.cells("learn-mid")}
    forecasts = {row["file"]: row for row in batch["cells"]}
    require(set(forecasts) == expected and math.isclose(
        sum(row["seconds"] for row in forecasts.values()), batch["extrap_cell_s"]
    ), "early assignment identity or total")
    return forecasts


def compare(cell, forecasts):
    file = axis.path(*cell)
    original = forecasts[file.name]
    prior, = original["extrap"]
    reason, projections = axis.project(*cell)
    fresh, = projections
    require(reason is None and original["hold"] is None
            and fresh["from_np"] == prior["from_np"]
            and math.isclose(fresh["extrap_s"], prior["extrap_s"])
            and math.isclose(original["seconds"], prior["extrap_s"])
            and fresh["extrap_bytes"] == prior["extrap_bytes"], file.name)
    # axis.read checks the paired exit status, terminal state and plan agreement.
    record = axis.read(*cell)
    rows = lines(file)
    result = dict(file=file.name, from_np=prior["from_np"], extrap_s=prior["extrap_s"],
                  extrap_bytes=prior["extrap_bytes"])
    if record is None:
        # A complete stop record is evidence of a stop, never a completed timing.
        require(rows[0]["pin"] == ladder.PIN, file.name)
        if rows[0]["stage"] == "hold":
            result.update(status="hold", reason=rows[0]["reason"])
        else:
            result.update(status=rows[-1]["status"], during=rows[-1].get("during"),
                          repeats=rows[-1].get("repeats"))
        return result

    checked = verify(cell)
    _, plan, *reps, summary = rows
    require(plan["peak"] >= plan["base"] and summary["repeats"] == 4
            and summary["process_tree_peak"] >= summary["peak"], file.name)
    n, p = rows[0]["n"], rows[0]["p"]
    for r in reps:
        x, y = r["largest_x"]
        require(r["design_bytes"] == 8 * max(n*p, x*y) and r["samples"] >= 2, file.name)
    result.update(status="completed", measured=checked,
                  elapsed_ratio=checked["elapsed"] / prior["extrap_s"],
                  rss_ratio=checked["peak"] / prior["extrap_bytes"],
                  cold_s=summary["cold"], warm_s=summary["warm"],
                  fits=[r["actual"] for r in reps], plan=[plan["min"], plan["max"]])
    return result


def totals(label, rows):
    observed = [r for r in rows if r["status"] == "completed"]
    elapsed = sum(r["measured"]["elapsed"] for r in observed)
    forecast = sum(r["extrap_s"] for r in observed)
    emit("comparison", group=label, completed=len(observed),
         incomplete=[r["file"] for r in rows if r["status"] != "completed"],
         elapsed_s=elapsed, comparable_extrap_s=forecast,
         elapsed_ratio=elapsed / forecast if forecast else None,
         max_elapsed_ratio=max((r["elapsed_ratio"] for r in observed), default=None),
         max_rss_ratio=max((r["rss_ratio"] for r in observed), default=None),
         peak_bytes=max((r["measured"]["peak"] for r in observed), default=None))


if __name__ == "__main__":
    require(sys.platform == "linux" and len(os.sched_getaffinity(0)) == 8, "Linux worker only")
    require(30*ladder.GIB <= ladder.psutil.virtual_memory().total <= 33*ladder.GIB, "check RAM")
    axis.check_grid()
    controls()
    forecasts = released()
    for cell in axis.cells("learn"):
        verify(cell)
    middle = []
    for cell in axis.cells("learn-mid"):
        row = compare(cell, forecasts)
        emit("middle", **row)
        middle.append(row)
    totals("300000x100", middle[:8])
    totals("100000x300", middle[8:])
    totals("learn-mid", middle)

    # Reuse the reviewed formulas, including the within-assignment allowance.
    edge = list(axis.cells("learn-edge"))
    price("learn-edge-n", edge[:8])
    price("learn-edge-p", edge[8:])
    price("learn-joint", list(axis.cells("learn-joint")))
    emit("done", pin=ladder.PIN)
