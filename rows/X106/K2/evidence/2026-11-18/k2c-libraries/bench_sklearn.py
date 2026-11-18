"""scikit-learn LogisticRegression(l1_ratio=1) path with warm starts: liblinear (newGLMNET) or saga.
Mapping: sklearn minimizes C * sum_i s_i loss_i + ||b||_1; with sample_weight s = normalized weights
(sum n) this is ours with C = 1 / (n * lambda).  usage: bench_sklearn.py n p solver tol [intercept_scaling]"""
import sys
from survey_common import *
from sklearn.linear_model import LogisticRegression
n, p = int(sys.argv[1]), int(sys.argv[2]); solver = sys.argv[3]; tol = float(sys.argv[4])
iscale = float(sys.argv[5]) if len(sys.argv) > 5 else 1.0
d = setup(n, p)
nn = d.z.shape[0]
Cs = 1.0 / (nn * d.lams)
kw = dict(l1_ratio=1.0, solver=solver, tol=tol, max_iter=100000)
if solver == "liblinear":
    kw["intercept_scaling"] = iscale
else:
    kw["warm_start"] = True
m = LogisticRegression(C=1.0, fit_intercept=True, **kw)
ic = np.zeros(len(Cs)); co = np.zeros((len(Cs), d.z.shape[1]))
s = time.perf_counter()
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    for k, C in enumerate(Cs):
        m.set_params(C=float(C))
        m.fit(d.z, d.t, sample_weight=d.prob.w)
        ic[k] = m.intercept_[0]; co[k] = m.coef_[0]
        if solver == "liblinear" and iscale != 1.0:
            pass
tg = time.perf_counter() - s
report(f"sklearn {solver} tol={tol:g} iscale={iscale:g}", d, tg, ic, co)
