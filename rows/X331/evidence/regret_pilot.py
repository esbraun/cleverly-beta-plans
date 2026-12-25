"""X331: the regret of the fold rules behind `ey_optimal_rule`, and an estimate of it.

python regret_pilot.py OUT.csv SECONDS JOBS N P LAW LEARNER(main|pairs) [FOLDS] [FIRST_SEED]
A numpy copy of the fold-evaluated plug-in fit with a known mechanism (`--check` compares it with the
package). Units: every `z_*` is in reported standard errors.
regret      the true regret of the fold rules, average over the folds, on a fixed sample of the law
regret_hat  mean |b| Phi(-|b| / s) over the rows, b the mean over the folds of their blips at the row
            and s^2 = sum_v (b_v - b)^2, the grouped jackknife variance of one fold's blip
unsettled   mean 2 Phi(-|b| / s) over the rows: the chance that a fold's rule differs from the mean's sign
z_sup, covers_sup   the same extension with .17 s at every row, the largest value of |b| Phi(-|b| / s)
contrast0, contrast1   the same interval for the optimal value less that of treating no one, or everyone
"""
import os, sys, time
for name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[name] = "1"
from multiprocessing import Pool
import numpy as np
import pandas as pd
from scipy.special import expit, logit
from scipy.stats import norm

BLIPS = {
    "non_exceptional": lambda w: 0.1 + w,
    "weak_blip": lambda w: 0.15 * w,
    "exceptional": lambda w: 0.0 * w,
    "partially_exceptional": lambda w: np.maximum(w - 0.2, 0.0),
    "tiny_blip": lambda w: 0.05 * w,
    "tiny_constant": lambda w: 0.05 + 0.0 * w,
    "fifth_constant": lambda w: 0.2 + 0.0 * w,
    "half_blip": lambda w: 0.05 + 0.5 * w,
    "third_blip": lambda w: 0.3 * w,
    "small_constant": lambda w: 0.15 + 0.0 * w,
    "medium_constant": lambda w: 0.4 + 0.0 * w,
    "constant_rule": lambda w: 1.5 + 0.5 * w,
}


def g1(x):
    return expit(0.3 * x[:, 0] - 0.2 * x[:, 1])


def q0(a, x, law):
    return expit(0.2 + 0.5 * x[:, 0] - 0.3 * x[:, 1] + a * BLIPS[law](x[:, 0]))


def covariates(rng, n, p):
    return np.column_stack([rng.uniform(-1, 1, n), rng.binomial(1, 0.5, n), rng.normal(size=(n, p - 2))])


def basis(x, kind):
    cols = [np.ones(len(x)), x]
    if kind == "pairs":
        i, j = np.triu_indices(x.shape[1], 1)
        cols += [x[:, i] * x[:, j]]
    return np.column_stack(cols)


class Black:
    """A fitted scikit-learn classifier on (A, W)."""

    def __init__(self, kind, x, a, y, seed):
        from sklearn.ensemble import HistGradientBoostingClassifier, RandomForestClassifier
        from sklearn.linear_model import LogisticRegressionCV
        from sklearn.pipeline import make_pipeline
        from sklearn.preprocessing import FunctionTransformer
        self.model = {
            "forest": lambda: RandomForestClassifier(100, min_samples_leaf=20, max_features=0.5, random_state=seed),
            "boost": lambda: HistGradientBoostingClassifier(max_iter=60, max_depth=3, learning_rate=0.08, early_stopping=False),
            "lasso": lambda: make_pipeline(FunctionTransformer(products), LogisticRegressionCV(Cs=np.logspace(-2.5, 0.5, 8), cv=5, l1_ratios=(1.0,), solver="liblinear", scoring="neg_log_loss", use_legacy_attributes=False)),
        }[kind]()
        self.model.fit(np.column_stack([a, x]), y)

    def arms(self, x):
        return [self.model.predict_proba(np.column_stack([np.full(len(x), v), x]))[:, 1] for v in (0.0, 1.0)]


def products(x):
    return np.column_stack([x, x[:, :1] * x[:, 1:]])


