"""Rev 5.1, major 1: the cluster-level count vs_cl of D3's clustered cells, regenerated from seeds.

D3 stored row counts only, but every D3 replicate is reproducible: `d3.rep_seeds(cell, rep)` gives
the data generator and `d3laws.draw` the frame and the true propensity. This probe redraws every
phase A replicate of the clustered (`id`) cells, clips the true propensity to that replicate's
stored bounds (`lb`/`ub` per arm, `lbc` for the ATT), and computes per arm the row count
vs = (sum h^2)^2 / sum h^4 and the cluster count vs_cl = (sum h^2)^2 / sum_g (sum_{i in g} h_i^2)^2
on the true g. It checks that the regenerated true-g row count equals the stored `t_vs_*`, then
writes the per-replicate ratio vs_cl / vs (true g) so the offline readings can approximate the
fitted cluster count as vs_fit x (t_vs_cl / t_vs). Fits nothing. EXPLORATORY (D3 is viewed data).

  .venv/bin/python r51_cl.py      # writes out/r51_cl.txt and out/r51_cl_ratio.csv.gz
"""
from __future__ import annotations

import json
import os
import sys
from multiprocessing import Pool

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
D3 = os.path.join(HERE, "..", "d3")
sys.path.insert(0, D3)
sys.path.insert(0, HERE)
import d3  # noqa: E402
import d3laws as L  # noqa: E402
from r5_common import PKL  # noqa: E402

OUT = os.path.join(HERE, "out")
CELLS = {c["name"]: c for c in json.load(open(os.path.join(D3, "cells.json")))}
TRUTHS = {n: L.law_truths(c["law"]) for n, c in CELLS.items()}
IDCELLS = [n for n, c in CELLS.items() if c["id"] and c["phase"] == "A" and not n.startswith("BOOT")]


def _vs(h, cl):
    if h.size == 0:
        return np.nan, np.nan
    s2 = (h ** 2).sum()
    g = np.bincount(cl, weights=h ** 2)
    return float(s2 ** 2 / (h ** 4).sum()), float(s2 ** 2 / (g ** 2).sum())


_GH = np.polynomial.hermite_e.hermegauss(20)


def _qtrue(cell, a, d):
    """True outcome regression E[Y | A=a, W, v] of the cell's law (a cluster intercept integrated out)."""
    W = d[list(L.COV)].to_numpy()
    law = cell["law"]
    if law["type"] == "d2" and L._d2()["cells"][law["d2"]]["law"] == "ct":
        C2 = L._d2()["C"]; x, wt = _GH; wt = wt / wt.sum()
        base = L._lq(a, W) + C2.CT_BETA * d["v"].to_numpy()
        return (wt[None, :] * L.expit(base[:, None] + C2.TAU * x[None, :])).sum(1)
    return L.Q_bin(a, W)


def _share(res_arm, plug, cl):
    """Shares of the cluster-summed influence-function variance carried by each arm residual term."""
    tot = sum(res_arm) + plug
    T = (np.bincount(cl, weights=tot) ** 2).sum()
    return [float((np.bincount(cl, weights=r) ** 2).sum() / T) for r in res_arm]


def one(args):
    name, rep, lb, ub, lbc, ubc = args
    cell = CELLS[name]
    rng, _ = d3.rep_seeds(name, rep)
    d, cov, P, arms = L.draw(cell, rng)
    A = d["A"].to_numpy().astype(float)
    w = d["w"].to_numpy().astype(float)
    cl = pd.factorize(d["cl"])[0]
    T = np.clip(P, lb, ub)
    out = {"cell": name, "rep": rep}
    for j, a in enumerate(arms):
        m = A == a
        out[f"t_vs_a{j}"], out[f"t_vscl_a{j}"] = _vs(w[m] / T[m, j], cl[m])
    if len(arms) == 2:
        Tc = np.clip(P, lbc, ubc)
        m = A == arms[0]
        out["t_vs_att"], out["t_vscl_att"] = _vs(w[m] * Tc[m, 1] / Tc[m, 0], cl[m])
        # arm-residual shares of the cluster-summed IC on the true nuisances (rev 5.1 count c = vs_cl / s)
        Y = d["Y"].to_numpy(); tr = TRUTHS[name]
        q1, q0 = _qtrue(cell, 1.0, d), _qtrue(cell, 0.0, d)
        r1 = w * (A == 1) / T[:, 1] * (Y - q1); r0 = w * (A == 0) / T[:, 0] * (Y - q0)
        out["s_a1"], = _share([r1], w * (q1 - tr["ey1"]), cl)
        out["s_a0"], = _share([r0], w * (q0 - tr["ey0"]), cl)
        out["s_ate_a1"], out["s_ate_a0"] = _share([r1, -r0], w * (q1 - q0 - tr["ate"]), cl)
        p = (w * A).sum() / w.sum()
        rc = -w * (A == 0) * Tc[:, 1] / Tc[:, 0] * (Y - q0) / p
        out["s_att"], = _share([rc], w * A * (Y - q0 - tr["att"]) / p, cl)
    return out


