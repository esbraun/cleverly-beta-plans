"""X155 p10: support labels of riesz_tmle against RZ01-RZ05 and the TR's dictionary-kind table (C5).

Low-dimensional law (two continuous, one binary covariate) so the default direct dictionary fits.
Prints estimand, support, inference and the first 140 characters of the label reason.
  $PY rows/X155/probes/p10_labels.py
"""
import warnings

import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression, LogisticRegression

from cleverly import ATE, CausalStudy, CounterfactualMean, PointTreatment, RiskRatio
from cleverly.bases import BSpline, Cosine, Indicators, Linear, Sieve, Tensor
from cleverly.riesz import AnalyticRepresenter, DirectRiesz

warnings.simplefilter("ignore")
rng = np.random.default_rng(3)
n = 1200
w1, w2 = rng.uniform(-1, 1, n), rng.uniform(-1, 1, n)
z = rng.binomial(1, 0.5, n).astype(float)
a = rng.binomial(1, 1 / (1 + np.exp(-(0.8 * w1 - 0.5 * w2 + 0.4 * z))))
y = rng.binomial(1, 1 / (1 + np.exp(-(-0.2 + 0.8 * a + w1 * w2 + 0.3 * z))))
cl = np.repeat(np.arange(n // 20), 20)
frame = pd.DataFrame({"Y": y, "A": a, "W1": w1, "W2": w2, "Z": z, "cl": cl, "wt": rng.uniform(0.5, 2, n)})
LOG = LogisticRegression(max_iter=1000)


def row(name, design=None, estimand=None, **kw):
    d = {"outcome": "Y", "treatment": "A", "adjustment": ("W1", "W2", "Z")} | (design or {})
    eff = CausalStudy(frame, design=PointTreatment(**d)).identify(estimand or ATE())
    try:
        f = eff.estimate("riesz_tmle", outcome_learner=LOG, random_state=0, **kw).to_frame()
        for _, r in f.iterrows():
            print(f"{name:34s} {r['estimand']:6s} {r['support']:13s} {str(r.get('inference')):28s} {str(r.get('support_reason', r.get('reason', '')))[:140]}")
    except Exception as exc:  # noqa: BLE001
        print(f"{name:34s} {type(exc).__name__}: {str(exc)[:160]}")


def tmle_row(name, design=None, estimand=None, **kw):
    d = {"outcome": "Y", "treatment": "A", "adjustment": ("W1", "W2", "Z")} | (design or {})
    eff = CausalStudy(frame, design=PointTreatment(**d)).identify(estimand or ATE())
    f = eff.estimate("tmle", outcome_learner=LOG, treatment_learner=LOG, random_state=0, **kw).to_frame()
    for _, r in f.iterrows():
        print(f"{'  tmle ' + name:34s} {r['estimand']:6s} {r['support']:13s} {str(r.get('inference')):28s}")


cos = {c: Cosine([c], 3, domains={c: (-1.0, 1.0)}) for c in ("W1", "W2")}
grow = lambda m: max(3, int(m ** 0.2))  # noqa: E731
row("direct default")
row("direct default RR", estimand=RiskRatio())
row("direct appendix", representer=DirectRiesz(tuning="appendix"))
row("direct fixed penalty", representer=DirectRiesz(penalty=0.5))
row("direct user sieve (kind sieve)", representer=DirectRiesz(dictionary=Sieve(Tensor(Tensor(cos["W1"], cos["W2"]), Indicators("Z", (0.0, 1.0))), grow)))
row("direct user bspline sieve", representer=DirectRiesz(dictionary=Sieve(Tensor(Tensor(BSpline(["W1"], 2, domains={"W1": (-1.0, 1.0)}), BSpline(["W2"], 2, domains={"W2": (-1.0, 1.0)})), Indicators("Z", (0.0, 1.0))), grow)))
row("direct fixed basis", representer=DirectRiesz(dictionary=Linear(["W1", "W2", "Z"])))
row("direct weights", design={"weights": "wt"})
row("direct clusters (60)", design={"cluster": "cl"})
row("direct repeats=2", repeats=2)
row("direct submodel weighted", submodel="weighted")
row("direct fluctuation linear", fluctuation="linear")
row("direct n_folds=2", n_folds=2)
row("direct max_iter=1", max_iter=1)
row("analytic covariate", representer=AnalyticRepresenter(), treatment_learner=LOG)
tmle_row("covariate")
row("analytic weights", design={"weights": "wt"}, representer=AnalyticRepresenter(), treatment_learner=LOG)
tmle_row("weights", design={"weights": "wt"})
row("analytic clusters", design={"cluster": "cl"}, representer=AnalyticRepresenter(), treatment_learner=LOG)
tmle_row("clusters", design={"cluster": "cl"})
row("analytic weighted submodel", representer=AnalyticRepresenter(), treatment_learner=LOG, submodel="weighted")
tmle_row("target_weights", target_weights=True)
row("analytic in-sample", representer=AnalyticRepresenter(), treatment_learner=LOG, cross_fit=False)
tmle_row("in-sample", cross_fit=False)
