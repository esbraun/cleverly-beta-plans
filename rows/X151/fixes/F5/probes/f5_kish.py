"""X151-F5/F4 probe 4: the curve's own Kish count (inference.influence.kish_count on cluster sums,
the unit SparseInfluenceWarning reads) and the arm Kish of the inverse-propensity weights, per estimand,
along the sparsity ladder; to choose the diagnostic an arm-support label floor reads.
Usage: python f5_kish.py SPEC R OUT.csv   (SPEC as f5_iso.py; seeds f5k:SPEC)"""
import os
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(v, "1")
import sys, zlib
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from f5_iso import setup, fit, EST, d2  # noqa: E402


def one(args):
    spec, rep = args
    cell, truth = setup(spec)
    rng = np.random.default_rng(np.random.SeedSequence([zlib.crc32(f"f5k:{spec}".encode()), rep]))
    d, cov, cl, w = d2.point_draw(cell, rng)
    from cleverly.inference.influence import kish_count, satterthwaite_df
    from cleverly.inference.bootstrap import cluster_sums
    A = d["A"].to_numpy().astype(bool); n = len(d); lb = 5 / (np.sqrt(n) * np.log(n))
    r = fit(d, cov, rep)
    g1 = np.clip(np.asarray(r.nuisance.propensity.values, float)[:, 1], lb, 1 - lb)
    ga = np.clip(g1, 0.025, 0.975)
    kish = lambda h: h.sum() ** 2 / (h ** 2).sum()
    arm = {"ate": kish(1 / g1[A]), "ey1": kish(1 / g1[A]), "ey0": kish(1 / (1 - g1[~A])),
           "att": kish(ga[~A] / (1 - ga[~A]))}
    cid = pd.factorize(np.asarray(cl))[0]
    rows = []
    for e in EST:
        est = r[e]; ic = np.asarray(r.influence_curves[e], float)
        s = cluster_sums(ic - ic.mean(), cid)
        rows.append(dict(spec=spec, rep=rep, est=e, truth=truth[e], psi=float(est.psi), se=float(est.std_error),
                         lo_ci=float(est.ci[0]), hi_ci=float(est.ci[1]), label=str(est.support.label),
                         arm_kish=arm[e], curve_kish_cl=kish_count(s), curve_kish_row=kish_count(ic),
                         satt_df_cl=satterthwaite_df(s)))
    return rows


if __name__ == "__main__":
    from multiprocessing import Pool
    spec, R, out = sys.argv[1], int(sys.argv[2]), sys.argv[3]
    with Pool(int(os.environ.get("JOBS", "4"))) as p:
        rows = [x for rs in p.imap_unordered(one, [(spec, r) for r in range(R)], chunksize=2) for x in rs]
    pd.DataFrame(rows).to_csv(out, index=False)
