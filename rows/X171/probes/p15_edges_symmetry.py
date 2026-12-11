"""X171 p15: the C2, C3 and C7 items findings review 1 found without a verdict (gap G3).

Run from a cleverly-tmle clone: python <plans>/rows/X171/probes/p15_edges_symmetry.py
Small in-sample Cox fits on law CT (as p08): arm relabeling symmetry, dotted column names, no
events, no events of one cause, a regime no unit follows at baseline, a treated level missing from
a fold (cross-fitted), the horizon at the end of follow-up, and global state before and after.
"""
import sys, os, warnings, json
import numpy as np, pandas as pd
sys.path.insert(0, os.getcwd())
from cleverly.survival import ContinuousLongitudinalTMLE, CoxHazard
from tests.studies import continuous_time_longitudinal_law as laws

base = laws.sample_ct(600, 7)
COLS = dict(laws.COLUMNS)
cox = [CoxHazard("main")]
LIB = dict(hazard_library=cox, visit_library=cox, censoring_library=cox)

def est(**kw):
    args = dict(regimes={"always": 1, "never": 0}, reference="never", causes=laws.CAUSES,
                cross_fit=False, random_state=0, **LIB)
    h = kw.pop("horizons", [10.0, 20.0])
    args.update(kw)
    return ContinuousLongitudinalTMLE(h, **args)

def run(label, build, frame=None, cols=None):
    try:
        with warnings.catch_warnings(record=True) as w:
            warnings.simplefilter("always")
            r = build().fit(base if frame is None else frame, **(cols or COLS))
        msgs = sorted({f"{x.category.__name__}: {str(x.message)[:90]}" for x in w})
        print(f"[OK ] {label}: {len(r)} estimates; warns={msgs}")
        return r
    except Exception as e:
        print(f"[ERR] {label}: {type(e).__module__}.{type(e).__name__}: {str(e)[:260]}")

def vals(r):
    return {k: (v.psi, v.variance) for k, v in r.items()}

# global state
import matplotlib
rng_before = np.random.get_state()[1].copy()
filters_before = list(warnings.filters)
rc_before = dict(matplotlib.rcParams)
try:
    from threadpoolctl import threadpool_info
    pools_before = [(p["internal_api"], p["num_threads"]) for p in threadpool_info()]
except Exception:
    pools_before = None
r0 = run("baseline", est)
print("global RNG unchanged:", np.array_equal(rng_before, np.random.get_state()[1]))
print("warning filters unchanged:", filters_before == list(warnings.filters))
print("rcParams unchanged:", rc_before == dict(matplotlib.rcParams))
import matplotlib.pyplot as plt
print("open figures:", len(plt.get_fignums()))
if pools_before is not None:
    print("thread pools unchanged:", pools_before == [(p["internal_api"], p["num_threads"]) for p in threadpool_info()])

# arm relabeling: A -> 1 - A with the regimes' levels swapped gives the same numbers
flip = base.copy(); flip["A"] = 1 - flip["A"]
r1 = run("relabeled arms", lambda: est(regimes={"always": 0, "never": 1}), flip)
if r0 and r1:
    a, b = vals(r0), vals(r1)
    print("relabel identical:", a == b, "max abs diff:", max(abs(a[k][0] - b[k][0]) for k in a))
# swapped reference: the difference changes sign
r2 = run("reference always", lambda: est(reference="always"))
if r0 and r2:
    d0 = {k: v.psi for k, v in r0.items() if k.startswith("ate")}
    d2 = {k: v.psi for k, v in r2.items() if k.startswith("ate")}
    print("ate keys", list(d0)[:1], list(d2)[:1])
    pairs = [(d0[k], d2[k.replace("always vs never", "never vs always")]) for k in d0
             if k.replace("always vs never", "never vs always") in d2]
    print("swap antisymmetric:", len(pairs), "pairs, max |a + b| =", max(abs(x + y) for x, y in pairs) if pairs else None)

# dotted column names
dotted = base.rename(columns={"W1": "w.1", "L": "l.t", "A": "trt.a", "id": "unit.id"})
c = dict(COLS, id="unit.id", treatment="trt.a", baseline=["w.1", "W2"], time_varying=["l.t"])
r3 = run("dotted names", est, dotted, c)
if r0 and r3:
    print("dotted identical:", vals(r0) == vals(r3))

# no events at all, and no events of cause 2
none = base.copy(); none["event"] = 0
run("no events", est, none)
one = base.copy(); one.loc[one["event"] == 2, "event"] = 0
run("no cause-2 events", est, one)

# a regime no unit follows at baseline: every first row treated
first = base.copy(); first.loc[first["start"] == 0, "A"] = 1
run("never regime has no baseline followers", est, first)

# a treated level missing from a fold: only 3 units ever treated, cross-fitted 5 folds
rare = base.copy(); treated_ids = rare["id"].unique()[:3]
rare["A"] = np.where(rare["id"].isin(treated_ids), rare["A"], 0)
run("3 treated units, cross-fitted", lambda: est(cross_fit=True, n_folds=5), rare)

# horizon at the end of follow-up (administrative censoring at 30)
print("max stop:", base["stop"].max(), "censored at 30:", int(((base["stop"] == 30) & (base["event"] == 0)).sum()))
r4 = run("horizon 30 = end of follow-up", lambda: est(horizons=[30.0]))
if r4:
    print({k: (round(v.psi, 4), v.support.label) for k, v in list(r4.items())[:4]})
