"""Fix-18 remedy screen: one Stage 3 draw, curve var / EIF var and SE per remedy."""
import sys, json, time, warnings, numpy as np
sys.path.insert(0, "/home/user/cleverly-beta-plans/rows/Fix-18/stage12")
import run
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import PolynomialFeatures, StandardScaler
from sklearn.linear_model import LogisticRegression
from cleverly.learners import SuperLearner, default_library
from cleverly.longitudinal import LTMLE
from tests.studies import longitudinal_mtp_common as c
from tests.studies import mtp_density_tails_fits as f
from tests.studies import canonical_longitudinal_mtp as lstudy
arm, n, rep = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
def quad():
    return Pipeline([("poly", PolynomialFeatures(2, include_bias=False)), ("scale", StandardScaler()),
                     ("model", LogisticRegression(C=100.0, max_iter=5000))])
kw = dict(outcome_learner=c.CorrectOutcome(), pseudo_learner=c.RichPseudo(), n_folds=f.LONGITUDINAL_FOLDS,
          learner_folds=lstudy.LEARNER_FOLDS, g_bounds=lstudy.G_BOUNDS, simultaneous=False, random_state=0,
          max_iter=f.MAX_ITER, tol=f.TOL)
if arm == "default": kw.update(treatment_learner=None, ratio=None)
elif arm == "quad": kw.update(treatment_learner=quad(), ratio="classifier")
elif arm == "stackquad":
    kw.update(treatment_learner=SuperLearner(library=default_library("classification", random_state=0) + [("quad_logistic", quad())],
              task="classification", n_folds=lstudy.LEARNER_FOLDS, clip=(0.0, 1.0), random_state=0), ratio="classifier")
elif arm == "density": kw.update(treatment_learner=None, ratio="density")
elif arm == "pw": kw.update(treatment_learner=None, ratio=None, variance="policy_weighted")
frame = c.sample_continuous(n, run.seed("stage3" if n == 8000 else "stage2", rep))
t = time.time()
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    res = LTMLE(run.regimens(), reference="natural", **kw).fit(frame, **f.LONGITUDINAL_COLUMNS)
row = run.record(arm, rep, frame, res, time.time() - t)
row["route"] = getattr(res.config.ratio_route, "route", None)
row["nSE2_over_v0"] = n * row["se"] ** 2 / row["var_d0"]; row["cv_over_v0"] = row["curve_var"] / row["var_d0"]
print(json.dumps(row))
