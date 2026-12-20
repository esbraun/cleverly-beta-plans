"""H2 assignment postprocessing. No fitting, replays or release decisions."""
import math
from statistics import linear_regression
import sys

import axis
from axis_release import controls, emit, lines, require, verify


def measure(family, level, coord):
    cell = family, level, coord
    data = axis.read(*cell)
    file = axis.path(*cell)
    rows = lines(file)
    k, p = coord
    if data is None:
        terminal = rows[-1]
        require(rows[0]["pin"] == axis.ladder.PIN, file)
        status = "hold" if terminal["stage"]=="hold" else terminal["status"]
        emit("incomplete", file=file.name, n=1000*k, p=p, status=status,
             reason=terminal.get("reason"), family=family, level=level)
        return None
    info = verify(cell)
    _, plan, *reps, summary = rows
    peak = reps[summary["peak_i"]]
    require(peak["peak"] == summary["peak"], file)
    emit("cell", family=family, level=level, n=1000*k, p=p, **info,
         planned=[plan["min"],plan["max"]], exact=plan["exact"],
         made=[r["actual"] for r in reps], cold_s=summary["cold"],
         increments=[r["delta"] for r in reps],
         cold_learner_s=reps[0]["learner"], cold_overhead_s=reps[0]["overhead"],
         warm=summary["warm"], warm_overhead_s=[r["overhead"] for r in reps[1:]],
         max_delta=summary["max_delta"], peak_input=peak["input_equiv"],
         peak_baseline=peak["base"], peak_design_bytes=peak["design_bytes"],
         peak_fit_bytes=peak["peak"])
    return data


def summarize(level):
    require(level in ("L0","L1"),level)
    axis.check_grid()
    controls()
    cells = [(f,level,axis.PILOT) for f in axis.FAMILIES]
    cells += [c for group in axis.BATCHES for c in axis.cells(group) if c[1] == level]
    require(len(cells) == len(set(cells)) == 70, level)
    table = {(f,c):measure(f,l,c) for f,l,c in cells}
    for family in axis.FAMILIES:
        for j, coords in enumerate(([(n,100) for n in (10,30,100,300,1000)],
                                    [(100,p) for p in (20,100,300,1000)])):
            valid = [c for c in coords if table[family,c] is not None]
            missing = [c for c in coords if table[family,c] is None]
            fits = {}
            for field in ("overhead","max_delta"):
                vals = [table[family,c][field] for c in valid]
                if len(vals) < 3 or min(vals) <= 0:
                    fits[field] = None
                    continue
                fit = linear_regression([math.log(c[j]) for c in valid],list(map(math.log,vals)))
                fits[field] = dict(slope=fit.slope,
                    extrapolated=[math.exp(fit.intercept + fit.slope*math.log(c[j])) for c in missing])
            emit("axis",family=family,level=level,axis=("n","p")[j],
                 measured=[[n*1000,p] for n,p in valid],
                 missing=[[n*1000,p] for n,p in missing],**fits)
    emit("done",pin=axis.ladder.PIN,level=level,
         measured=sum(t is not None for t in table.values()),total=len(table))


if __name__ == "__main__":
    summarize(sys.argv[1])
