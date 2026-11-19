"""glmstar checks beyond the unit-weight binary bench: (a) non-uniform weights, binary;
(b) symmetric multinomial K=3 (ungrouped, penalty on every class).  usage: bench_glmstar_extra.py n p thresh"""
import sys
from survey_common import *
add_path("glmstar")
from glmnet import LogNet, MultiClassNet
from glmnet.paths.fastnet import FastNetControl
n, p = int(sys.argv[1]), int(sys.argv[2]); thresh = float(sys.argv[3])
ctl = FastNetControl(thresh=thresh, maxit=10**8, fdev=0.0, devmax=1.0)
rng = np.random.default_rng(7)
# (a) weighted binary: lognormal weights, true probabilities depend on two columns
x = rng.normal(size=(n, p)); t = rng.binomial(1, expit(0.3 * x[:, 0] - 0.2 * x[:, 1])); wt = rng.lognormal(0, 0.7, n)
grid = L.default_penalty_grid(x, t, wt); prob = L._Problem(x, t.astype(np.int64), wt, 2); z = prob.z
s = time.perf_counter(); ref = L.penalty_path(x, t, wt, grid, classes=[0, 1]); tr = time.perf_counter() - s
s = time.perf_counter()
m = LogNet(lambda_values=grid[:-1], standardize=False, fit_intercept=True, control=ctl).fit(z, t, sample_weight=prob.w)
tg = time.perf_counter() - s
res = []
for k, lam in enumerate(grid[:-1]):
    c = np.zeros((z.shape[1], 2)); c[:, 1] = m.coefs_[k]
    res.append(prob.kkt(np.array([0.0, m.intercepts_[k]]), c, float(lam)))
print(f"RESULT glmstar weighted binary n={n} p={p}: ours {tr:.2f}s | glmstar {tg:.2f}s max kkt {max(res):.2e} median {np.median(res):.2e}", flush=True)
# (b) multinomial K=3
eta = np.column_stack([np.zeros(n), 0.4 * x[:, 0], -0.3 * x[:, 1] + 0.2 * x[:, 0]])
pr = np.exp(eta); pr /= pr.sum(1, keepdims=True)
y = np.array([rng.choice(3, p=r) for r in pr]); w1 = np.ones(n)
grid = L.default_penalty_grid(x, y, w1); prob = L._Problem(x, y.astype(np.int64), w1, 3); z = prob.z
s = time.perf_counter(); ref = L.penalty_path(x, y, w1, grid, classes=[0, 1, 2]); tr = time.perf_counter() - s
print(f"multinomial ours {tr:.2f}s max kkt {max(f.kkt for f in ref):.1e}", flush=True)
s = time.perf_counter()
mm = MultiClassNet(lambda_values=grid[:-1], standardize=False, fit_intercept=True, grouped=False, control=ctl).fit(z, y, sample_weight=prob.w)
tg = time.perf_counter() - s
print("coefs", mm.coefs_.shape, "intercepts", mm.intercepts_.shape)
res = []; fixed = 0; worst = 0; tp = 0
for k, lam in enumerate(grid[:-1]):
    c = mm.coefs_[k].copy(); i0 = mm.intercepts_[k].copy()  # coefs_ is (n_lambda, p, K); its docstring says (n_lambda, K, p); i0 = mm.intercepts_[k].copy()
    r = prob.kkt(i0, c, float(lam)); res.append(r)
    if lam < prob.null_gradient() and r > L.KKT_TOLERANCE:
        s = time.perf_counter(); _, _, rr = L._solve(prob, i0, c, float(lam)); tp += time.perf_counter() - s
        fixed += 1; worst = max(worst, rr)
print(f"RESULT glmstar multinomial K=3 n={n} p={p}: ours {tr:.2f}s | glmstar {tg:.2f}s max kkt {max(res):.2e} median {np.median(res):.2e} | polish {tp:.2f}s on {fixed} penalties worst {worst:.1e} | total {tg + tp:.2f}s")
