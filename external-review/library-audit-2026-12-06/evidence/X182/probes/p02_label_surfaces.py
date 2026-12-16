"""X182 probe 2: every surface that shows the support label agrees with estimate.support.

reading-output.md "Where the label appears": repr marker, summary support column and note only
when experimental, to_dict/to_frame support (+ reason/evidence when experimental, limits when
any), save/load keeps every label. Derived estimates: supported only when the row lists
`derived` and every input is supported.
Run: PYTHONPATH=. .venv/bin/python <this file>
"""
from __future__ import annotations
import warnings, tempfile, os
import numpy as np
from sklearn.linear_model import LinearRegression, LogisticRegression
from sklearn.ensemble import HistGradientBoostingClassifier
import cleverly
from cleverly import ATE, RiskRatio, OddsRatio, CounterfactualMean, CausalStudy, PointTreatment
from cleverly.datasets import make_linear_ate, make_binary_outcome

warnings.simplefilter("ignore")
problems = []
def check(name, res):
    fr = res.to_frame()
    summ = str(res.summary())
    any_exp = False
    for i, key in enumerate(res.estimates):
        est = res[key]
        sup = est.support
        exp = sup.label == "experimental"
        any_exp |= exp
        r = repr(est)
        if ("[experimental]" in r) != exp:
            problems.append((name, key, "repr marker", sup.label, r[:120]))
        d = est.to_dict()
        if d.get("support") != sup.label:
            problems.append((name, key, "to_dict support", d.get("support"), sup.label))
        if exp and not d.get("support_reason"):
            problems.append((name, key, "to_dict lacks support_reason", list(d)))
        if sup.limits and not d.get("support_limits"):
            problems.append((name, key, "to_dict lacks support_limits", sup.limits))
        row = fr[fr.iloc[:, 0] == key] if fr.shape[1] else fr
        print(f"{name:22s} {key:22s} {sup.label:12s} row={sup.row} ev={sup.evidence} limits={len(sup.limits)}")
        if exp:
            print("    reason:", sup.reason[:200])
    if ("support" in summ) != any_exp:
        problems.append((name, "summary support column/note", any_exp))
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, "r.cleverly")
        try:
            res.save(p)
            back = cleverly.load(p)
            for key in res.estimates:
                if back[key].support != res[key].support:
                    problems.append((name, key, "save/load changed support", res[key].support, back[key].support))
        except Exception as e:
            problems.append((name, "save/load error", type(e).__name__, str(e)[:200]))

lin, _ = make_linear_ate(n=1500, seed=3)
s1 = CausalStudy(lin, design=PointTreatment(outcome="Y", treatment="A", adjustment=("W1", "W2", "W3", "W4")))
glm = dict(outcome_learner=LinearRegression(), treatment_learner=LogisticRegression(C=np.inf, max_iter=1000))
check("cont_glm_insample", s1.identify(ATE(reference=0)).estimate(**glm, cross_fit=False, random_state=1))

b, _ = make_binary_outcome(n=1500, seed=11)
s2 = CausalStudy(b, design=PointTreatment(outcome="Y", treatment="A", adjustment=("W1", "W2", "W3")))
bglm = dict(outcome_learner=LogisticRegression(C=np.inf, max_iter=1000), treatment_learner=LogisticRegression(C=np.inf, max_iter=1000))
bhgb = dict(outcome_learner=HistGradientBoostingClassifier(max_iter=30, random_state=0), treatment_learner=LogisticRegression(max_iter=1000))
for est_name, est in (("ate", ATE(reference=0)), ("rr", RiskRatio(reference=0)), ("or", OddsRatio(reference=0))):
    check(f"bin_glm_cf_{est_name}", s2.identify(est).estimate(**bglm, random_state=1))
    check(f"bin_hgb_cf_{est_name}", s2.identify(est).estimate(**bhgb, random_state=1))
    check(f"bin_hgb_in_{est_name}", s2.identify(est).estimate(**bhgb, cross_fit=False, random_state=1))
print("PROBLEMS", len(problems))
for p in problems:
    print("  ", p)
