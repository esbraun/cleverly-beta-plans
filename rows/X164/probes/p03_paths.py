"""X164 p03: path agreement, determinism, invariances and the repeated reduction (exact checks).

Run from the cleverly-tmle root.  Law: ``make_longitudinal_repeated`` (3 nodes) and the
five-node law ``_law5``.  Deterministic GLM learners; every check prints its max abs gap.
"""
from __future__ import annotations

import pickle
import sys
import tempfile
import warnings

import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression, LogisticRegression

sys.path.insert(0, __file__.rsplit("/", 1)[0])
import _law5  # noqa: E402

import cleverly  # noqa: E402
from cleverly import Repeated  # noqa: E402
from cleverly.datasets import make_longitudinal_repeated  # noqa: E402
from cleverly.longitudinal import SDR  # noqa: E402

warnings.simplefilter("ignore")
Y = Repeated(["Y1", "Y2", "Y3"])
ROLES = dict(treatment=["A1", "A2", "A3"], baseline=["W"], time_varying=[[], ["L2"], ["L3"]],
             censoring=["C1", "C2", "C3"])
REG = {"always": 1, "never": 0}


def learners():
    return dict(outcome_learner=LogisticRegression(max_iter=1000), pseudo_learner=LinearRegression(),
                treatment_learner=LogisticRegression(max_iter=1000),
                censoring_learner=LogisticRegression(max_iter=1000))


def est(result):
    return pd.Series({k: v.psi for k, v in result.estimates.items()})


def ses(result):
    return pd.Series({k: v.std_error for k, v in result.estimates.items()})


def gap(a, b):
    a, b = est(a), est(b)
    assert set(a.index) == set(b.index), (set(a.index) ^ set(b.index))
    return float((a - b[a.index]).abs().max())


def sgap(a, b):
    a, b = ses(a), ses(b)
    return float((a - b[a.index]).abs().max())


def report(name, value, tol=1e-10):
    print(f"{name:70s} {value:.3e} {'ok' if value <= tol else 'GAP'}")


frame, truth = make_longitudinal_repeated(n=1500, seed=7)
before = frame.copy(deep=True)

