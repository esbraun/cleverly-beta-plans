"""Rev 5 offline comparison of variance corrections and vs label floors (EXPLORATORY: D3 phase A, viewed).

Candidates, each applied to every fit (a smooth correction cannot be switched on by a count):
  scale(c)      se * sqrt(1 + c / vs), normal reference
  tdf(a)        se unchanged, t reference with df = a * vs
  hc3t          se * sqrt(1 + 2 / vs), t(vs - 1)   [theory only, no fitted constant]
  hc2t          se * sqrt(1 + 1 / vs), t(vs)       [theory only]
  hc3t+c(b)     se * sqrt(1 + (2 + b) / vs), t(vs - 1); b fitted
Constants are fitted to pooled 0.95 coverage of training-half fits with F_LOW <= vs < 150, on
alternate halves of the sorted cell list, and read on the other half (held out) and on all cells.
Then label-only floors on vs alone are read (rows with vs < F withdrawn, no correction).
"""
from __future__ import annotations

import sys

import numpy as np
import pandas as pd
from scipy import optimize, stats

sys.path.insert(0, ".")
import os  # noqa: E402

import r5_common  # noqa: E402
from r5_common import Z, load  # noqa: E402

SHIPPED = os.environ.get("R5_SHIPPED_CI") == "1"
_DF = {}


def covered(e, se, q=Z):
    """Normal-z coverage on se, or (R5_SHIPPED_CI=1) the shipped interval's two half-widths scaled by q / Z."""
    if not SHIPPED:
        return r5_common.covered(e, se, q)
    d = _DF["d"]
    key = len(e)
    lo, hi, psi, tr = _DF[key]
    k = np.asarray(q) / Z
    return (tr >= psi - (psi - lo) * k) & (tr <= psi + (hi - psi) * k)

LV = {0.90: stats.norm.ppf(0.95), 0.95: Z, 0.99: stats.norm.ppf(0.995)}
BINS = [0, 15, 20, 30, 50, 100, 200, 1e9]
CONTROL = ["ct_equal100", "iid_equal100"]
TRUNC = ("L0.01_", "S0.01_")


def factor(kind, p, vs, level):
    vs = np.maximum(vs, 1.0)
    a = 1 - (1 - level) / 2
    if kind == "scale":
        return np.sqrt(1 + p / vs) * stats.norm.ppf(a)
    if kind == "tdf":
        return stats.t.ppf(a, np.maximum(p * vs, 1.0))
    if kind == "hc3t":
        return np.sqrt(1 + (2 + p) / vs) * stats.t.ppf(a, np.maximum(vs - 1, 1.0))
    if kind == "hc2t":
        return np.sqrt(1 + 1 / vs) * stats.t.ppf(a, vs)
    raise ValueError(kind)


def fit(kind, d, lo, hi):
    if kind == "hc2t":
        return 0.0
    _register(d)
    f = lambda p: covered(d.e.values, d.se.values, factor(kind, p, d.c_vs.values, 0.95)).mean() - 0.95
    flo, fhi = f(lo), f(hi)
    if flo * fhi > 0:
        return lo if abs(flo) < abs(fhi) else hi
    return optimize.brentq(f, lo, hi, xtol=1e-3)


def _register(d):
    _DF["d"] = d
    _DF[len(d)] = (d.lo.values, d.hi.values, d.psi.values, d.truth.values)


def cellread(d, q, flo):
    _register(d)
    s = d[d.c_vs >= flo].assign(cv=covered(d.e.values, d.se.values, q)[d.c_vs.values >= flo])
    g = s.groupby(["cell", "est"]).cv.agg(["size", "mean"])
    g = g[g["size"] >= 400]
    return g


