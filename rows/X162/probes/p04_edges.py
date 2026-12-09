"""X162 p04: input edge cases (C3) and refusals (C4), with planned_fits against counted fits.

Run from the cleverly-tmle root: ``python -I <plans>/rows/X162/probes/p04_edges.py``.
Each line prints fit / refused (class, reason, message head, whether a learner had run) and the
innermost cleverly frame for a non-cleverly exception.
"""

from __future__ import annotations

import sys
import traceback
import warnings

import numpy as np
import pandas as pd
from scipy.special import expit
from sklearn.base import BaseEstimator, ClassifierMixin, RegressorMixin, clone
from sklearn.linear_model import LinearRegression, LogisticRegression

import cleverly
from cleverly import (CausalStudy, CrossFitting, IncrementalMediation, InterventionalMediation,
                      MediatedTreatment, ModelSpec, NaturalMediation, Runtime, Targeting,
                      TMLEMethod, Inference)
from cleverly.exceptions import CleverlyError
from cleverly.interventions import Incremental

CALLS = {"fit": 0}


class CountC(ClassifierMixin, BaseEstimator):
    def __init__(self, C: float = 1.0):
        self.C = C

    def fit(self, X, y, sample_weight=None):
        CALLS["fit"] += 1
        self.m_ = LogisticRegression(C=self.C, max_iter=2000).fit(X, y, sample_weight=sample_weight)
        self.classes_ = self.m_.classes_
        return self

    def predict_proba(self, X):
        return self.m_.predict_proba(X)

    def predict(self, X):
        return self.m_.predict(X)


class CountR(RegressorMixin, BaseEstimator):
    def fit(self, X, y, sample_weight=None):
        CALLS["fit"] += 1
        self.m_ = LinearRegression().fit(X, y, sample_weight=sample_weight)
        return self

    def predict(self, X):
        return self.m_.predict(X)


def frame(n=600, seed=2, treated_share=None, sep=0.0):
    rng = np.random.default_rng(seed)
    w1, w2 = rng.normal(size=n), rng.normal(size=n)
    if treated_share is not None:
        a = (rng.uniform(size=n) < treated_share).astype(int)
    else:
        a = rng.binomial(1, expit(0.4 * w1 - 0.3 * w2 + sep * w1))
    z = rng.binomial(1, expit(-0.4 + a + 0.5 * w1))
    m = 0.5 * a + 0.6 * z + 0.3 * w1 + rng.normal(size=n)
    y = rng.binomial(1, expit(-0.8 + 0.5 * a + 0.4 * z + 0.5 * m + 0.3 * w2))
    return pd.DataFrame({"W1": w1, "W2": w2, "A": a, "Z": z, "M": m, "Y": y})


def L(**kw):
    out = dict(outcome_learner=CountC(), treatment_learner=CountC(), intermediate_learner=CountC(),
               pseudo_learner=CountR(), random_state=0)
    out.update(kw)
    return out


def D(**kw):
    base = dict(outcome="Y", treatment="A", mediators=("M",), adjustment=("W1", "W2"),
                intermediate_confounder="Z")
    base.update(kw)
    return MediatedTreatment(**base)


def where(exc):
    tb = traceback.extract_tb(exc.__traceback__)
    return next((f"{fr.filename.split('src/')[-1]}:{fr.lineno}" for fr in reversed(tb)
                 if "cleverly" in fr.filename), "?")


