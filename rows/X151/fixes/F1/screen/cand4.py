"""X151-F1 rev 4 oracle screen: an ICC-aware reference df on D1's own laws.

The data are D1's (`../d1/d1.py: point_draw`, the implemented `iid`, `re`, `re+` and `cvp` laws,
binary outcome). The curve is the efficient influence curve at the true marginal nuisances:
`g` is the law's propensity and `Q(a, W)` the outcome regression averaged over the cluster
effects (Gauss-Hermite), which is what the library's cluster-blind learners converge to. So the
screen isolates the variance, count and reference df from nuisance estimation. Every candidate's
components are D1's own code (`../d1/family.py: components`); the reference-df modes are the
rev 4 additions:

  ""   today's convention: t(K - 2) with K the label count;
  "r"  t(min(K - 2, df_IK)), df_IK = Krho_ik - 1, the Satterthwaite df of V3 under the
       random-effects working model with the curve's ANOVA ICC (Imbens and Kolesar's K_IK);
  "rT" "r" only when the one-way ANOVA F test of the curve across clusters rejects at 0.001;
  "rL" "rT", and the label also reads min(K, Krho_ik).

  python cand4.py R [cells...]     writes cand4.pkl (per cell: per-replicate arrays)
"""
import os
import pickle
import sys
import zlib

import numpy as np
from numpy.polynomial.hermite_e import hermegauss
from scipy import stats

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "d1"))
import cells as C  # noqa: E402
import d1 as D  # noqa: E402
import family as F  # noqa: E402

TRUTHS = D.load_truths()
Z, WZ = hermegauss(16)
WZ = WZ / WZ.sum()
ESTIMANDS = ("ate", "ey1", "ey0")


def qbar(law, a, W):
    lq = D._lq(a, W)
    if law in ("iid", "cvp"):
        return D.expit(lq)
    if law == "re":
        return sum(wk * D.expit(lq + C.TAU * zk) for zk, wk in zip(Z, WZ))
    if law == "re+":
        p = C.RE_PLUS
        out = np.zeros_like(lq)
        for z1, w1 in zip(Z, WZ):
            b0 = p["tau0"] * z1
            for z2, w2 in zip(Z, WZ):
                out += w1 * w2 * D.expit(lq + b0 + a * (p["lam"] * b0 + p["tau1"] * z2))
        return out
    raise ValueError(law)


def anova_p(ic, cl, m):
    """One-way ANOVA F test of the curve's cluster means (rev 4's pretest)."""
    J = m.size; n = m.sum()
    if J < 2 or n - J < 1:
        return 1.0
    tot = np.bincount(cl, ic, minlength=J)
    msb = np.sum(tot ** 2 / m - 0) - tot.sum() ** 2 / n
    msw = (np.sum(ic ** 2) - np.sum(tot ** 2 / m)) / (n - J)
    msb = msb / (J - 1)
    return float(stats.f.sf(msb / msw, J - 1, n - J)) if msw > 0 else 0.0


def one(cell, rep):
    rng = np.random.default_rng(np.random.SeedSequence([zlib.crc32(("cand4:" + cell["name"]).encode()), rep]))
    d, cov, cl, w = D.point_draw(cell, rng)
    W = d[list(D.COV)].to_numpy(); A = d["A"].to_numpy().astype(bool); Y = d["Y"].to_numpy()
    law = cell["law"]
    g = D._clip(D.expit(D._lin(W) + d["v"].to_numpy())) if law == "cvp" else D.g_true(W)
    Q1, Q0 = qbar(law, 1, W), qbar(law, 0, W)
    m = np.bincount(cl)
    out = {}
    for e in ESTIMANDS:
        r1 = A / g * (Y - Q1); r0 = (~A) / (1 - g) * (Y - Q0)
        plug, res = {"ate": (Q1 - Q0, r1 - r0), "ey1": (Q1, r1), "ey0": (Q0, -r0)}[e]
        phi = plug + res; psi = phi.mean(); ic = phi - psi
        P = plug - psi; R = ic - P
        comp = F.components(ic=ic, cl=cl, w=w, centring=w, arms=[A, ~A], tests=[A],
                            v3a_parts=[(R * A, w * A), (R * ~A, w * ~A), (P, w)])
        out[e] = dict(psi=psi, truth=TRUTHS[law][e], var=comp["var"], K=comp["K"], I=comp["I"],
                      rho=comp["rho"], fp=anova_p(ic, cl, m), J=comp["J"])
    return out


NAMES = ["re+_fewlarge", "re+_giant0.3", "re_fewlarge", "re_tenlarge", "re_giant0.3", "re_lnorm1_J30",
         "iid_fewlarge", "iid_giant0.1", "iid_giant0.3", "iid_slack10", "iid_tenlarge", "iid_lnorm1_J30",
         "iid_lnorm1.5_J50", "iid_floor9", "iid_floor10", "iid_equal100", "re_equal100", "cvp_equal12x15"]

if __name__ == "__main__":
    R = int(sys.argv[1]) if len(sys.argv) > 1 else 1000
    names = sys.argv[2:] or NAMES
    res = {}
    if os.path.exists("cand4.pkl"):
        res = pickle.load(open("cand4.pkl", "rb"))
    for nm in names:
        cell = C.BY_NAME[nm]
        reps = [one(cell, i) for i in range(R)]
        res[nm] = {e: {k: np.array([r[e][k] for r in reps]) for k in reps[0][e]} for e in ESTIMANDS}
        print("done", nm, file=sys.stderr, flush=True)
        pickle.dump(res, open("cand4.pkl", "wb"))
