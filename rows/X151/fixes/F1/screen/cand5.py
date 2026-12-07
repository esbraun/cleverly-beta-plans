"""X151-F1 plan-fable library pilot: per-cluster parts of the curve, for the family-3 candidates.

Fresh seeds (`SeedSequence([crc32("fable:" + cell), rep])`, disjoint from D1's and from the rev 4
pilots'), D1's own draws and library fits (`../d1/d1.py: point_draw`, `fit_point`, cleverly
`7fec4e78`). D1 stored no curve, so candidates that read the clever-covariate (Hajek) leverage of
each arm cannot be computed from its unit files; this pilot stores, per replicate and estimand,
the per-cluster sums such candidates read:

  n   rows per cluster                      W   weight mass per cluster
  S1, S0, P   cluster sums of the curve's treated-residual, control-residual and plug-in parts
  M1, M0      cluster sums of each arm's Hajek weight h_i (ATE, EY1, EY0: w/g_hat(A|W); ATT: w for
              the treated, w g_hat/(1 - g_hat) for the controls)
  H1, H0      cluster sums of h_i^2             Qc  cluster sums of curve^2
and the scalars D1 stored (`family.components`: variances, counts, I, rho, rej, fp), psi, truth,
the library's variance, df, floor and label.

  PYTHONPATH=<cleverly 7fec4e78>/src python cand5.py OUTDIR R cell [cell ...] [--start A]

writes OUTDIR/<cell>.pkl (a list of per-replicate dicts). `rank5.py` reads them.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import pickle
import sys
import warnings

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "d1"))
import cells as C  # noqa: E402
import d1 as D  # noqa: E402
import family as F  # noqa: E402

D.SEED_PREFIX = "fable:"
TRUTHS = D.load_truths()


def one(cell, rep):
    rng = np.random.default_rng(D.seed_seq(cell["name"], rep))
    d, cov, cl, w = D.point_draw(cell, rng)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        r = D.fit_point(cell, d, cov, rep)
    inputs = D.point_inputs(cell, r, d, cl, w)
    A = d["A"].to_numpy().astype(bool)
    n = A.size; J = int(cl.max()) + 1
    lo = 5 / (np.sqrt(n) * np.log(n))                      # the library's "auto" g bound
    g1 = np.clip(np.asarray(r.nuisance.propensity.values)[:, 1], lo, 1 - lo)
    bc = lambda x: np.bincount(cl, x, minlength=J)         # noqa: E731
    out = {}
    for name, inp in inputs.items():
        e = r[name]; lib = D._lib_row(e)
        comp = F.components(**inp)
        ic = inp["ic"]
        if name == "att":
            h = np.where(A, w, w * g1 / (1 - g1)); P = np.zeros(n)
        else:
            h = np.where(A, w / g1, w / (1 - g1))
            if name == "ey1":
                h = np.where(A, h, 0.0)
            if name == "ey0":
                h = np.where(A, 0.0, h)
            P = inp["v3a_parts"][2][0]
        R = ic - P
        out[name] = dict(psi=lib["psi"], truth=TRUTHS[cell["law"].removeprefix("jk1_")][name], lib_var=lib["lib_var"],
                         lib_df=lib["lib_df"], lib_label=lib["lib_label"], floor=lib["lib_floor"],
                         var=comp["var"], K=comp["K"], I=comp["I"], rho=comp["rho"], rej=comp["rej"], fp=comp["fp"],
                         n=np.bincount(cl, minlength=J).astype(np.int32), W=bc(w).astype(np.float32),
                         S1=bc(R * A), S0=bc(R * ~A), P=bc(P), M1=bc(h * A), M0=bc(h * ~A),
                         H1=bc(h * h * A), H0=bc(h * h * ~A), Qc=bc(ic * ic),
                         n1=bc(A.astype(float)).astype(np.int32))
    return out


if __name__ == "__main__":
    args = sys.argv[1:]
    start = 0
    if "--start" in args:
        i = args.index("--start"); start = int(args[i + 1]); del args[i:i + 2]
    outdir, R, names = args[0], int(args[1]), args[2:]
    os.makedirs(outdir, exist_ok=True)
    for nm in names:
        cell = C.BY_NAME[nm]
        reps = []
        for i in range(start, start + R):
            try:
                reps.append(one(cell, i))
            except Exception as ex:  # counted, as D1 counts them
                reps.append({"error": f"{type(ex).__name__}: {str(ex)[:200]}"})
        path = os.path.join(outdir, f"{nm}.pkl" if start == 0 else f"{nm}.{start}.pkl")
        with open(path, "wb") as fh:
            pickle.dump(reps, fh)
        print("done", nm, len(reps), file=sys.stderr, flush=True)
