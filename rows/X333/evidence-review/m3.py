"""M3: coverage of the bootstrap percentile interval of a:V (truth 1) when R2 drops replicates.
Fold targeting, 5 folds, B=200. python m3.py n p reps seed0  -> one line per admitted sample."""
import sys
from checklib import *
from singular_fold import frame
from multiprocessing import Pool
from cleverly.inference.bootstrap import run_bootstrap
n, p, reps, s0 = int(sys.argv[1]), float(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]); B = 200
flags = []
_point = TMLE._bootstrap_point_estimates


def passes(F, v, a): return all(not v[t].any() or (np.any(v[t] & (a[t] == 1)) and np.any(v[t] & (a[t] == 0))) for t in F)


def replicate(self, data, level, estimands):
    F = [t for _, t in self._repeat_draws(data, estimands)[0][0]]
    X = np.asarray(data.covariates, dtype=float)
    flags.append(passes(F, X[:, 0] == 1, np.asarray(data.treatment)))
    return _point(self, data, level, estimands)


TMLE._bootstrap_point_estimates = replicate


def one(seed):
    f = frame(50_000 + seed, n, p); ok = passes(folds(n, seed), f.V.to_numpy() == 1, f.A.to_numpy())
    if not ok or f.V.sum() < 2: return None
    row = [int(f.V.sum())]
    for scheme in ("fold", "pooled"):
        flags.clear()
        r = TMLE(outcome_learner=LinearRegression(), treatment_learner=DummyClassifier(), n_folds=5, random_state=seed, simultaneous=False,
                 targeting_scheme=scheme, q_bounds=(-10., 25.), n_bootstrap=B, n_jobs=1, **axis("identity")).fit(f, outcome="Y", treatment="A", covariates=["V", "W"]).single()
        e = last(r); d = r.bootstrap.draws[list(r.estimates)[-1]]; g = np.array(flags)
        assert len(d) == len(g) == B
        row += [e.psi, e.plugin_std_error, float(e.supplies_inference), float(e.bootstrap.withheld)]
        for keep in ((np.ones(B, bool), g) if scheme == "fold" else (np.ones(B, bool),)):
            x = d[keep & np.isfinite(d)]; row += [len(x), *(np.quantile(x, [.025, .975]) if len(x) > 1 else (np.nan, np.nan))]
    return row
if __name__ == "__main__":
    with Pool(4) as pool:
        rows = [r for r in pool.imap_unordered(one, range(s0, s0 + reps)) if r]
    c = "rare fpsi fse fok fwith nall all_lo all_hi nR2 r2_lo r2_hi ppsi pse pok pwith npool p_lo p_hi".split()
    pd.DataFrame(rows, columns=c).to_csv(f"m3_{n}_{p}.csv", index=False)
