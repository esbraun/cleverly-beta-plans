"""Rev 5: the derived correction on the shipped interval, and the rev 5 rule read on D3 (EXPLORATORY).

Correction (section 6b): variance x (1 + (2 + b) / vs) and reference t(vs - 1), with vs the
bounding arm's variance-share count. b = 0 is the derived form (HC3 leverage of the fluctuation
plus the count's degrees of freedom); b > 0 is an empirical learner allowance. The corrected
interval is read by scaling the shipped interval's two half-widths by the ratio of the corrected
multiplier to z (the shipped rule's range-logit, MOVER and skew-t shapes are kept).

The rev 5 rule (section 6b) is applied to D3 phase A, gated set of d3/routed.json, which the
rev 5 design has already viewed: these readings choose nothing; the fresh run does.
"""
from __future__ import annotations

import json
import sys

import numpy as np
import pandas as pd
from scipy import stats

sys.path.insert(0, ".")
from r5_common import Z, load  # noqa: E402

D3 = "/home/user/cleverly-beta-plans/rows/X151/fixes/F5/d3"
CONTROL = ["ct_equal100", "iid_equal100"]
TAU, RTAU, FWER = 0.935, 0.94, 0.01


def mult(b, vs, level=0.95):
    vs = np.maximum(vs, 1.0)
    return np.sqrt(1 + (2 + b) / vs) * stats.t.ppf(1 - (1 - level) / 2, np.maximum(vs - 1, 1.0))


def cov(d, k):
    return (d.truth >= d.psi - (d.psi - d.lo) * k) & (d.truth <= d.psi + (d.hi - d.psi) * k)


def cp_lower(x, n, a=0.01):
    return stats.beta.ppf(a, x, n - x + 1) if x > 0 else 0.0


def main():
    df = load()
    df = df[np.isfinite(df.c_vs) & (df.se > 0)].reset_index(drop=True)
    routed = json.load(open(f"{D3}/routed.json"))
    gated = {tuple(x) for x in routed["gated"]}
    df["gated"] = [(c, e) in gated for c, e in zip(df.cell, df.est)]
    out = open("out/r5_theory.txt", "w")
    P = lambda *a: print(*a, file=out)
    P("EXPLORATORY: D3 phase A (viewed). Shipped interval scaled by the corrected multiplier / z.\n")
    rng = np.random.default_rng(20261211)
    for b in (0, 1, 2, 3):
        k = mult(b, df.c_vs.values) / Z
        df["cv"] = cov(df, k).values
        df["hw"] = (df.hi - df.lo) * k / 2
        P(f"################ b = {b}")
        rows = []
        for F in (10, 15, 20, 25, 30, 40):
            s = df[df.gated & (df.c_vs >= F)]
            g = s.groupby(["cell", "est"])
            t = g.cv.agg(["size", "sum", "mean"])
            t = t[t["size"] >= 200]
            pv = stats.binom.cdf(t["sum"], t["size"], TAU)
            # effective SE ratio: mean half-width / z over sd(psi), bootstrap SE (500 resamples)
            rp = []
            for key, d in g:
                if len(d) < 200:
                    continue
                hw, ps = d.hw.values / Z, d.psi.values
                r = hw.mean() / ps.std(ddof=1)
                idx = rng.integers(0, len(d), (500, len(d)))
                bs = hw[idx].mean(1) / ps[idx].std(1, ddof=1)
                rp.append(stats.norm.cdf((r - RTAU) / bs.std(ddof=1)))
            allp = np.sort(np.concatenate([pv, rp]))
            m = len(allp)
            holm = int(np.sum(np.cumprod(allp <= FWER / (m - np.arange(m)))))
            band = []
            for lo_, hi_ in ((F, 2 * F), (2 * F, 4 * F), (4 * F, 1e9)):
                for grp, d in s[(s.c_vs >= lo_) & (s.c_vs < hi_)].groupby("grp"):
                    if len(d) >= 400:
                        band.append((grp, lo_, len(d), d.cv.mean(), cp_lower(d.cv.sum(), len(d))))
            bfail = [x for x in band if x[3] < 0.945 or x[4] < 0.935]
            ctl = df[df.cell.isin(CONTROL)]
            share = ctl.groupby("est").c_vs.apply(lambda v: (v >= F).mean()).min()
            cw = (k[df.cell.isin(CONTROL).values])
            rows.append({"F": F, "cells": len(t), "min_cell": t["mean"].min(),
                         "n<.935": int((t["mean"] < 0.935).sum()),
                         "n_cp99<.92": int(sum(cp_lower(x, n) < 0.92 for x, n in zip(t["sum"], t["size"]))),
                         "holm_rej": holm, "m": m, "band_fail": len(bfail),
                         "ctl_share": share, "ctl_w_med": np.median(cw), "ctl_w_p90": np.quantile(cw, .9)})
            if F == 20:
                P("cells under 0.935 at F = 20 (gated):")
                P(t[t["mean"] < 0.935].join(g.c_vs.median().rename("vs")).to_string(float_format=lambda x: f"{x:.3f}"))
                P("bands at F = 20 (group, band start, n, coverage, CP99 lower):")
                for x in band:
                    P(f"  {x[0]:9s} {x[1]:>5} {x[2]:>7} {x[3]:.4f} {x[4]:.4f}")
        P(pd.DataFrame(rows).to_string(index=False, float_format=lambda x: f"{x:.3f}"))
        P("")
    out.close()


if __name__ == "__main__":
    main()
