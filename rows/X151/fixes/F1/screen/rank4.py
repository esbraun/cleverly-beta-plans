"""X151-F1 rev 4: read cand4.pkl (oracle) or a D1 pilot directory (library fits) for the
reference-df modes of plan section 3.

  python rank4.py cand4.pkl                  the oracle screen
  python rank4.py --pilot DIR                 d1.py unit files (pilot runs; F test from rho)
"""
import glob
import json
import math
import os
import pickle
import sys

import numpy as np
from scipy import stats

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "d1"))
import cells as C  # noqa: E402
import family as F  # noqa: E402

FLOORS = {"ate": 9, "ey1": 15, "ey0": 15}
KI = {k: i for i, k in enumerate(F.KCOLS)}
VI = {v: i for i, v in enumerate(F.VARIANCES)}
SHOW = [("V0", "raw", ""), ("V3tc", "Ktest_css", ""), ("V3tc", "Ktest_css", "r"), ("V3tc", "Ktest_css", "rT"),
        ("V3tc", "Ktest_css", "rL"), ("V3tc", "Krho_ik", ""), ("V3tc", "KA_css", "")]


def read(var, K, infl, fp, floor, V, Kn, mode):
    """Vectorised readout over replicates: (label count, supported, critical value, se)."""
    cond = V.endswith("c") and V != "V0"
    base = V[:-1] if cond else V
    v = var[:, VI[base]]
    kl = K[:, F.count_column(V, Kn)].copy()
    kik = K[:, KI["Krho_ik_V3"]]
    use = np.zeros(len(v), bool) if mode == "" else (np.ones(len(v), bool) if mode == "r" else fp < 0.001)
    if mode == "rL":
        kl = np.where(use, np.minimum(kl, kik), kl)
    kr = np.floor(kl + 0.5)
    df = kl - 2
    dik = kik - 1
    df = np.where(use, np.minimum(df, dik), df)
    tref = (kr < 40) | (use & (np.floor(kik + 0.5) < 40))
    withheld = (kr < 3) | ~np.isfinite(v) | (df < 1)
    sup = (kr >= floor) & ~withheld
    if cond:
        sup &= infl <= F.I_MAX
    crit = np.where(tref, stats.t.ppf(0.975, np.maximum(df, 1e-6)), stats.norm.ppf(0.975))
    crit = np.where(withheld, np.nan, crit)
    return kl, sup, crit, np.sqrt(v)


def summarise(tag, arrs):
    """arrs: dict estimand -> dict(psi, truth, var, K, I, fp)."""
    for e, a in arrs.items():
        floor = FLOORS[e]
        err = a["psi"] - a["truth"]
        lab0 = read(a["var"], a["K"], a["I"], a["fp"], floor, "V0", "raw", "")[1]
        base_w = None
        line = []
        for V, Kn, mode in SHOW:
            kl, sup, crit, se = read(a["var"], a["K"], a["I"], a["fp"], floor, V, Kn, mode)
            cov = np.where(np.isnan(crit), False, np.abs(err) <= crit * se)
            ratio = math.sqrt(np.nanmean(se ** 2)) / np.std(a["psi"])
            hw = np.nanmedian((crit * se)[sup]) / np.std(a["psi"]) if sup.any() else np.nan
            line.append(f"{V}/{Kn[:-4] if Kn != 'raw' else 'raw'}/{mode or '-'}: sup {sup.mean():.2f} "
                        f"cov {cov.mean():.3f} covS {cov[sup].mean() if sup.any() else float('nan'):.3f} "
                        f"w {hw:.2f} lab= {np.mean(sup == lab0):.3f}")
        print(f"== {tag} {e}  n={len(err)} K~{np.median(a['K'][:, KI['Ktest_css']]):.1f} "
              f"Krho_ik~{np.median(a['K'][:, KI['Krho_ik_V3']]):.1f} rho~{np.median(a['rho']):.3f} "
              f"F-rej {np.mean(a['fp'] < 0.001):.3f} SEratio(V3t) {math.sqrt(np.nanmean(a['var'][:, VI['V3t']])) / np.std(a['psi']):.3f}")
        for s in line:
            print("    " + s)


def pilot_arrays(d):
    out = {}
    for cdir in sorted(glob.glob(os.path.join(d, "*"))):
        name = os.path.basename(cdir); cell = C.BY_NAME[name]
        fs = sorted(glob.glob(os.path.join(cdir, "*.npz")))
        if not fs:
            continue
        Z = [np.load(f, allow_pickle=False) for f in fs]
        cat = lambda k: np.concatenate([z[k] for z in Z])  # noqa: E731
        J = cat("J"); rho = cat("rho")
        # the ANOVA F statistic from the truncated ICC: F = (1 + (n0 - 1) rho) / (1 - rho) (fixed
        # designs only: n0 from the design's sizes); rho = 0 (F <= 1) never rejects
        sz = D_sizes(cell)
        n = sz.sum(); Jd = sz.size; n0 = (n - np.sum(sz ** 2) / n) / (Jd - 1)
        Fst = (1 + (n0 - 1) * rho) / (1 - rho)
        fp = stats.f.sf(Fst, Jd - 1, n - Jd)
        arrs = {}
        for j, e in enumerate(cell["estimands"]):
            if e not in FLOORS:
                continue
            ok = np.isfinite(cat("psi")[:, j])
            arrs[e] = dict(psi=cat("psi")[ok, j], truth=cat("truth")[ok, j], var=cat("var")[ok, j], K=cat("K")[ok, j],
                           I=cat("I")[ok, j], fp=fp[ok, j], rho=rho[ok, j])
        out[name] = arrs
    return out


def D_sizes(cell):
    import d1 as D
    return D.sizes(cell["design"], np.random.default_rng(0)).astype(float)


if __name__ == "__main__":
    if sys.argv[1] == "--pilot":
        for name, arrs in pilot_arrays(sys.argv[2]).items():
            summarise("pilot " + name, arrs)
    else:
        res = pickle.load(open(sys.argv[1], "rb"))
        for name, arrs in res.items():
            summarise("oracle " + name, arrs)
