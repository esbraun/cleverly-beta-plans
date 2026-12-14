"""X170 p02: input edge cases, refusals, errors and warnings (C3, C4, T9).

$PY p02_edges.py OUTDIR
Each case fits a small law (n=600 unless stated) and records the outcome class and message
head, so the table can be read against the TR's "What is refused" table and the user guide.
"""
import json
import sys
import warnings

import numpy as np
import pandas as pd

from cleverly.survival import ContinuousSurvivalTMLE, CoxHazard, StratifiedNelsonAalen
from law import draw

out_dir = sys.argv[1]
B = ["x1", "x2"]
FIT = dict(time="time", event="event", treatment="A", baseline=B)
INS = dict(cross_fit=False, hazard_library=[CoxHazard("main")], censoring_library=[CoxHazard("main")])
rows = {}


def run(name, frame=None, horizons=(1.0, 2.0), fit=None, call=None, **kw):
    frame = draw(600, seed=3) if frame is None else frame
    kw.setdefault("random_state", 0)
    try:
        with warnings.catch_warnings(record=True) as w:
            warnings.simplefilter("always")
            m = ContinuousSurvivalTMLE(horizons, **kw)
            r = m.fit(frame, **(fit or FIT))
            extra = call(r) if call else None
        rows[name] = {
            "outcome": "ran",
            "warnings": sorted({f"{x.category.__name__}: {str(x.message)[:240]}" for x in w}),
            "extra": extra,
        }
    except Exception as exc:  # noqa: BLE001
        rows[name] = {"outcome": type(exc).__name__, "msg": str(exc)[:400]}


