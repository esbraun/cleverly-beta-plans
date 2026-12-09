"""R10-R13, R17, C3/C4: input edge cases and refusals of rank_exposures, and plan parity.

Each case runs rank_exposures and rank_exposures_plan; prints the exception type and the first
120 characters, and whether the plan refuses the same way (C4 planned_fits parity).
"""

import warnings

import numpy as np
import pandas as pd
import polars as pl

from _common import exposures_frame, tmle
from cleverly import rank_exposures, rank_exposures_plan

warnings.simplefilter("ignore")
base = exposures_frame(n=400, m=3, seed=2, effects=[0.3, 0.0, 0.0])
before = base.copy(deep=True)
KW = dict(outcome="Y", candidates=("X0", "X1", "X2"), covariates=("W1", "W2"))


def run(label, frame=None, **kw):
    args = dict(KW); args.update(kw)
    args.setdefault("estimator", tmle(cross_fit=False))
    frame = base if frame is None else frame
    out = []
    for fn in (rank_exposures, rank_exposures_plan):
        a = dict(args)
        if fn is rank_exposures_plan:
            a.pop("keep_fits", None)
        try:
            r = fn(frame, **a)
            out.append("ok" if fn is rank_exposures_plan else f"ok rows={len(list(r))} support={getattr(r.adjustment_support, 'label', None)}")
        except Exception as e:  # noqa: BLE001
            out.append(f"{type(e).__name__}: {str(e)[:120]}")
    same = out[0].split(":")[0] == out[1].split(":")[0] or (out[0].startswith("ok") and out[1] == "ok")
    print(f"| {label} | {out[0]} | {out[1]} | {'parity' if same else 'DIFF'} |")


print("| case | rank_exposures | plan | parity |")
print("| --- | --- | --- | --- |")
run("baseline")
run("numpy array", frame=base.to_numpy())
run("polars", frame=pl.from_pandas(base))
run("candidate missing from frame", candidates=("X0", "NOPE"))
run("empty candidates", candidates=())
run("duplicate candidates", candidates=("X0", "X0"))
run("outcome as candidate", candidates=("X0", "Y"))
run("candidate also a covariate", covariates=("W1", "W2", "X1"))
run("candidates as str not tuple", candidates="X0")
f = base.copy(); f.loc[3, "X1"] = np.nan
run("NaN in candidate", frame=f)
f = base.copy(); f["C"] = np.random.default_rng(0).normal(size=len(f))
run("continuous candidate", frame=f, candidates=("X0", "C"))
f = base.copy(); f["K"] = np.arange(len(f)) % 25
run("25-level candidate", frame=f, candidates=("X0", "K"))
f = base.copy(); f["K"] = np.arange(len(f)) % 20
run("20-level candidate", frame=f, candidates=("X0", "K"))
f = base.copy(); f["Z"] = 1
run("constant candidate", frame=f, candidates=("X0", "Z"))
f = base.copy(); f["T"] = np.where(f.X1 == 1, "yes", "no")
run("string candidate", frame=f, candidates=("X0", "T"))
f = base.copy(); f["B"] = f.X1.astype(bool)
run("bool candidate", frame=f, candidates=("X0", "B"))
f = base.copy(); f["D"] = f.X1
run("duplicate column under two names (max_t)", frame=f, candidates=("X1", "D"), adjust_for_other_candidates=False)
run("same, bh", frame=f, candidates=("X1", "D"), adjust_for_other_candidates=False, adjustment="bh")
run("same, adjust_for_other_candidates=True", frame=f, candidates=("X1", "D"))
run("no covariates, adjust others", covariates=())
run("no covariates, single candidate", covariates=(), candidates=("X0",))
run("multiplier_draws=999", multiplier_draws=999)
run("multiplier_draws=1000.0", multiplier_draws=1000.0)
run("multiplier_draws=True", multiplier_draws=True)
run("multiplier_seed=-1", multiplier_seed=-1)
run("adjustment='holm'", adjustment="holm")
f = base.copy(); f["w"] = 1.0
run("weights_estimated=True max_t", frame=f, weights="w", weights_estimated=True)
run("weights_estimated=True bh", frame=f, weights="w", weights_estimated=True, adjustment="bh")
f = base.copy(); f["cid"] = np.arange(len(f)) % 30
run("30 clusters max_t", frame=f, id="cid")
run("30 clusters bh", frame=f, id="cid", adjustment="bh")
run("estimand='rr' continuous outcome", estimand="rr")
run("estimand='att'", estimand="att")
run("protocol='x'", protocol="x")
f = base.copy(); f.index = f.index[::-1] * 7
run("non-default index", frame=f)
f = base.copy(); f.columns = [str(c) for c in f.columns]; f = f.rename(columns={"X0": "x 0 é"})
run("unicode/space name", frame=f, candidates=("x 0 é", "X1"))
run("single candidate max_t", candidates=("X0",))
f = base.iloc[:20].copy()
run("n=20", frame=f)
print("R17 frame unchanged:", base.equals(before))