def main():
    df = pd.read_pickle(PKL)
    df = df[df.cell.isin(IDCELLS) & df.boot_se.isna() & df.err.isna()]
    first = df.groupby(["cell", "rep"]).first().reset_index()
    # bounds: lb/lbc stored; the upper bound is 1 - lb (symmetric bounds, d3 counts())
    jobs = [(r.cell, int(r.rep), r.lb, 1 - r.lb, r.lbc, 1 - r.lbc) for r in first.itertuples()]
    with Pool(4) as p:
        res = pd.DataFrame(p.map(one, jobs, chunksize=200))
    chk = res.merge(first[["cell", "rep", "t_vs_a0", "t_vs_a1", "t_vs_att"]], on=["cell", "rep"],
                    suffixes=("", "_stored"))
    L_ = ["r51_cl: cluster count vs_cl on the true g, D3 phase A clustered cells (seed-regenerated)"]
    for a in ("a0", "a1", "att"):
        x, y = chk[f"t_vs_{a}"], chk[f"t_vs_{a}_stored"]
        ok = np.isfinite(x) & np.isfinite(y)
        L_.append(f"check t_vs_{a}: {ok.sum()} replicates, max relative difference regenerated vs stored "
                  f"{np.nanmax(np.abs(x[ok] / y[ok] - 1)):.2e}")
    L_.append("")
    L_.append(f"{'cell':16} {'arm':4} {'row vs med':>10} {'vs_cl med':>10} {'vs_cl p10':>10} {'vs_cl p1':>9} {'ratio med':>9}")
    for name in IDCELLS:
        r = res[res.cell == name]
        for a in ("a1", "a0", "att"):
            if f"t_vs_{a}" not in r or r[f"t_vs_{a}"].isna().all():
                continue
            v, c = r[f"t_vs_{a}"], r[f"t_vscl_{a}"]
            L_.append(f"{name:16} {a:4} {v.median():10.1f} {c.median():10.1f} {c.quantile(.1):10.1f} "
                      f"{c.quantile(.01):9.1f} {(c / v).median():9.3f}")
    L_.append("")
    L_.append("arm-residual share s of the cluster-summed IC variance (true nuisances) and the share count vs_cl / s")
    L_.append(f"{'cell':16} {'est':4} {'s med':>7} {'vs_cl/s med':>11} {'p10':>7} {'p1':>7}")
    for name in IDCELLS:
        r = res[res.cell == name]
        cnt = {"ey1": r.t_vscl_a1 / r.s_a1, "ey0": r.t_vscl_a0 / r.s_a0, "att": r.t_vscl_att / r.s_att,
               "ate": 1.0 / (r.s_ate_a1 / r.t_vscl_a1 + r.s_ate_a0 / r.t_vscl_a0)}
        sh = {"ey1": r.s_a1, "ey0": r.s_a0, "att": r.s_att, "ate": r.s_ate_a1 + r.s_ate_a0}
        for e, c in cnt.items():
            L_.append(f"{name:16} {e:4} {sh[e].median():7.3f} {c.median():11.1f} {c.quantile(.1):7.1f} {c.quantile(.01):7.1f}")
    keep = ["cell", "rep"] + [f"t_vscl_{a}" for a in ("a0", "a1", "att")] + [f"t_vs_{a}" for a in ("a0", "a1", "att")] + ["s_a0", "s_a1", "s_att", "s_ate_a0", "s_ate_a1"]
    res[keep].round(5).to_csv(os.path.join(OUT, "r51_cl_ratio.csv.gz"), index=False)
    open(os.path.join(OUT, "r51_cl.txt"), "w").write("\n".join(L_) + "\n")
    print("\n".join(L_))


if __name__ == "__main__":
    main()