f = draw(600, seed=3)
# --- data edge cases
g = f.copy(); g.loc[0, "time"] = 0.0; run("time zero", g, **INS)
g = f.copy(); g.loc[0, "time"] = -1.0; run("time negative", g, **INS)
g = f.copy(); g.loc[0, "time"] = np.inf; run("time inf", g, **INS)
g = f.copy(); g.loc[0, "time"] = np.nan; run("time nan", g, **INS)
g = f.copy(); g.loc[0, "x1"] = np.nan; run("covariate nan", g, **INS)
g = f.copy(); g.loc[0, "event"] = -1; run("event negative", g, **INS)
g = f.copy(); g["event"] = g["event"].astype(float); g.loc[0, "event"] = 1.5; run("event fractional", g, **INS)
g = f.copy(); g.loc[0, "A"] = 2; run("treatment 3 levels", g, **INS)
g = f.copy(); g["A"] = 1; run("treatment constant", g, **INS)
g = f.copy(); g["A"] = np.where(g["A"] == 1, "drug", "placebo"); run("treatment strings", g, **INS)
g = f.copy(); g["A"] = g["A"].astype(bool); run("treatment bool", g, **INS)
g = f.copy(); g["x3"] = np.where(g["x1"] > 0, "hi", "lo"); run("string covariate", g, fit={**FIT, "baseline": B + ["x3"]}, **INS)
g = f.copy(); g["x3"] = 1.0; run("constant covariate", g, fit={**FIT, "baseline": B + ["x3"]}, **INS)
g = f.copy(); g["x3"] = g["x1"]; run("duplicate covariate", g, fit={**FIT, "baseline": B + ["x3"]}, **INS)
run("no baseline", f, fit={**FIT, "baseline": []}, **INS)
run("time col missing", f, fit={**FIT, "time": "nope"}, **INS)
g = f.copy(); g["event"] = 0; run("no events at all", g, **INS)
g = f.copy(); g.loc[g["event"] == 2, "event"] = 3; run("causes 1 and 3 (gap)", g, **INS)
g = f.copy(); g.loc[(g["A"] == 1) & (g["event"] == 2), "event"] = 0; run("cause 2 absent in arm 1", g, **INS)
g = f.copy(); g.loc[(g["A"] == 1) & (g["event"] > 0), "event"] = 0; run("no events in arm 1", g, **INS)
g = draw(600, seed=3, times_round=1); run("heavy ties (0.1 grid)", g, **INS)
g = draw(600, seed=3, times_round=1); run("heavy ties default libs", g)
g = draw(600, seed=3); g["time"] = np.minimum(g["time"], 2.0); g.loc[g["time"] == 2.0, "event"] = 0
run("admin censoring at last horizon", g, **INS)
run("admin censoring at last horizon default", g)
g2 = g.copy(); g2.loc[g2["time"] == 2.0, "event"] = 1
run("events tied at horizon (admin cut, events at 2)", g2, **INS)
# --- horizons
run("horizon before first event", f, horizons=(1e-6,), **INS)
run("horizon past follow-up", f, horizons=(1e6,), **INS)
run("horizon unsorted dupes", f, horizons=(2.0, 1.0, 1.0), **INS)
run("horizon equal to an observed time", f, horizons=(float(f["time"].iloc[5]),), **INS)
run("horizon zero", f, horizons=(0.0,), **INS)
run("restricted not in horizons", f, restricted_horizons=(1.5,), **INS)
run("rmst undeclared tau", f, call=lambda r: str(r.rmst("1", 1.5)), **INS)
run("curve at non-target", f, call=lambda r: str(r.curve(times=[1.5])), **INS)
run("curve survival scale 2 causes", f, call=lambda r: str(r.curve(scale="survival")), **INS)
run("ratio wrong pairing", f, call=lambda r: str(r.ratio("cif_regimen[1, 1 @ t=1]", "cif_regimen[0, 2 @ t=1]")), **INS)
# --- arms / causes declarations
run("causes declares unseen cause", f, causes={1: "a", 2: "b", 3: "c"}, **INS)
run("causes declares subset", f, causes={1: "a"}, **INS)
run("arms mapping", f, arms={"drug": 1, "placebo": 0}, reference="placebo", **INS)
run("arms bad value", f, arms={"drug": 5, "placebo": 0}, reference="placebo", **INS)
run("reference unknown", f, reference="zzz", **INS)
# --- settings
run("n_folds 1", f, n_folds=1)
run("n_folds > n", f, n_folds=1000)
run("learner_folds 1", f, learner_folds=1)
run("g_bounds 0.6", f, g_bounds=0.6, **INS)
run("g_bounds 0", f, g_bounds=0.0, **INS)
run("g_bounds -1", f, g_bounds=-1.0, **INS)
run("alpha 1.5", f, alpha=1.5, **INS)
run("alpha 0", f, alpha=0.0, **INS)
run("max_iter 0", f, max_iter=0, **INS)
run("max_iter 1", f, max_iter=1, **INS)
run("step_size 0", f, step_size=0.0, **INS)
run("step_size 5", f, step_size=5.0, **INS)
run("tol negative", f, tol=-1.0, **INS)
run("norm bogus", f, norm="bogus", **INS)
run("tilt bogus", f, tilt="bogus", **INS)
run("tilt factual", f, tilt="factual", **INS)
run("variance bogus", f, variance="bogus", **INS)
run("n_jobs 0", f, n_jobs=0, **INS)
run("threads_per_fit 0", f, threads_per_fit=0, **INS)
run("max_memory_bytes 0", f, max_memory_bytes=0, **INS)
run("max_memory_bytes tiny", f, max_memory_bytes=1000, **INS)
run("n_bootstrap 1", f, n_bootstrap=1, **INS)
run("bca no bootstrap", f, bootstrap_interval="bca", **INS)
run("random_state None twice equal?", f, random_state=None, **INS)
run("hazard_library empty", f, hazard_library=[], cross_fit=False)
run("mixed library", f, hazard_library=[CoxHazard("main"), StratifiedNelsonAalen()], cross_fit=False)
run("user treatment learner in sample", f, treatment_learner=__import__("sklearn.linear_model", fromlist=["x"]).LogisticRegression(), **INS)
run("simultaneous band", f, simultaneous=True, **INS)
run("multiplier_kind bogus", f, simultaneous=True, multiplier_kind="bogus", **INS)
run("band_scale bogus", f, simultaneous=True, band_scale="bogus", **INS)
# --- one cause, survival scale and rmst
f1 = draw(600, seed=3, causes=1)
run("one cause survival curve", f1, restricted_horizons=(2.0,), call=lambda r: r.curve(scale="survival")[["psi", "ci_lower", "ci_upper"]].round(4).values.tolist(), **INS)
# --- frames
import polars as pl  # noqa: E402
run("polars frame", pl.from_pandas(f), **INS)
g = f.copy(); g.index = np.arange(600) * 7 + 3; run("non-default index", g, **INS)
g = f.copy(); g["A"] = g["A"].astype("category"); run("treatment category dtype", g, **INS)
g = f.copy(); g["event"] = g["event"].astype("Int64"); run("event nullable Int64", g, **INS)
g = f.copy(); g["time"] = g["time"].astype(np.float32); run("time float32", g, **INS)
# --- tiny n
run("n=40", draw(40, seed=3), **INS)
run("n=40 default", draw(40, seed=3))
run("n=10", draw(10, seed=3), **INS)
print(json.dumps(rows, indent=1, default=str))
with open(f"{out_dir}/p02.json", "w") as fh:
    json.dump(rows, fh, indent=1, default=str)