def run(tag, f, d=None, estimand=None, plan=True, **kw):
    CALLS["fit"] = 0
    est = estimand or InterventionalMediation()
    try:
        effect = CausalStudy(f, design=d or D()).identify(est)
    except Exception as exc:
        kind = "REFUSE" if isinstance(exc, CleverlyError) else "CRASH "
        print(f"{kind} {tag} [build]: {type(exc).__name__}: {str(exc)[:200]} @{where(exc)}")
        return
    planned = None
    if plan:
        try:
            planned = effect.planned_fits(**L(**kw))
            planned = getattr(planned, "total", planned)
        except Exception as exc:
            planned = f"refused {type(exc).__name__}"
    CALLS["fit"] = 0
    try:
        r = effect.estimate(**L(**kw))
        vals = {k: v.psi for k, v in r.items()}
        bad = [k for k, v in vals.items() if not np.isfinite(v)]
        labs = sorted({v.support.label for v in r.values()})
        print(f"FIT    {tag}: fits={CALLS['fit']} planned={planned} labels={labs} "
              f"ide={vals.get('ide', next(iter(vals.values()))):.4f} nonfinite={bad} "
              f"warnings={[w.category.__name__ for w in getattr(r, 'fit_warnings', ())]}")
    except Exception as exc:
        kind = "REFUSE" if isinstance(exc, CleverlyError) else "CRASH "
        reason = getattr(exc, "reason", None)
        print(f"{kind} {tag}: {type(exc).__name__}({reason}) after {CALLS['fit']} fits, "
              f"planned={planned}: {str(exc)[:260]} @{where(exc)}")


