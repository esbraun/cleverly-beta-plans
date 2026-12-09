"""Which support row each supported X152 composition matches (C5)."""
import warnings, os, json, glob, tempfile
REC = tempfile.mkdtemp(); os.environ["CLEVERLY_SUPPORT_RECORD"] = REC
from sklearn.linear_model import LogisticRegression
from cleverly import (CausalStudy, PointTreatment, ATE, ATT, NaturalCourseMean,
    PopulationAttributableRisk, PopulationAttributableFraction)
from _law import *
warnings.simplefilter("ignore")
LR = LogisticRegression(max_iter=500)
base = draw(1500, 1); base["p0"] = 1-base["p1"]; miss = draw(1500, 2, missing=True)
K = dict(treatment_probabilities={0: "p0", 1: "p1"})
for tag, df, dkw, est, kw in [
    ("known ATT known_score in sample", base, K, ATT(), dict(cross_fit=False, conditional_form="known_score")),
    ("known ATT known_score cf", base, K, ATT(), dict(cross_fit=True, conditional_form="known_score")),
    ("known ATE in sample", base, K, ATE(), dict(cross_fit=False)),
    ("known par in sample", base, K, PopulationAttributableRisk(reference=0), dict(cross_fit=False)),
    ("par complete cf", base, {}, PopulationAttributableRisk(reference=0), dict(cross_fit=True)),
    ("paf missing cf", miss, dict(missingness="D"), PopulationAttributableFraction(reference=0), dict(cross_fit=True)),
    ("ey_obs missing in sample", miss, dict(missingness="D"), NaturalCourseMean(), dict(cross_fit=False)),
]:
    r = CausalStudy(df, design=PointTreatment(outcome="Y", treatment="A", adjustment=COV, **dkw)).identify(est).estimate(
        outcome_learner=LR, treatment_learner=LR, missingness_learner=LR, random_state=1, **kw)
    print("==", tag, r.to_frame()[["estimand", "support"]].to_dict("records"))
    files = sorted(glob.glob(os.path.join(REC, "*")), key=os.path.getmtime)
    for f in files:
        for line in open(f):
            d = json.loads(line)
            print("   ", {k: d.get(k) for k in ("row_id", "matched", "row", "nearest_row", "label", "estimand", "missing", "conditions") if k in d} or str(d)[:300])
        os.remove(f)