for n_folds in (1, 5):
    base = SDR(REG, reference="never", n_folds=n_folds, random_state=3, **learners()).fit(frame, outcome=Y, **ROLES)
    print(f"--- n_folds={n_folds}")
    report("frame unchanged (max diff)", float(np.nanmax(np.abs(frame.to_numpy(float) - before.to_numpy(float)))), 0)
    again = SDR(REG, reference="never", n_folds=n_folds, random_state=3, **learners()).fit(frame, outcome=Y, **ROLES)
    report("same seed repeats", gap(base, again), 0)
    report("n_jobs=4 vs 1", gap(base, SDR(REG, reference="never", n_folds=n_folds, random_state=3, n_jobs=4, **learners()).fit(frame, outcome=Y, **ROLES)), 0)
    kept = SDR(REG, reference="never", n_folds=n_folds, random_state=3, keep_learners=True, **learners()).fit(frame, outcome=Y, **ROLES)
    report("keep_learners=True vs False", gap(base, kept), 0)
    report("keep_learners=True vs False (SE)", sgap(base, kept), 0)
    # Study API.
    study = cleverly.CausalStudy(frame, design=cleverly.LongitudinalTreatment(outcome=Y, **{k: tuple(map(tuple, v)) if k == "time_varying" else tuple(v) for k, v in ROLES.items()}))
    via = study.estimate(cleverly.RegimeContrast(REG, reference="never"), method="sdr",
                         cross_fit=n_folds > 1, **({"n_folds": n_folds} if n_folds > 1 else {}), random_state=3, **learners())
    sub = {k: v for k, v in est(base).items() if k.startswith("ate")}
    vv = est(via)
    common = [k for k in sub if k in vv.index]
    print("  study keys:", sorted(vv.index)[:3], "...", len(vv), "; direct ate keys:", len(sub), "common", len(common))
    if common:
        report("study API vs direct SDR (ate keys)", float(max(abs(vv[k] - sub[k]) for k in common)), 1e-10)
    # save / load
    with tempfile.TemporaryDirectory() as d:
        try:
            base.save(f"{d}/r.cleverly")
            back = cleverly.load(f"{d}/r.cleverly")
            report("save/load round trip", gap(base, back), 0)
        except Exception as exc:  # noqa: BLE001
            print("save/load raised", type(exc).__name__, str(exc)[:200])
    # Row permutation with in-sample deterministic learners.
    if n_folds == 1:
        perm = frame.sample(frac=1.0, random_state=0)
        report("row order permuted", gap(base, SDR(REG, reference="never", n_folds=1, random_state=3, **learners()).fit(perm, outcome=Y, **ROLES)), 1e-9)
        idx = frame.copy(); idx.index = idx.index * 7 + 1000
        report("non-default index", gap(base, SDR(REG, reference="never", n_folds=1, random_state=3, **learners()).fit(idx, outcome=Y, **ROLES)), 1e-12)
        cols = frame[list(frame.columns[::-1])]
        report("column order reversed", gap(base, SDR(REG, reference="never", n_folds=1, random_state=3, **learners()).fit(cols, outcome=Y, **ROLES)), 1e-9)
        f32 = frame.astype({c: "float32" for c in frame.columns if frame[c].dtype.kind == "f"})
        print("  float32 gap:", f"{gap(base, SDR(REG, reference='never', n_folds=1, random_state=3, **learners()).fit(f32, outcome=Y, **ROLES)):.3e}")
        # horizons subset
        sub13 = SDR(REG, reference="never", n_folds=1, horizons=[1, 3], random_state=3, **learners()).fit(frame, outcome=Y, **ROLES)
        e13, eb = est(sub13), est(base)
        report("horizons=[1,3] agrees with full fit on its keys", float(max(abs(e13[k] - eb[k]) for k in e13.index)), 1e-12)
        print("  horizons=[1,3] keys:", sorted(e13.index))
        # Arm relabel symmetry: swap reference
        sw = SDR(REG, reference="always", n_folds=1, random_state=3, **learners()).fit(frame, outcome=Y, **ROLES)
        a = est(base); b = est(sw)
        pairs = [(k, k.replace("always vs never", "never vs always")) for k in a.index if "always vs never" in k]
        report("ate(a,b) = -ate(b,a)", float(max(abs(a[k] + b[j]) for k, j in pairs)), 1e-12)
        # Reduction at horizon 2: end-of-study SDR on the truncated panel with Y1 as a covariate
        tr = SDR(REG, reference="never", n_folds=1, random_state=3, **learners()).fit(
            frame, outcome="Y2", treatment=["A1", "A2"], baseline=["W"], time_varying=[[], ["Y1", "L2"]], censoring=["C1", "C2"])
        et = est(tr)
        report("reduction: h=2 equals truncated end-of-study fit (always)", abs(et["ey_regimen[always]"] - est(base)["ey_regimen[always @ t=2]"]), 1e-10)
    # repeats: each draw equals a repeats=1 fit at its seed
    if n_folds == 5:
        rr = SDR(REG, reference="never", n_folds=5, repeats=3, random_state=3, **learners()).fit(frame, outcome=Y, **ROLES)
        for draw in rr.repeats:
            single = SDR(REG, reference="never", n_folds=5, random_state=draw.seed, **learners()).fit(frame, outcome=Y, **ROLES)
            g = max(abs(draw.estimates[k].psi - single.estimates[k].psi) for k in draw.estimates)
            report(f"repeats draw seed={draw.seed} equals repeats=1 fit", g, 1e-12)
        med = est(rr)
        draws = pd.DataFrame([{k: v.psi for k, v in d.estimates.items()} for d in rr.repeats])
        report("repeats estimate equals median of draws", float((med - draws.median()[med.index]).abs().max()), 1e-12)