def main() -> None:
    warnings.simplefilter("ignore")
    f = frame()
    run("baseline", f)
    run("baseline in-sample", f, cross_fit=False)
    run("baseline 5 folds", f, n_folds=5)
    run("natural no Z", f.drop(columns="Z"), D(intermediate_confounder=None), NaturalMediation())
    run("incremental", f, estimand=IncrementalMediation([Incremental(2.0)]))
    run("incremental two deltas", f,
        estimand=IncrementalMediation([Incremental(2.0), Incremental(0.5)]))
    run("incremental no Z", f.drop(columns="Z"), D(intermediate_confounder=None),
        IncrementalMediation([Incremental(2.0)]))
    print("-- sizes and positivity")
    run("n=8 < 10 folds", frame(n=8))
    run("n=30", frame(n=30))
    run("1% treated n=2000", frame(n=2000, treated_share=0.01))
    run("near separation (sep=8)", frame(n=1000, sep=8.0))
    g = f.copy()
    g["M"] = g["A"] * 3.0 + np.random.default_rng(0).normal(scale=0.01, size=len(g))
    run("mediator determines A", g)
    run("constant mediator", f.assign(M=1.0))
    run("constant Z", f.assign(Z=1))
    run("Z with 3 values", f.assign(Z=np.arange(len(f)) % 3))
    run("all-zero outcome", f.assign(Y=0))
    run("p > n", pd.concat([frame(n=60), pd.DataFrame(np.random.default_rng(0).normal(
        size=(60, 80)), columns=[f"X{i}" for i in range(80)])], axis=1),
        D(adjustment=("W1", "W2", *[f"X{i}" for i in range(80)])))
    print("-- missing values")
    for col in ("W1", "A", "Z", "M", "Y"):
        g = f.copy().astype({col: float})
        g.loc[3, col] = np.nan
        run(f"NaN in {col}", g)
    g = f.copy()
    g.loc[3, "M"] = np.inf
    run("inf in M", g)
    g = f.astype({"M": "Float64"})
    g.loc[3, "M"] = pd.NA
    run("pd.NA in M", g)
    print("-- categoricals")
    rng = np.random.default_rng(1)
    g = f.assign(C=pd.Categorical(rng.integers(0, 1000, len(f)).astype(str)))
    run("1000-level covariate", g, D(adjustment=("W1", "W2", "C")))
    g = f.assign(MC=pd.Categorical(rng.integers(0, 5, len(f)).astype(str)))
    run("5-level categorical mediator", g, D(mediators=("M", "MC")))
    lev = np.where(np.arange(len(f)) == 0, "rare", "common")
    run("category seen once", f.assign(C=lev), D(adjustment=("W1", "W2", "C")))
    print("-- continuous outcome")
    fc = f.assign(Y=expit(np.random.default_rng(4).normal(size=len(f)) + f["A"]))
    run("continuous no q_bounds", fc, outcome_learner=CountR())
    run("continuous q_bounds", fc, outcome_learner=CountR(), q_bounds=(0.0, 1.0))
    run("continuous at bounds", fc, outcome_learner=CountR(),
        q_bounds=(float(fc.Y.min()), float(fc.Y.max())))
    run("continuous outside bounds", fc, outcome_learner=CountR(), q_bounds=(0.2, 0.8))
    run("continuous classifier outcome", fc, outcome_learner=CountC(), q_bounds=(0.0, 1.0))
    run("continuous ratio", fc, estimand=InterventionalMediation(scale="ratio"),
        outcome_learner=CountR(), q_bounds=(0.0, 1.0))
    run("constant continuous outcome", fc.assign(Y=0.5), outcome_learner=CountR(),
        q_bounds=(0.0, 1.0))
    run("binary with q_bounds", f, q_bounds=(0.0, 1.0))
    print("-- declarations")
    for role in ("weights", "cluster", "missingness", "strata"):
        try:
            D(**{role: "W1"})
            print(f"FIT?   declaration {role}= accepted")
        except Exception as exc:
            print(f"REFUSE declaration {role}=: {type(exc).__name__}: {str(exc)[:140]}")
    try:
        D(mediators=("M", "W1"))
    except Exception as exc:
        print(f"REFUSE overlapping roles: {type(exc).__name__}: {str(exc)[:120]}")
    run("no adjustment, randomized=False", f, D(adjustment=()))
    run("no adjustment, randomized=True", f, D(adjustment=(), randomized=True))
    try:
        InterventionalMediation(treated=1, control=1)
    except Exception as exc:
        print(f"REFUSE treated == control: {type(exc).__name__}: {str(exc)[:120]}")
    run("treated not a level", f, estimand=InterventionalMediation(treated=5, control=0))
    f3 = f.assign(A=np.arange(len(f)) % 3)
    run("incremental 3 arms", f3, estimand=IncrementalMediation([Incremental(2.0)]))
    try:
        IncrementalMediation([Incremental(2.0), Incremental(2.0)])
    except Exception as exc:
        print(f"REFUSE duplicate interventions: {type(exc).__name__}: {str(exc)[:120]}")
    print("-- method fields")
    effect = CausalStudy(f, design=D()).identify(InterventionalMediation())
    methods = {
        "n_bootstrap=20": TMLEMethod(inference=Inference(n_bootstrap=20)),
        "keep_learners": TMLEMethod(runtime=Runtime(keep_learners=True)),
        "n_jobs=2": TMLEMethod(runtime=Runtime(n_jobs=2)),
        "max_memory_bytes": TMLEMethod(runtime=Runtime(max_memory_bytes=10**9)),
        "repeats=2": TMLEMethod(cross_fitting=CrossFitting(repeats=2)),
        "fluctuation=linear": TMLEMethod(targeting=Targeting(fluctuation="linear")),
        "max_iter=50": TMLEMethod(targeting=Targeting(max_iter=50)),
        "censoring_learner": TMLEMethod(models=ModelSpec(censoring_learner=LogisticRegression())),
        "simultaneous": TMLEMethod(inference=Inference(simultaneous=True)),
    }
    for tag, m in methods.items():
        CALLS["fit"] = 0
        try:
            plan_err = None
            try:
                effect.planned_fits(method=m)
            except Exception as exc:
                plan_err = type(exc).__name__
            effect.estimate(method=m)
            print(f"FIT    method {tag} (plan: {plan_err})")
        except Exception as exc:
            print(f"REFUSE method {tag}: {type(exc).__name__}({getattr(exc, 'reason', None)}) "
                  f"after {CALLS['fit']} fits (plan: {plan_err}): {str(exc)[:200]}")
    print("available_methods:")
    print(effect.available_methods().to_string() if hasattr(effect.available_methods(), "to_string")
          else effect.available_methods())
    fc_effect = CausalStudy(fc, design=D()).identify(InterventionalMediation())
    am = fc_effect.available_methods()
    print("continuous available:", am.to_string() if hasattr(am, "to_string") else am)


if __name__ == "__main__":
    sys.exit(main())