def main():
    df = load()
    df = df[np.isfinite(df.c_vs) & (df.se > 0)].reset_index(drop=True)
    out = open("out/r5_correct_shippedci.txt" if SHIPPED else "out/r5_correct.txt", "w")
    P = lambda *a: print(*a, file=out)
    P("EXPLORATORY: D3 phase A (viewed). Constants fitted on one half of cells, read on the other.\n")
    cells = sorted(df.cell.unique())
    halves = {"A": set(cells[0::2]), "B": set(cells[1::2])}
    specs = [("scale", 0, 40), ("tdf", 0.02, 50), ("hc3t", -3, 40), ("hc2t", 0, 0)]
    for flo in (15, 20):
        P(f"######## F_LOW = {flo} (fits with vs < {flo} are labelled; constants fitted on {flo} <= vs < 150)")
        rows = []
        for kind, lo, hi in specs:
            for tr, te in (("A", "B"), ("B", "A")):
                dtr = df[df.cell.isin(halves[tr]) & (df.c_vs >= flo) & (df.c_vs < 150)]
                p = fit(kind, dtr, lo, hi)
                dte = df[df.cell.isin(halves[te])]
                _register(dte)
                rec = {"cand": kind, "fit_on": tr, "param": round(p, 2)}
                for lev in LV:
                    q = factor(kind, p, dte.c_vs.values, lev)
                    m = (dte.c_vs.values >= flo) & (dte.c_vs.values < 150)
                    rec[f"held{int(lev*100)}"] = covered(dte.e.values, dte.se.values, q)[m].mean()
                q = factor(kind, p, dte.c_vs.values, 0.95)
                g = cellread(dte, q, flo)
                rec["held_cells"] = len(g)
                rec["min_cell"] = g["mean"].min()
                rec["n<.935"] = int((g["mean"] < 0.935).sum())
                rec["n<.925"] = int((g["mean"] < 0.925).sum())
                rec["n>.97"] = int((g["mean"] > 0.97).sum())
                rows.append(rec)
        P(pd.DataFrame(rows).to_string(index=False, float_format=lambda x: f"{x:.3f}"))
        P("")
        # full-data constants and reads
        for kind, lo, hi in specs:
            dtr = df[(df.c_vs >= flo) & (df.c_vs < 150)]
            p = fit(kind, dtr, lo, hi)
            q = factor(kind, p, df.c_vs.values, 0.95)
            _register(df)
            cov = covered(df.e.values, df.se.values, q)
            w = q / Z
            P(f"--- {kind} fitted on all cells: param {p:.2f}")
            b = pd.cut(df.c_vs, BINS)
            t = pd.DataFrame({"cov_shipped": covered(df.e.values, df.se.values), "cov_corr": cov,
                              "width": w}).groupby(b, observed=True).agg(
                n=("cov_corr", "size"), cov_shipped=("cov_shipped", "mean"),
                cov_corr=("cov_corr", "mean"), width_med=("width", "median"))
            P(t.to_string(float_format=lambda x: f"{x:.3f}"))
            ctl = df.cell.isin(CONTROL).values
            _register(df)
            P(f"controls: width median {np.median(w[ctl]):.3f}, p90 {np.quantile(w[ctl], .9):.3f};"
              f" cov shipped {covered(df.e.values, df.se.values)[ctl].mean():.4f} -> {cov[ctl].mean():.4f}")
            g = cellread(df, q, flo)
            g0 = cellread(df, Z, flo)
            gg = g.join(g0["mean"].rename("shipped"))
            gg = gg.assign(vs_med=df[df.c_vs >= flo].groupby(["cell", "est"]).c_vs.median())
            P("worst 12 cell-estimands after correction (vs >= F_LOW):")
            P(gg.sort_values("mean").head(12).to_string(float_format=lambda x: f"{x:.3f}"))
            P("most over-covered 5:")
            P(gg.sort_values("mean").tail(5).to_string(float_format=lambda x: f"{x:.3f}"))
            P("")
    # label-only on vs
    _register(df)
    P("######## label-only on vs (no correction): rows with vs < F withdrawn")
    rows = []
    for F in (15, 20, 25, 30, 35, 40, 45, 50, 60, 80):
        g = cellread(df, Z, F)
        ctl = df[df.cell.isin(CONTROL)]
        share = ctl.groupby("est").apply(lambda s: (s.c_vs >= F).mean())
        notrunc = df[~df.cell.str.startswith(TRUNC)]
        g2 = cellread(notrunc, Z, 0)
        passing = g2[g2["mean"] >= 0.945].index
        pk = notrunc.set_index(["cell", "est"]).index.isin(passing)
        withdrawn = (notrunc.c_vs.values[pk] < F).mean()
        rows.append({"F": F, "cells": len(g), "min_cell": g["mean"].min(),
                     "n<.935": int((g["mean"] < 0.935).sum()), "n<.925": int((g["mean"] < 0.925).sum()),
                     "ctl_min_share": share.min(), "ctl_worst_est": share.idxmin(),
                     "withdrawn_from_passing_cells": withdrawn})
    P(pd.DataFrame(rows).to_string(index=False, float_format=lambda x: f"{x:.3f}"))
    out.close()


if __name__ == "__main__":
    main()
