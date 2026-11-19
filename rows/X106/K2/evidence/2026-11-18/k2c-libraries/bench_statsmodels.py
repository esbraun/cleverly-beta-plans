"""statsmodels 0.15 GLM(Binomial, freq_weights).fit_regularized(method='elastic_net', L1_wt=1) per-penalty.
Objective in statsmodels: -loglike/sum(freq_weights)*... + alpha*(L1) with per-parameter alpha vector
(0 for the constant = unpenalized intercept).  usage: bench_statsmodels.py n p n_penalties"""
import sys
from survey_common import *
add_path("glmstar")  # any dir that holds statsmodels; the venv does not
import statsmodels.api as sm
n, p, K = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])
d = setup(n, p)
nn = d.z.shape[0]
X = np.column_stack([np.ones(nn), d.z])
mod = sm.GLM(d.t, X, family=sm.families.Binomial(), freq_weights=d.prob.w)
idx = np.linspace(0, len(d.lams) - 1, K).astype(int)
lams = d.lams[idx]
ic = np.zeros(K); co = np.zeros((K, d.z.shape[1]))
start = None
s = time.perf_counter()
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    for k, lam in enumerate(lams):
        alpha = np.r_[0.0, np.full(d.z.shape[1], lam)]
        r = mod.fit_regularized(method="elastic_net", alpha=alpha, L1_wt=1.0, start_params=start, maxiter=1000, cnvrg_tol=1e-12, zero_tol=1e-12)
        start = np.asarray(r.params); ic[k] = start[0]; co[k] = start[1:]
tg = time.perf_counter() - s
d.lams = lams  # report on the subsample of penalties
r = kkts(d, ic, co)
print(f"RESULT statsmodels elastic_net p={d.z.shape[1]} {K} of 99 penalties: {tg:.2f}s, max kkt {r.max():.2e} median {np.median(r):.2e}")
