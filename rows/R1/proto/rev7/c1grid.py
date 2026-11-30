"""Does the c1 grid's edge move a gated reading? (R1 plan rev 7, 5.1.)

On the same draws at n = 4,000, fits D-sieve with the shipped grid {5/4 ... 1/4} and with the
grid widened to {2, 3/2, 5/4, 1, 3/4, 1/2, 3/8, 1/4, 1/8, 1/16} (patched into the engine for this
script only), and records the estimate, SE, representer errors and chosen c1.

    c1grid.py LAW R OUT     # LAW in dl_mar, dl_mtp, dl_point
    c1grid.py sum OUT
"""

from __future__ import annotations

import json
import sys
from multiprocessing import Pool

import numpy as np
import pandas as pd

from cleverly.riesz import engine, min_distance
from tests.studies import riesz_direct as study
from tests.studies import riesz_study_tools as T

SEED0 = 78_000_000
SHIPPED = engine.GRID
WIDE = (2.0, 1.5, 1.25, 1.0, 0.75, 0.5, 0.375, 0.25, 0.125, 0.0625)


def one(args: tuple[str, int]) -> list[dict]:
    law, r = args
    frame = study.draw(law, 4_000, SEED0 + r)
    out = []
    for name, grid in (("shipped", SHIPPED), ("wide", WIDE)):
        engine.GRID = grid
        min_distance.GRID = grid
        res = study.fit(law, "D-sieve", frame, r)
        est = study.estimate_of(law, res, study.GATED[law])
        row = T.inference_row(est, study.truth(law, study.GATED[law]), False)
        reading = study.read(law, res)
        out.append(
            {"law": law, "r": r, "grid": name, "estimate": row["estimate"], "se": row["std_error"],
             "truth": row["truth"], "covered": row["covered"],
             "errors": reading.errors, "c1": reading.c1}
        )
    engine.GRID = SHIPPED
    min_distance.GRID = SHIPPED
    return out


def run(law: str, reps: int, out: str) -> None:
    with Pool(4) as pool, open(out, "a") as fh:
        for rows in pool.imap_unordered(one, [(law, r) for r in range(reps)], chunksize=2):
            for row in rows:
                fh.write(json.dumps(row) + "\n")


def summary(out: str) -> None:
    d = pd.read_json(out, lines=True)
    for (law, grid), g in d.groupby(["law", "grid"]):
        e = g.estimate - g.truth
        errs = pd.DataFrame(list(g.errors)).mean().round(4).to_dict()
        c1 = pd.Series([v for m in g.c1 for vals in m.values() for v in vals])
        edge = {"top": float((c1 == c1.max()).mean()), "bottom": float((c1 == c1.min()).mean())}
        print(f"{law} {grid:7s} R={len(g)} sd {e.std(ddof=1):.5f} meanSE {np.sqrt((g.se**2).mean()):.5f} "
              f"ratio {np.sqrt((g.se**2).mean())/e.std(ddof=1):.3f} errors {errs} "
              f"c1 range {c1.min()}-{c1.max()} share at chosen extremes {edge}")
    for law, g in d.groupby("law"):
        p = g.pivot(index="r", columns="grid", values="estimate")
        s = g.pivot(index="r", columns="grid", values="se")
        sd = g.groupby("grid").apply(lambda x: (x.estimate - x.truth).std())
        print(law, "corr", round(np.corrcoef(p.shipped, p.wide)[0, 1], 4),
              "meanSE wide/shipped", round(float(s.wide.mean() / s.shipped.mean()), 4))


if __name__ == "__main__":
    if sys.argv[1] == "sum":
        summary(sys.argv[2])
    else:
        run(sys.argv[1], int(sys.argv[2]), sys.argv[3])