def fit(d, y, ridge=1e-9):
    beta = np.zeros(d.shape[1])
    pen = np.full(d.shape[1], ridge)
    pen[0] = 1e-9
    for _ in range(25):
        q = expit(d @ beta)
        step = np.linalg.solve((d * (q * (1 - q))[:, None]).T @ d + np.diag(pen), d.T @ (y - q) - pen * beta)
        beta += step
        if np.abs(step).max() < 1e-8:
            break
    return beta


def estimate(x, a, y, folds, kind, test=None):
    """The fold-evaluated CV-TMLE. Returns psi, SE, the fold coefficients and the rule."""
    if kind in ("forest", "boost", "lasso"):
        vs = np.unique(folds)
        models = [Black(kind, x[folds != v], a[folds != v], y[folds != v], int(v)) for v in vs]
        pred = [m.arms(x) for m in models]
        eta0 = logit(np.clip(np.column_stack([q[0] for q in pred]), 1e-4, 1 - 1e-4))
        eta1 = logit(np.clip(np.column_stack([q[1] for q in pred]), 1e-4, 1 - 1e-4))
        rules = [q[1] > q[0] for q in (m.arms(test) for m in models)]
        return target(eta0, eta1, x, a, y, folds, vs) + (rules, 0)
    b = basis(x, kind)
    k = b.shape[1]
    # A enters with 1, x (and, for pairs, not with the products of x).
    own = b[:, : 1 + x.shape[1]]
    d = np.column_stack([b, a[:, None] * own])
    g = g1(x)
    n, vs = len(y), np.unique(folds)
    betas = [fit(d[folds != v], y[folds != v], 20.0 if kind == "ridge" else 1e-9) for v in vs]
    eta0 = np.column_stack([b @ t[:k] for t in betas])
    eta1 = eta0 + np.column_stack([own @ t[k:] for t in betas])
    psi, se, blip = target(eta0, eta1, x, a, y, folds, vs)
    rules = None if test is None else [test[:, : own.shape[1]] @ t[k:] > 0 for t in betas]
    return psi, se, blip, rules, d.shape[1]


def mean_of(rule, eta0, eta1, g, a, y, at, folds_n):
    """The fold-evaluated TMLE of the value of `rule`: the estimate and its fold-centred curve."""
    eta = np.where(rule == 1, eta1, eta0)
    hd = 1 / np.where(rule == 1, g, 1 - g)
    h = (a == rule) * hd
    size = np.bincount(at)[at]
    w = len(y) / (folds_n * size)
    eps = 0.0
    for _ in range(50):
        q = expit(eta + eps * hd)
        s = np.sum(w * h * (y - q)) / np.sum(w * h * hd * q * (1 - q))
        eps += s
        if abs(s) < 1e-12:
            break
    qs = expit(eta + eps * hd)
    fold_psi = np.bincount(at, qs) / np.bincount(at)
    return fold_psi.mean(), (h * (y - qs) + qs - fold_psi[at]) / size / folds_n


def target(eta0, eta1, x, a, y, folds, vs):
    g, rows = g1(x), np.arange(len(y))
    blip = expit(eta1) - expit(eta0)
    at = np.searchsorted(vs, folds)
    rule = (blip[rows, at] > 0).astype(float)
    parts = [mean_of(d, eta0[rows, at], eta1[rows, at], g, a, y, at, len(vs)) for d in (rule, 0 * rule, 0 * rule + 1)]
    psi, curve = parts[0]
    global CONTRASTS
    CONTRASTS = [(psi - m, np.sqrt(np.sum((curve - c) ** 2))) for m, c in parts[1:]]
    return psi, np.sqrt(np.sum(curve**2)), blip


