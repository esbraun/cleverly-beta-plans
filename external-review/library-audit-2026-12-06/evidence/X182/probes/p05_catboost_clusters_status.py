"""X182 probe 5/6: CatBoost (no family marker) reads adaptive; cluster floors move the label;
shown and withheld statuses behave as inference.md "Inference status" says.
Run: PYTHONPATH=. .venv/bin/python <this file>
"""
from __future__ import annotations
import warnings
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
from catboost import CatBoostClassifier
import cleverly as cl
from cleverly._support import nuisance_class, learner_family
from cleverly.datasets import make_binary_outcome

warnings.simplefilter("ignore")
cb = lambda: CatBoostClassifier(iterations=50, depth=4, verbose=0, random_seed=0, allow_writing_files=False, thread_count=4)
LR = lambda: LogisticRegression(C=np.inf, max_iter=1000)
print("catboost nuisance_class:", nuisance_class(cb()), "learner_family:", learner_family(cb()))

b, _ = make_binary_outcome(n=2000, seed=11)
design = dict(outcome="Y", treatment="A", adjustment=("W1", "W2", "W3"))
eff = cl.CausalStudy(b, design=cl.PointTreatment(**design)).identify(cl.ATE(reference=0))
def show(tag, r, keys=("ate",)):
    for k in keys:
        e = r[k]
        try:
            ci = e.ci
        except Exception as x:
            ci = f"<{type(x).__name__}: {str(x)[:80]}>"
        print(f"{tag:28s} {k}: label={e.support.label} row={e.support.row} status={e.inference} ci={ci}")
        if e.support.label == "experimental":
            print("      reason:", e.support.reason[:180])

show("catboost cross-fit", eff.estimate(outcome_learner=cb(), treatment_learner=cb(), random_state=1))
show("catboost in-sample", eff.estimate(outcome_learner=cb(), treatment_learner=cb(), cross_fit=False, random_state=1))

# clusters: J = 2, 5, 30, 60 clusters, glm learners, cross-fit
rng = np.random.default_rng(0)
for J in (2, 5, 12, 30, 60):
    f = b.copy(); f["cid"] = rng.integers(0, J, len(f))
    try:
        e2 = cl.CausalStudy(f, design=cl.PointTreatment(**design, cluster="cid")).identify(cl.ATE(reference=0))
        show(f"glm cross-fit J={J}", e2.estimate(outcome_learner=LR(), treatment_learner=LR(), random_state=1))
        show(f"catboost cross-fit J={J}", e2.estimate(outcome_learner=cb(), treatment_learner=cb(), random_state=1))
    except Exception as x:
        print(f"J={J} ERROR {type(x).__name__}: {str(x)[:200]}")

# constant arm cell: Y all 1 in treated arm
f = b.copy(); f.loc[f["A"] == 1, "Y"] = 1
try:
    e3 = cl.CausalStudy(f, design=cl.PointTreatment(**design)).identify(cl.ATE(reference=0))
    show("constant arm cell", e3.estimate(outcome_learner=LR(), treatment_learner=LR(), random_state=1), keys=("ate",))
except Exception as x:
    print("constant arm ERROR", type(x).__name__, str(x)[:200])
