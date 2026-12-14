"""X151-F5 review R6: real unclustered fits (no `id`) of D2's iid_mix6 law, the library's shown
interval and label per estimand, with the true-propensity arm Kish counts (treated 1/g over treated
rows; ATT control g/(1-g) over control rows).

Seeds SeedSequence([crc32("f5u:iid_mix6"), rep]); D2 learners; default TMLE (cross-fitted).
Usage: python uncl_att.py R OUT.csv [PROCS]   then   python uncl_att.py --read OUT.csv
"""
import os
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(v, "1")
import sys, zlib, json, warnings
import numpy as np, pandas as pd
D2 = "/home/user/cleverly-beta-plans/rows/X151/fixes/F1/d2"
sys.path.insert(0, D2)
import d2, cells as C  # noqa: E402
EST = ("ate", "ey1", "ey0", "att")
CELL = "iid_mix6"


def kish(h):
    return float(h.sum() ** 2 / (h ** 2).sum())


def one(rep):
    from cleverly.estimators import TMLE
    c = [x for x in C.build_cells() if x["name"] == CELL][0]
    rng = np.random.default_rng(np.random.SeedSequence([zlib.crc32(("f5u:" + CELL).encode()), rep]))
    d, cov, cl, w = d2.point_draw(c, rng)
    hi, lo = C.MIX[1:]
    g = np.where(d["v"].to_numpy() > 0.5, hi, lo); A = d["A"].to_numpy().astype(bool)
    kt, kc = kish(1 / g[A]), kish(g[~A] / (1 - g[~A]))
    q, gl = d2.learners()
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        r = TMLE(outcome_learner=q, treatment_learner=gl, random_state=rep, estimands=EST).fit(
            d, outcome="Y", treatment="A", covariates=cov).single()
    out = []
    for e in EST:
        x = r[e]
        out.append(dict(rep=rep, est=e, psi=float(x.psi), se=float(x.std_error), lo=float(x.ci[0]),
                        hi=float(x.ci[1]), label=str(x.support.label), row=str(x.support.row),
                        kish_treated=kt, kish_att_control=kc))
    return out


def read(path):
    from scipy.stats import beta
    T = json.load(open(os.path.join(D2, "truths.json")))[CELL.replace("iid_", "")]
    d = pd.read_csv(path)
    print(f"{CELL} unclustered (no id), default TMLE, D2 learners, library shown interval; "
          f"cleverly-tmle {os.environ.get('CLEVERLY_COMMIT', '?')}")
    print("kish_treated median (p10, p90) %.1f (%.1f, %.1f); kish_att_control median (p10, p90) %.1f (%.1f, %.1f)" % (
        *np.percentile(d.kish_treated, [50, 10, 90]), *np.percentile(d.kish_att_control, [50, 10, 90])))
    rng = np.random.default_rng(0)
    for e, g in d.groupby("est", sort=False):
        R = len(g); k = int(((g.lo <= T[e]) & (T[e] <= g.hi)).sum())
        clo = beta.ppf(0.005, k, R - k + 1) if k else 0.0
        chi = beta.ppf(0.995, k + 1, R - k) if k < R else 1.0
        rat = lambda s: np.sqrt((s.se ** 2).mean()) / s.psi.std()
        bs = [rat(g.iloc[rng.integers(0, R, R)]) for _ in range(2000)]
        labs = g.label.value_counts().to_dict(); rows = g.row.value_counts().to_dict()
        print(f"{e:4s} R {R} coverage {k / R:.3f} ({clo:.3f}, {chi:.3f}) SE ratio {rat(g):.3f} "
              f"({np.percentile(bs, 0.5):.3f}, {np.percentile(bs, 99.5):.3f}) bias {g.psi.mean() - T[e]:+.4f} "
              f"labels {labs} rows {rows}")


if __name__ == "__main__":
    if sys.argv[1] == "--read":
        read(sys.argv[2]); sys.exit()
    from multiprocessing import Pool
    R, out = int(sys.argv[1]), sys.argv[2]; P = int(sys.argv[3]) if len(sys.argv) > 3 else 4
    with Pool(P) as p:
        rows = [x for o in p.imap_unordered(one, range(R), chunksize=10) for x in o]
    pd.DataFrame(rows).sort_values(["rep", "est"]).to_csv(out, index=False)