def one(args):
    seed, n, p, law, kind, v, truth, test = args
    rng = np.random.default_rng([331, seed, n, p])
    x = covariates(rng, n, p)
    a = rng.binomial(1, g1(x)).astype(float)
    y = rng.binomial(1, q0(a, x, law)).astype(float)
    folds = rng.permutation(n) % v
    psi, se, blip, rules, k = estimate(x, a, y, folds, kind, test if kind not in ('forest', 'boost', 'lasso') else test[:, 1:])
    true = q0(1.0, test[:, 1 : 1 + p], law) - q0(0.0, test[:, 1 : 1 + p], law)
    lost = np.mean([np.mean(np.abs(true) * (t != (true > 0))) for t in rules])
    mean = blip.mean(1)
    s = np.sqrt(np.sum((blip - mean[:, None]) ** 2, axis=1))
    hat = np.mean(np.abs(mean) * norm.cdf(-np.abs(mean) / np.maximum(s, 1e-12)))
    z = (psi - truth) / se
    out = {}
    w1 = np.linspace(-1, 1, 20001)
    for arm, (diff, diff_se) in enumerate(CONTRASTS):
        fixed = np.mean([np.trapezoid(q0(float(arm), np.column_stack([w1, 0 * w1 + v2]), law), w1) / 2 for v2 in (0.0, 1.0)])
        zc = (diff - truth + fixed) / max(diff_se, 1e-12)
        out[f"contrast{arm}_covers"] = abs(zc) < 1.96
        out[f"contrast{arm}_extended"] = -1.96 - hat / max(diff_se, 1e-12) < zc < 1.96
        out[f"contrast{arm}_hat"] = hat / max(diff_se, 1e-12)
    out["unsettled"] = np.mean(2 * norm.cdf(-np.abs(mean) / np.maximum(s, 1e-12)))
    out["z_sup"] = 0.17 * s.mean() / se
    out["covers_sup"] = -1.96 - out["z_sup"] < z < 1.96
    out["below_misses"] = z < -1.96 - hat / se
    zl = (psi - truth + lost) / se
    best = (BLIPS[law](x[:, 0]) > 0).astype(float)
    qb = q0(best, x, law)
    phi = (a == best) / np.where(best == 1, g1(x), 1 - g1(x)) * (y - qb) + qb - truth
    return out | dict(law=law, learner=kind, folds=v, n=n, p=p, columns=k, seed=seed, psi=psi, se=se,
                z_optimal=z, z_learned=zl, z_drift=z - phi.mean() / se, z_regret=lost / se, z_hat=hat / se,
                covers_optimal=abs(z) < 1.96, covers_learned=abs(zl) < 1.96,
                covers_shifted=abs(z + hat / se) < 1.96, covers_extended=-1.96 - hat / se < z < 1.96, covers_upper=z > -1.645, covers_upper_ext=z > -1.645 - hat / se)


def truth_of(law):
    w1 = np.linspace(-1, 1, 200001)
    total = 0.0
    for w2 in (0.0, 1.0):
        x = np.column_stack([w1, np.full_like(w1, w2)])
        best = np.maximum(q0(1.0, x, law), q0(0.0, x, law))
        total += np.trapezoid(best, w1) / 4
    return total


if __name__ == "__main__":
    out, seconds, jobs, n, p, law, kind = sys.argv[1], float(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]), sys.argv[6], sys.argv[7]
    v = int(sys.argv[8]) if len(sys.argv) > 8 else 10
    seed = int(sys.argv[9]) if len(sys.argv) > 9 else 0
    test = basis(covariates(np.random.default_rng([331, n, p]), 40000, p), "main")
    truth = truth_of(law)
    start, rows = time.time(), []
    with Pool(jobs) as pool:
        while time.time() - start < seconds:
            rows += pool.map(one, [(s, n, p, law, kind, v, truth, test) for s in range(seed, seed + 4 * jobs)])
            seed += 4 * jobs
    d = pd.DataFrame(rows)
    d.to_csv(out, index=False)
    m = d.astype({c: float for c in d.columns if d[c].dtype == bool}).mean(numeric_only=True)
    print(f"{law[:15]:15} {kind:5} V={v} n={n} p={p} draws={len(d)} regret={m.z_regret:.2f} hat={m.z_hat:.2f} sup={m.z_sup:.2f} unsettled={m.unsettled:.3f}(sd {d.unsettled.std():.3f}) today={m.covers_optimal:.3f} "
          f"ext={m.covers_extended:.3f} sup={m.covers_sup:.3f} learn={m.covers_learned:.3f} | vs0 {m.contrast0_covers:.3f} {m.contrast0_extended:.3f} hat {d.contrast0_hat.median():.2f} | vs1 {m.contrast1_covers:.3f} {m.contrast1_extended:.3f} hat {d.contrast1_hat.median():.2f}", flush=True)
