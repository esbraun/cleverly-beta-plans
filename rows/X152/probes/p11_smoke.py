"""C2 Monte Carlo smoke (alarm rule of plan section 2, never a verdict): logistic nuisances
(the outcome regression misses the A*w3 interaction; g, pi and q_z are correctly specified),
n = 2000, R replicates. Usage: python p11_smoke.py R out.jsonl"""
import sys, json, warnings, numpy as np
from sklearn.linear_model import LogisticRegression
from cleverly import (CausalStudy, PointTreatment, ATE, NaturalCourseMean, PopulationAttributableRisk,
    PopulationAttributableFraction, ControlledDirectEffect)
from _law import *
warnings.simplefilter("ignore")
R = int(sys.argv[1]); out = open(sys.argv[2], "w"); n = 2000
rng = np.random.default_rng(99); W = rng.normal(size=(2_000_000, P)); g = g_true(W)
ey = (g*Q_bin(1, W) + (1-g)*Q_bin(0, W)).mean(); psi0 = Q_bin(0, W).mean()
truth = {"ey_obs": ey, "par": ey-psi0, "paf": 1-psi0/ey, "ate": (Q_bin(1, W)-Q_bin(0, W)).mean(),
         "cde1": (Q_bin(1, W, 1)-Q_bin(0, W, 1)).mean()}
print({k: round(v, 5) for k, v in truth.items()})
LR = LogisticRegression(max_iter=500)
cases = [("ey_obs missing cf", "ey_obs", dict(missing=True), dict(missingness="D"), NaturalCourseMean(), dict()),
         ("par missing cf", "par", dict(missing=True), dict(missingness="D"), PopulationAttributableRisk(reference=0), dict()),
         ("paf missing cf", "paf", dict(missing=True), dict(missingness="D"), PopulationAttributableFraction(reference=0), dict()),
         ("cde z=1 in sample", "cde1", dict(intermediate=True), dict(intermediate="Z"), ControlledDirectEffect(intermediate=1.0), dict(cross_fit=False)),
         ("known ATE wrong Q in sample", "ate", dict(), dict(treatment_probabilities={0: "p0", 1: "p1"}), ATE(), dict(cross_fit=False))]
for rep in range(R):
    for tag, key, dkw, pkw, est, ekw in cases:
        df = draw(n, 10_000 + rep, **dkw); df["p0"] = 1 - df["p1"]
        try:
            r = CausalStudy(df, design=PointTreatment(outcome="Y", treatment="A", adjustment=COV, **pkw)).identify(est).estimate(
                outcome_learner=LR, treatment_learner=LR, missingness_learner=LR, intermediate_learner=LR, random_state=rep, **ekw)
            f = r.to_frame().iloc[0]
            out.write(json.dumps(dict(case=tag, rep=rep, psi=f.psi, se=f.std_err, lo=f.ci_lower, hi=f.ci_upper, truth=truth[key])) + "\n")
        except Exception as e:
            out.write(json.dumps(dict(case=tag, rep=rep, error=f"{type(e).__name__}: {e}"[:200])) + "\n")
    out.flush()
