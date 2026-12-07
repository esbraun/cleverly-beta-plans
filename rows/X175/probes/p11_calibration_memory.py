"""P11: what in simulated_confounding(benchmark_covariates=...) holds the memory: time and peak RSS of
the separation LP (_classes_separate) and the logistic fit (_binary_calibration) on the
standardized design of a harness point frame. Usage: p11 n p"""
import sys, time, resource, numpy as np, os
sys.path.insert(0, "/home/user/cleverly-beta-plans/external-review/library-audit-2026-12-06")
from harness import data as datamod
import cleverly
from cleverly.sensitivity.simulated_confounding import _classes_separate, _binary_calibration
from sklearn.preprocessing import StandardScaler
n, p = int(sys.argv[1]), int(sys.argv[2])
frame, truth = datamod.make("point", n=n, p=p, outcome="binary")
study = cleverly.CausalStudy(frame, design=cleverly.PointTreatment(**truth.design))
from sklearn.linear_model import LogisticRegression
fit = study.estimate(cleverly.ATE(), outcome_learner=LogisticRegression(max_iter=200), treatment_learner=LogisticRegression(max_iter=200), cross_fit=False, random_state=0)
cd = fit.data
X = cd.covariates
print("design", X.shape, X.dtype, f"{X.nbytes/1e9:.2f} GB")
Z = StandardScaler().fit_transform(X)
def rss(): return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e6
r0 = rss(); t = time.time()
sep = _classes_separate(Z, cd.treatment)
print(f"separation LP: {time.time()-t:.1f}s, peak RSS {rss():.2f} GB (was {r0:.2f}), separates={sep}")
t = time.time()
s, m = _binary_calibration(Z, cd.treatment, [0], np.full(n, 1.0 / n))
print(f"whole _binary_calibration: {time.time()-t:.1f}s, peak RSS {rss():.2f} GB, strength {s}")
