"""Part D rev D2 timing probe: P-bSL on law S (n = 2000) and Part A's L1 pipelines (n = 1000).

Run from a cleverly-tmle checkout of origin/main:  PYTHONPATH=src python timing_d2.py
"""
import sys, time, warnings
warnings.simplefilter("ignore")
sys.path.insert(0, ".")
import numpy as np
from sklearn.ensemble import ExtraTreesClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import PolynomialFeatures
from cleverly import SuperLearner
from cleverly.estimators.mediation import MediationTMLE
from tests.studies import _mediation_static_law as ml, _learner_assessment_laws as la
L = ml.LAWS["S"]
def b_sl(seed):
    return SuperLearner(library=[("glm2", make_pipeline(PolynomialFeatures(2), LogisticRegression(C=100.0, max_iter=5000))),
        ("et", ExtraTreesClassifier(n_estimators=40, min_samples_leaf=10, random_state=seed))], n_folds=3, random_state=seed)
ts = []; out = []
for i in range(2):
    kw = ml.learners(L, "truth"); kw["outcome_learner"] = b_sl(i)
    data = ml.mediation_data(L, L.draw(2000, 9_500_000 + i))
    s = time.process_time()
    r = MediationTMLE(functional="interventional", n_folds=ml.N_FOLDS, g_bounds=ml.BOUND, random_state=i, **kw).fit(data)
    ts.append(time.process_time() - s); out.append((round(r["ide"].psi, 3), round(r["ide"].std_error, 4)))
print("P-bSL cpu s per fit", round(float(np.mean(ts)), 2), out, flush=True)
ts = []
for i in range(2):
    frame = la.draw_law("L1", 1000, 9_600_000 + i)
    s = time.process_time(); la.fit("L1", "P-ok", frame, i); ts.append(time.process_time() - s)
print("L1 P-ok cpu s per fit", round(float(np.mean(ts)), 2), flush=True)
