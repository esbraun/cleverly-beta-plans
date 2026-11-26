"""End-to-end probe of the proposed max-T adjustment on real variable_importance fits.

For each replicate: fit, take each row's influence curve, R_hat = correlation of the curves
(influence_covariance, centred), statistic t_j = Phi^-1(1 - p_j / 2) from the row's shipped
two-sided p-value, null draws |N(0, R_hat)| (the exact conditional law of the Gaussian-multiplier
bootstrap), step-down adjusted p-values."""
import os, sys, time, warnings
os.environ.setdefault("OMP_NUM_THREADS", "1"); os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
import numpy as np, pandas as pd
from concurrent.futures import ProcessPoolExecutor
from scipy.stats import norm
from sklearn.linear_model import LogisticRegression

CANDS = [f"X{j+1}" for j in range(10)] + ["Z"]
def all_laws():
    from design_calc import laws
    from maxt import new_laws
    return {**laws(), **new_laws()}
def key_of(e):
    return e.candidate if e.candidate != "Z" else ("Z:1" if "[1" in e.parameter else "Z:2")

def one(args):
    name, n, rep, cf = args
    from cleverly import variable_importance
    from cleverly.estimators import TMLE
    from cleverly.inference.cluster import influence_covariance
    from maxt import maxt_adjusted
    law = all_laws()[name]
    f = law.sample(n, np.random.default_rng([20261127, sum(map(ord, name)), rep]))
    kw = dict(n_folds=5) if cf else dict(cross_fit=False)
    est = TMLE(outcome_learner=LogisticRegression(C=1e6, max_iter=2000),
               treatment_learner=LogisticRegression(C=1e6, max_iter=2000), simultaneous=False, random_state=0, **kw)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        res = variable_importance(f, outcome="Y", candidates=CANDS, covariates=["W"], estimator=est, keep_fits=False)
    t0 = time.perf_counter()
    ents = sorted(res.entries, key=lambda e: law.names.index(key_of(e)))
    ic = np.column_stack([e.estimate.influence_curve for e in ents])
    cov = influence_covariance(ic); sd = np.sqrt(np.diag(cov)); R = cov / np.outer(sd, sd)
    p = np.array([e.estimate.pvalue for e in ents]); t = norm.isf(p / 2)
    rng = np.random.default_rng([99, rep])
    D = np.abs(rng.multivariate_normal(np.zeros(12), R, size=10_000, method="cholesky"))
    padj = maxt_adjusted(t[None, :], D)[0]
    el = time.perf_counter() - t0
    return [dict(law=name, cf=cf, rep=rep, key=key_of(e), p=p[i], p_bh=e.adjusted_pvalue, p_maxt=padj[i],
                 se_ratio_ic=sd[i] / e.estimate.std_error, maxt_secs=el) for i, e in enumerate(ents)]

if __name__ == "__main__":
    n, R_, names, cf = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3].split(","), sys.argv[4] == "cf"
    jobs = [(nm, n, r, cf) for nm in names for r in range(R_)]
    t = time.perf_counter()
    with ProcessPoolExecutor(4) as ex:
        rows = [row for out in ex.map(one, jobs, chunksize=4) for row in out]
    df = pd.DataFrame(rows); df.to_parquet(f"maxt_pilot_{'cf' if cf else 'is'}_n{n}_R{R_}.parquet")
    print(f"wall {time.perf_counter() - t:.1f}s for {len(jobs)} runs; max-T step {df.maxt_secs.mean():.4f}s per run")
    L = all_laws()
    for (name), g in df.groupby("law"):
        psi, _, _ = L[name].exact(); null = {k for k, v in zip(L[name].names, psi) if abs(v) < 1e-12}
        g = g.assign(nl=g.key.isin(null))
        for a in (0.05, 0.10):
            per = g.assign(r=g.p_maxt <= a).groupby("rep").apply(lambda d: pd.Series(dict(V=(d.r & d.nl).sum(), P=(d.r & ~d.nl).sum())), include_groups=False)
            print(f"{name} alpha {a}: max-T FWER {(per.V > 0).mean():.3f}  avg power {per.P.mean() / max(1, 12 - len(null)):.3f}  "
                  f"padj>=p always: {bool((g.p_maxt >= g.p - 1e-12).all())}; IC sd / reported SE {g.se_ratio_ic.min():.3f}-{g.se_ratio_ic.max():.3f}")
