"""Truth-cell SE check: python secheck.py LAW N R arms(comma) jobs seedbase"""
import sys, time, warnings, json
import numpy as np
from multiprocessing import Pool
from sklearn.linear_model import LogisticRegression, LogisticRegressionCV
from tests.studies import _mediation_static_law as law
from tests.studies import mediation_static as study
from cleverly.estimators.mediation import MediationTMLE
name, n, R, arms, jobs, base = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4].split(","), int(sys.argv[5]), int(sys.argv[6])
m = law.LAWS[name]; nm = law.effect_names(m)
class Pen(law.SplineLogistic):
    def __init__(self, interact=0, C=1.0): self.interact=interact; self.C=C
    def fit(self, X, y, sample_weight=None):
        if hasattr(self, "splines_"): del self.splines_
        D = self._design(X); yy = np.asarray(y).astype(int)
        if self.C == "cv":
            self.model_ = LogisticRegressionCV(Cs=np.logspace(-2, 2, 9), cv=5, scoring="neg_log_loss", max_iter=5000).fit(D, yy, sample_weight=sample_weight)
        else:
            self.model_ = LogisticRegression(C=self.C, max_iter=5000).fit(D, yy, sample_weight=sample_weight)
        self.classes_ = self.model_.classes_; return self
def one(r):
    warnings.simplefilter("ignore")
    d = law.mediation_data(m, m.draw(n, base + r)); out = {}
    for a in arms:
        kw = law.learners(m, "truth")
        if a != "study":
            C = "cv" if a == "cv" else float(a)
            kw["mediated_treatment_learner"] = Pen(0, C)
            if m.has_z: kw["mediated_intermediate_learner"] = Pen(1, C)
        t = time.process_time()
        try:
            res = MediationTMLE(functional="interventional" if m.has_z else "natural", n_folds=law.N_FOLDS, random_state=r, **kw).fit(d)
            out[a] = ([res[e].psi for e in nm], [res[e].std_error for e in nm], time.process_time() - t)
        except Exception as x:
            out[a] = None
    return out
with Pool(jobs) as p: res = p.map(one, range(R))
tr = study.truths(name); truth = np.array([tr[e] for e in nm])
eff = np.array([study.EFFICIENCY_BOUNDS[f"{name}_{e}"] for e in nm]) / np.sqrt(n)
for a in arms:
    ok = [x[a] for x in res if x[a] is not None]
    psi = np.array([o[0] for o in ok]); se = np.array([o[1] for o in ok]); sec = np.mean([o[2] for o in ok])
    sd = psi.std(0, ddof=1); ratio = se.mean(0) / sd
    cov = (np.abs(psi - truth) <= 1.96 * se).mean(0)
    print(json.dumps({"law": name, "n": n, "arm": a, "R": len(ok), "refused": R - len(ok), "se_over_eff": np.round(se.mean(0)/eff, 3).tolist(),
        "sd_over_eff": np.round(sd/eff, 3).tolist(), "se_ratio": np.round(ratio, 3).tolist(), "se_ratio_mcse": np.round(ratio/np.sqrt(2*len(ok)), 3).tolist(),
        "coverage": np.round(cov, 3).tolist(), "bias_over_sd": np.round((psi.mean(0)-truth)/sd, 3).tolist(), "sec": round(sec, 3)}), flush=True)
