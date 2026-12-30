"""outcome_floor.py [DRAWS]: the calibration gates of `hazard_fitted` in outcome-floor-targeting with the new bound.

The bound moves a draw only if a visit has no event among the scored people of an arm. Those draws are read from the data and
fitted twice, with the shipped loadings and with the new ones. The shipped fit must give the committed row. The new intervals
then replace the committed ones, and the study's own reader computes the gates."""
import os, sys
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[v] = "1"
import dataclasses, warnings
import numpy as np, pandas as pd
from joblib import Parallel, delayed
from cleverly.longitudinal import estimator as E
from tests.studies import outcome_floor_targeting as s

NAME, cell, ship = "hazard_fitted", s.CELLS["hazard_fitted"], E.boundary_loadings
draws = int(sys.argv[1]) if len(sys.argv) > 1 else cell.kept


def former(*a, **k):
    x = ship(*a, **k)
    return dataclasses.replace(x, loadings=x.decision) if x else x


def one(i):
    warnings.simplefilter("ignore")
    f = cell.law.draw(cell.n, s.sample_rng(NAME, i))
    events = np.diff(f.groupby("a")[[f"y{k}" for k in range(1, 7)]].sum().values, axis=1)
    first = f.groupby("a")["y1"].sum().values
    if (events > 0).all() and (first > 0).all():
        return i, None, None
    out = []
    for loadings in (former, ship):
        E.boundary_loadings = loadings
        x = cell.law.fit(f, s.AUTO).estimates
        out.append({t: tuple(float(v) for v in x[t]) for t in cell.gated})
    return i, *out


rows = pd.read_parquet("tests/canonical/outcome_floor_targeting/property-replicates.parquet")
print(list(rows.columns), len(rows), flush=True)
found = [x for x in Parallel(2)(delayed(one)(i) for i in range(draws)) if x[1] is not None]
print(len(found), "of", draws, "draws have an arm and visit without an event", flush=True)
new, gap, moved, flips = rows.copy(), 0.0, 0, 0
at = {(r.cell, r.replicate): i for i, r in zip(new.index, new[["cell", "replicate"]].itertuples(index=False))}
for i, old, now in found:
    for t in cell.gated:
        j = at[s.property_cell(NAME, t), i]
        r = rows.loc[j]
        gap = max(gap, abs(r.estimate - old[t][0]), abs(r.std_error - old[t][1]))
        truth = cell.truths[t]
        cover = int(now[t][2] <= truth <= now[t][3])
        moved += now[t][1] != old[t][1]; flips += cover != r.covered
        new.loc[j, "std_error"] = now[t][1]; new.loc[j, "covered"] = cover
print("largest difference of the shipped fit from the committed rows", gap, "; moved", moved, "; coverage changed", flips)
own = [s.property_cell(NAME, t) for t in cell.gated]
for label, table in (("committed", rows), ("new", new)):
    g = s.gate_table(table[table.cell.isin(own)])
    print(label); print(g.to_string(index=False))
