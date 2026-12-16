"""X182 p16: minimal public-API triggers for refusal-table rows that no record, src site, test capture
or message text ties to code. One composition per row (the first buildable one); each case names the
page line. Run from a cleverly-tmle checkout: .venv/bin/python <this> <out.csv>
"""
from __future__ import annotations
import csv, sys, warnings
import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression, LogisticRegression
import cleverly as cl
from cleverly.datasets import make_binary_outcome

warnings.simplefilter("ignore")
import sys; sys.path.insert(0, ".")
from tests.conftest import linear_in_sample as LIS
from cleverly.estimators import TMLE
LR = lambda: LogisticRegression(max_iter=500)
b, _ = make_binary_outcome(n=600, seed=1)
D = dict(outcome="Y", treatment="A", adjustment=("W1", "W2", "W3"))
s = cl.CausalStudy(b, design=cl.PointTreatment(**D))
ate = s.identify(cl.ATE(reference=0))
L = dict(outcome_learner=LR(), treatment_learner=LR(), random_state=1)
def M(**kw):  # TMLEMethod with nested settings
    return cl.TMLEMethod(**kw)
_fit = {}
def fit():
    if "f" not in _fit: _fit["f"] = ate.estimate(**L)
    return _fit["f"]

CASES = [
    # line, stated code(s), trigger
    (167, "invalid_declaration", lambda: ate.estimate(M(cross_fitting=cl.CrossFitting(split_plan=cl.SplitPlan.draw(b, n_folds=5, seed=1) if hasattr(cl.SplitPlan, "draw") else None)), **L).validate(tests=("bootstrap_stability",))),
    (205, "invalid_declaration", lambda: fit().diagnostics.corrections()),
    (209, "implementation_gap", lambda: ate.estimate(M(cross_fitting=cl.CrossFitting(fold_evaluation=True)), **L).retarget(cl.RiskRatio()) if False else None),
    (281, "implementation_gap", lambda: ate.estimate(cl.AdaptiveIPTWMethod(cross_fitting=cl.CrossFitting(targeting_scheme="fold")), **L)),
    (282, "implementation_gap", lambda: ate.estimate(cl.AdaptiveIPTWMethod(cross_fitting=cl.CrossFitting(fold_evaluation=True)), **L)),
    (283, "inference_gap", lambda: ate.estimate(cl.AdaptiveIPTWMethod(inference=cl.Inference(n_bootstrap=10)), **L)),
    (279, "api_redirection", lambda: s.identify(cl.ATT(reference=0)).estimate("adaptive_iptw", **L)),
    (299, "api_redirection", lambda: ate.estimate("adaptive_iptw", **L).sensitivity.omitted_confounding()),
    (300, "api_redirection", lambda: ate.estimate("adaptive_iptw", **L).sensitivity.missingness()),
    (517, "invalid_declaration", lambda: cl.CrossFitting(repeats=0)),
    (522, "invalid_declaration", lambda: cl.TMLEMethod(cross_fitting=cl.CrossFitting(enabled=False, repeats=3))),
    (523, "invalid_declaration", lambda: cl.CrossFitting(n_folds=1)),
    (524, "implementation_gap", lambda: ate.estimate(M(cross_fitting=cl.CrossFitting(stratify_by="treatment")), **L)),
    (521, "invalid_declaration", lambda: cl.TMLEMethod(cross_fitting=cl.CrossFitting(split_plan=object()), inference=cl.Inference(n_bootstrap=5))),
    (518, "invalid_declaration", lambda: cl.CrossFitting(split_plan=object())),
    (172, "invalid_declaration", lambda: cl.ReplicateDesign(columns=("r1", "r2"), type="JK2")),
    (175, "invalid_declaration", lambda: cl.ReplicateDesign(columns=("r1", "r2"), type="JKn")),
    (176, "invalid_declaration", lambda: cl.TMLEMethod(inference=cl.Inference(n_bootstrap=10, replicate_variance="refit"))),
    (822, "invalid_declaration", lambda: ate.estimate(**L, tilt="factual")),
    (813, "invalid_declaration", lambda: ate.estimate(M(runtime=cl.Runtime(max_memory_bytes=10**9)), **L)),
    (817, "inference_gap", lambda: cl.SDRMethod(inference=cl.Inference(cluster_variance="jackknife"))),
    (837, "implementation_gap", lambda: cl.rank_exposures(b, outcome="Y", candidates=("A","W3"), covariates=("W1","W2"), estimator=TMLE(**LIS(keep_learners=True)))),
    (1205, "invalid_declaration", lambda: __import__("cleverly.data.weighting",fromlist=["x"]).resolve_weight_kind("frequency", 10)),
    (1207, "invalid_declaration", lambda: TMLE(**LIS(estimands=("ey1",))).fit(b.assign(A=np.arange(len(b)) % 5), outcome="Y", treatment="A")),
    (148, "implementation_gap", lambda: cl.CrossFitting(stratify_by="blocked_temporal")),
    (1191, "invalid_declaration", lambda: None),
]

def run(fn):
    try:
        out = fn()
        return "no refusal", type(out).__name__
    except cl.CleverlyError as e:
        r = getattr(e, "refusal", None)
        return (r.reason.value if r is not None else "uncoded:" + type(e).__name__), str(e)[:220]
    except Exception as e:
        return "other:" + type(e).__name__, str(e)[:220]

if __name__ == "__main__":
    w = csv.writer(open(sys.argv[1], "w", newline=""))
    w.writerow(["line", "stated", "got", "status", "message"])
    for line, stated, fn in CASES:
        got, msg = run(fn)
        st = "pass" if got in stated.split(";") else "check"
        w.writerow([line, stated, got, st, msg]); print(line, stated, got, st, msg[:150])
