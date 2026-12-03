"""Part D probe: CPU seconds per MediationTMLE fit on law S at n = 2000 for the planned pipelines.

Run from a cleverly-tmle checkout of origin/main:  PYTHONPATH=src python med_timing.py
"""
import sys, time, warnings
warnings.simplefilter("ignore")
sys.path.insert(0, ".")
import numpy as np
from sklearn.ensemble import HistGradientBoostingClassifier, RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import PolynomialFeatures
from cleverly import SuperLearner
from cleverly.estimators.mediation import MediationTMLE
from tests.studies import _mediation_static_law as ml
L = ml.LAWS["S"]; n = 2000
def h_sl(seed):
    return SuperLearner(library=[("glm2", make_pipeline(PolynomialFeatures(2), LogisticRegression(max_iter=3000))),
        ("hgb", HistGradientBoostingClassifier(max_depth=2, learning_rate=0.05, max_iter=200, l2_regularization=1.0))], n_folds=3, random_state=seed)
def engine(cell, seed):
    kw = ml.learners(L, "truth")
    cross = True
    if cell == "P-hSL":
        kw["mediated_treatment_learner"] = h_sl(seed)
    if cell == "P-ins":
        kw["outcome_learner"] = RandomForestClassifier(n_estimators=50, min_samples_leaf=5, random_state=seed); cross = False
    return MediationTMLE(functional="interventional", cross_fit=cross, n_folds=ml.N_FOLDS, g_bounds=ml.BOUND, random_state=seed, **kw)
for cell in ("P-ok", "P-hSL", "P-ins"):
    ts = []; vals = []
    for i in range(3):
        data = ml.mediation_data(L, L.draw(n, 9_300_000 + i))
        s = time.process_time(); r = engine(cell, i).fit(data); ts.append(time.process_time() - s)
        vals.append((round(r["ide"].psi, 3), round(r["ide"].std_error, 4)))
    print(cell, "cpu s per fit", round(float(np.mean(ts)), 2), vals, flush=True)
