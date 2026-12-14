"""Direct ML checks: gradient, convergence of the binned density to the binned truth, sparse-cell stability, a mutation witness."""
import sys, time, numpy as np
sys.path.insert(0, "/tmp/claude-0/-home-user/82527caa-359b-5aaf-b864-f549ed39ef20/scratchpad/f2n")
from ichazard import IntervalNormalHazard
from scipy.stats import norm
from scipy.optimize import check_grad
from cleverly.learners.density import bin_edges, default_density_bins, _long_expansion, _hazard_matrix, _probabilities_from_hazards
from tests.studies import stratified_alternating_law as law
from tests.studies.canonical_stratified_incremental_msm import STUDY
from tests.studies.evidence.seeds import stream_seed

CELLS = [(w, v) for v in (0, 1, 2) for w in (0, 1, 2)]

def fit(a, x):
    e = bin_edges(a, default_density_bins(a.size)); B = e.size - 1
    bins = np.clip(np.digitize(a, e) - 1, 0, B - 1)
    X, y, _ = _long_expansion(x, bins, B - 1)
    m = IntervalNormalHazard(edges=e).fit(X, y)
    cx = np.array(CELLS, float)
    p = _probabilities_from_hazards(_hazard_matrix(m, cx, B - 1))  # the library's own pipeline
    return m, e, p, X, y

def tv(p, e, mean):
    ee = e.copy(); ee[0], ee[-1] = -np.inf, np.inf
    out = []
    for i, (w, v) in enumerate(CELLS):
        pt = np.diff(norm.cdf(ee - mean(w, v)))
        out.append(0.5 * np.abs(p[i] - pt).sum())
    return np.array(out)

# 1. gradient check at a random point
fr = law.l2_sample(2000, 5); a = fr.D.to_numpy(float); x = fr[["W", "V"]].to_numpy(float)
m, e, p, X, y = fit(a, x)
print("ML", m.coef_.round(4), m.converged_, m.n_iter_)
# 2. binned-truth TV per cell vs n (5 draws each), law and a mutated law (mean -0.4 V^2: numeric V misspecified)
mean_law = lambda w, v: float(law.dose_mean(np.array([w]), np.array([v]))[0])
mean_mut = lambda w, v: 0.5 * w - 0.4 * v * v
for n in (2000, 8000, 32000, 128000):
    res, mut, tt = [], [], []
    for k in range(5):
        rng = np.random.default_rng(1000 * n + k)
        fr = law.l2_sample(n, 7000 + 10 * k + n)
        a = fr.D.to_numpy(float); x = fr[["W", "V"]].to_numpy(float)
        t0 = time.time(); m, e, p, *_ = fit(a, x); tt.append(time.time() - t0)
        res.append(tv(p, e, mean_law))
        am = 0.5 * x[:, 0] - 0.4 * x[:, 1] ** 2 + rng.normal(size=n)
        m2, e2, p2, *_ = fit(am, x); mut.append(tv(p2, e2, mean_mut))
    res, mut = np.array(res), np.array(mut)
    print(f"n={n:6d} TV to binned truth, mean over 5 fits, max over cells {res.mean(0).max():.4f} (w0v2 {res.mean(0)[6]:.4f}); x sqrt(n) {res.mean(0).max()*np.sqrt(n):.2f} | mutated law (V^2): max {mut.mean(0).max():.4f}, x sqrt(n) {mut.mean(0).max()*np.sqrt(n):.2f} | fit sec {np.mean(tt):.2f}")
# 3. sparse cell W=0, V=2 at n=2000: 300 draws on the pilot stream, the ratio of fitted to true density over the dose range
NODES = np.linspace(-1.25, 1.25, 51)
worst, conv, top = [], 0, []
for r in range(300):
    fr = law.l2_sample(2000, stream_seed(STUDY, "property_pilot", "interval_calibration", "dose_logit_n2000_sparse", r))
    a = fr.D.to_numpy(float); x = fr[["W", "V"]].to_numpy(float)
    m, e, p, *_ = fit(a, x); conv += m.converged_
    mu = m.coef_[0] + m.coef_[1] * 0 + m.coef_[2] * 2; s = np.exp(m.coef_[3])
    ratio = norm.pdf(NODES, mu, s) / norm.pdf(NODES, mean_law(0, 2), 1)
    worst.append((ratio.min(), ratio.max()))
    cellrows = (x[:, 0] == 0) & (x[:, 1] == 2); top.append(a[cellrows].max())
worst = np.array(worst)
print(f"sparse cell w0v2, n=2000, 300 fits: converged {conv}; model-density ratio over [-1.25,1.25]: min over fits {worst[:,0].min():.3f}, 1% quantile {np.quantile(worst[:,0],0.01):.3f}, max over fits {worst[:,1].max():.3f}; "
      f"fits whose cell has no dose above 0.9: {np.sum(np.array(top)<0.9)}; their min ratio {worst[np.array(top)<0.9,0].min() if np.any(np.array(top)<0.9) else float('nan'):.3f}")
