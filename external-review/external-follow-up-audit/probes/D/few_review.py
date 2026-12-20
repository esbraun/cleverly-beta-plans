"""Independent support check. No repeated sampling, study runner or private fit calls."""
import sys
import warnings
from pathlib import Path

sys.path.insert(0, str(Path(sys.argv[1]).resolve() / "src"))
import numpy as np
import pandas as pd
from scipy.special import expit
from sklearn.linear_model import LogisticRegression

from cleverly import (ATE, CausalStudy, CounterfactualMean, CrossFitting, Inference,
                      PointTreatment, Targeting, TMLEMethod, ModelSpec)
from cleverly.estimators import TMLE
from cleverly.learners import GLM


def draw(j):
    rng = np.random.default_rng(725129 + j)
    n = j * 10 if j else 1000
    w, x = rng.normal(size=(2, n))
    if j:
        cluster = np.repeat(np.arange(j), 10)
        u = rng.normal(size=j)[cluster]
        a = rng.binomial(1, expit(.3*w + .6*x))
        y = rng.binomial(1, expit(-.4 + .8*a + .5*w + .3*x + (8*a - 4)*u))
        return pd.DataFrame(dict(W1=w, W2=x, A=a, Y=y, cluster=cluster))
    z = rng.normal(size=n)
    a = rng.binomial(1, expit(.4*w - .3*x + .2*z))
    y = rng.binomial(1, expit(-.6 + .9*a + .7*w - .5*x + .4*z))
    return pd.DataFrame(dict(W1=w, W2=x, W3=z, A=a, Y=y))


def report(name, e):
    s = e.support
    print(name, e.name, s.label, s.row, s.evidence, "inference", e.inference,
          "df", e.reference_df, "psi", e.psi, "interval_scale", e.interval_scale,
          "ci", e.ci if e.supplies_inference else "withheld")
    if name == "one1":
        print("reason", s.reason, "limits", s.limits)


def compare(title, e, f):
    def values(t):
        return np.r_[t.psi, t.variance, t.influence_curve,
                     t.ci if t.supplies_inference else [np.nan, np.nan]]
    a, b = values(e), values(f)
    print(title, e.name, f.name, "expect max abs <=1e-12 if interchangeable",
          float(np.max(np.abs(a-b))), "same status, df, scale",
          (e.inference, e.reference_df, e.interval_scale) ==
          (f.inference, f.reference_df, f.interval_scale),
          "planted +.01 location detected", not np.allclose(
              a, b + .01 * (np.arange(b.size) == 0), atol=1e-12, rtol=0))


def check(j, mode):
    frame = draw(j)
    adj = ("W1", "W2") if j else ("W1", "W2", "W3")
    study = CausalStudy(frame, design=PointTreatment(
        outcome="Y", treatment="A", adjustment=adj, cluster="cluster" if j else None))
    split = CrossFitting(enabled=mode != "in_sample", n_folds=5 if j else 2,
                         targeting_scheme="fold" if mode == "fold_targeted" else "pooled",
                         fold_evaluation=mode in ("fold_targeted", "fold_evaluated"))
    bounds = "auto" if j else (.025, .975)
    def learners():
        return dict(outcome_learner=LogisticRegression(C=1e6, max_iter=1000 if j else 2000),
                    treatment_learner=GLM(family="binomial") if j else
                    LogisticRegression(C=1e6, max_iter=2000))

    def fit(question):
        method = TMLEMethod(models=ModelSpec(**learners()), cross_fitting=split,
                            targeting=Targeting(g_bounds=bounds, max_iter=100),
                            inference=Inference(simultaneous=False))
        return study.identify(question).estimate(method=method, random_state=0)

    print("mode", mode, "J", j, "n", len(frame))
    print("expect ATE control licensed on measured grid, single arm requires evidence",
          "below floor expect experimental" if j == 10 else "")
    one = {}
    for arm in (1, 0):
        e = next(iter(fit(CounterfactualMean(treatment=arm)).estimates.values()))
        report(f"one{arm}", e)
        one[arm] = e
    effect = fit(ATE())["ate"]
    report("ATE", effect)
    levels = fit(CounterfactualMean()).estimates
    for key, e in levels.items():
        report("both", e)
        for arm in (1, 0):
            if key in (f"ey{arm}", f"ey[{arm}]", f"ey[{arm}.0]"):
                compare("one vs both", one[arm], e)
    joint = TMLE(**learners(), cross_fit=split.enabled, n_folds=split.n_folds,
                 targeting_scheme=split.targeting_scheme, cv_evaluation=split.fold_evaluation,
                 estimands=("ey0", "ey1", "ate"), simultaneous=False, g_bounds=bounds,
                 max_iter=100, tol=1e-10, random_state=0, stratify_folds="none").fit(
                     frame, outcome="Y", treatment="A", covariates=list(adj),
                     **({"id": "cluster"} if j else {})).single()
    for arm in (1, 0):
        e = joint[f"ey{arm}"]
        report("joint", e)
        compare("one vs joint", one[arm], e)
    compare("ATE vs joint", effect, joint["ate"])


for j, mode in [(0, "fold_targeted"), (0, "fold_evaluated"), (20, "in_sample"),
                (20, "stacked"), (20, "fold_evaluated"), (10, "in_sample"), (10, "stacked")]:
    with warnings.catch_warnings(record=True) as seen:
        warnings.simplefilter("always")
        try:
            check(j, mode)
        except Exception as exc:
            import traceback
            traceback.print_exc(file=sys.stdout)
        print("warnings", sorted(set(str(w.message) for w in seen)))
