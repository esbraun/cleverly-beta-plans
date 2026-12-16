"""X182 probe 2: the support label of common fits, and whether every surface that prints it agrees.

For each configuration: fit, read each estimate's support record, the summary text, to_frame,
and compare. Also record which row the fit classified to, and that row's evidence.
Run: PYTHONPATH=. .venv/bin/python <this file>
"""
from __future__ import annotations
import warnings, traceback
import numpy as np
from sklearn.linear_model import LinearRegression, LogisticRegression
from sklearn.ensemble import HistGradientBoostingClassifier, HistGradientBoostingRegressor
from cleverly import ATE, CausalStudy, PointTreatment
from cleverly.datasets import make_linear_ate

warnings.simplefilter("ignore")
frame, truth = make_linear_ate(n=2_000, seed=7)
adj = ("W1", "W2", "W3", "W4")
study = CausalStudy(frame, design=PointTreatment(outcome="Y", treatment="A", adjustment=adj))
effect = study.identify(ATE(reference=0))
glm = dict(outcome_learner=LinearRegression(), treatment_learner=LogisticRegression(C=np.inf, max_iter=1000))
hgb = dict(outcome_learner=HistGradientBoostingRegressor(max_iter=50), treatment_learner=HistGradientBoostingClassifier(max_iter=50))
configs = {
    "glm_in_sample": dict(**glm, cross_fit=False),
    "glm_cross_fit": dict(**glm),
    "hgb_in_sample": dict(**hgb, cross_fit=False),
    "hgb_cross_fit": dict(**hgb),
    "default_library": dict(),
}
import sys
only = sys.argv[1:] or list(configs)
for name in only:
    kw = configs[name]
    print("=" * 20, name)
    try:
        res = effect.estimate(random_state=7, **kw)
    except Exception as e:
        print("ERROR", type(e).__name__, str(e)[:300]); continue
    for key in res.keys() if hasattr(res, "keys") else []:
        est = res[key]
        sup = getattr(est, "support", None)
        print(key, "label:", getattr(sup, "label", sup), "| row:", getattr(sup, "row", None),
              "| evidence:", getattr(sup, "evidence", None), "| reasons:", [r[:90] for r in getattr(sup, "reasons", ())][:3])
    s = res.summary()
    txt = str(s)
    print("summary mentions supported:", "supported" in txt, "experimental:", "experimental" in txt.lower())
    fr = res.to_frame()
    cols = [c for c in fr.columns if "support" in c.lower() or "label" in c.lower() or "status" in c.lower()]
    print("to_frame cols:", cols); print(fr[cols].to_string() if cols else "")
