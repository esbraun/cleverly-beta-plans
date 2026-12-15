"""Rev 5: operating characteristics of the fresh-run selection rule (coverage parts), plug-in from D3.

EXPLORATORY: the plug-in truths are D3 phase A's (viewed) corrected coverages per gated
cell-estimand and vs bin. Rules simulated: rule 1' coverage tests (Binomial, H0 coverage >= 0.935,
Holm at FWER 0.01 over 2 x bins tests, the SE-ratio p-values counted in m but not simulated, which
makes a pass slightly easier to reach than the full rule when an SE ratio is low); rule 2' (per group, vs
bands [F, 2F), [2F, 4F), [4F, inf); a band under 400 merges into the band below it, a group with no
band of 400 is unresolved; Holm at FWER 0.01 over the bands' one-sided Binomial tests of H0
coverage >= 0.95, and every band's point >= 0.94); rule 3' share (vs >= F in
>= 0.99 of 2000 control fits per estimand). Selection: smallest b, then smallest F.
Scenarios: "plug-in" (D3 rates), "calibrated" (every bin 0.95, control shares 1), "D3 - 0.005"
(every bin rate 0.005 lower).
"""
from __future__ import annotations

import json
import os
import sys

import numpy as np
from scipy import stats

sys.path.insert(0, ".")
from r5_common import Z, load  # noqa: E402

D3 = "/home/user/cleverly-beta-plans/rows/X151/fixes/F5/d3"
BS, FS = (0, 1, 2, 3, 4), (10, 15, 20, 25)
TAU, NSIM = float(os.environ.get("R5_TAU", "0.935")), 2000
SUFFIX = "" if TAU == 0.935 else f"_tau{round(TAU * 100)}"
if TAU != 0.935:
    BS = (0, 1, 2, 3, 4, 6, 8)


def main():
    df = load()
    df = df[np.isfinite(df.c_vs) & (df.se > 0)].reset_index(drop=True)
    gated = {tuple(x) for x in json.load(open(f"{D3}/routed.json"))["gated"]}
    df["gated"] = [(c, e) in gated for c, e in zip(df.cell, df.est)]
    ctl = df[df.cell.isin(["ct_equal100", "iid_equal100"])]
    rng = np.random.default_rng(20261212)
    out = open(f"out/r5_oc{SUFFIX}.txt", "w")
    P = lambda *a: print(*a, file=out)
    P(__doc__)
    P(f"Rule 1' null coverage TAU = {TAU}; b grid {BS}.\n")
    spec = {}
    for b in BS:
        k = np.sqrt(1 + (2 + b) / np.maximum(df.c_vs, 1)) * stats.t.ppf(0.975, np.maximum(df.c_vs - 1, 1)) / Z
        cv = ((df.truth >= df.psi - (df.psi - df.lo) * k) & (df.truth <= df.psi + (df.hi - df.psi) * k)).values
        for F in FS:
            s = df[df.gated & (df.c_vs >= F)].assign(cv=cv[(df.gated & (df.c_vs >= F)).values])
            s["band"] = np.digitize(s.c_vs, [2 * F, 4 * F])
            bins = s.groupby(["cell", "est", "band"]).agg(n=("cv", "size"), p=("cv", "mean"), grp=("grp", "first"))
            bins = bins[bins.n >= 200]
            share = ctl.groupby("est").c_vs.apply(lambda v: (v >= F).mean()).values
            spec[(b, F)] = (bins.reset_index(), share)
    for scen in ("plug-in", "calibrated", "D3 - 0.005"):
        sel = {}
        passp = {}
        for (b, F), (bins, share) in spec.items():
            n = bins.n.values
            p = {"plug-in": bins.p.values, "calibrated": np.full(len(n), 0.95),
                 "D3 - 0.005": bins.p.values - 0.005}[scen].clip(0, 1)
            sh = share if scen != "calibrated" else np.ones_like(share)
            X = rng.binomial(n, p, (NSIM, len(n)))
            pv = stats.binom.cdf(X, n, TAU)
            m = 2 * len(n)
            ps = np.sort(pv, axis=1)
            thr = 0.01 / (m - np.arange(len(n)))
            r1 = ~(ps[:, 0] <= thr[0])  # Holm rejects iff the smallest p is below 0.01/m
            r2 = np.ones(NSIM, bool)
            unres = np.zeros(NSIM, bool)
            bandp = []
            for grp, gb in bins.groupby("grp"):
                cols = {bd: np.asarray([bins.index.get_loc(i) for i in gb.index[gb.band == bd]]) for bd in sorted(gb.band.unique())}
                merged, carry = [], None
                for bd in sorted(cols, reverse=True):
                    ii = cols[bd] if carry is None else np.concatenate([cols[bd], carry])
                    if n[ii].sum() < 400:
                        carry = ii
                    else:
                        merged.append(ii)
                        carry = None
                if carry is not None:
                    if merged:
                        merged[-1] = np.concatenate([merged[-1], carry])
                    else:
                        unres |= True
                        continue
                for ii in merged:
                    nb = n[ii].sum()
                    xb = X[:, ii].sum(1)
                    r2 &= xb / nb >= 0.94
                    bandp.append(stats.binom.cdf(xb, nb, 0.95))
            if bandp:
                bp = np.sort(np.column_stack(bandp), axis=1)
                mb = bp.shape[1]
                rej = np.zeros(NSIM, bool)
                alive = np.ones(NSIM, bool)
                for j in range(mb):
                    hit = alive & (bp[:, j] <= 0.01 / (mb - j))
                    rej |= hit
                    alive &= hit
                r2 &= ~rej
            ctlx = rng.binomial(2000, sh, (NSIM, len(sh)))
            r3 = (ctlx >= 0.99 * 2000).all(1)
            passp[(b, F)] = r1 & r2 & r3 & ~unres
        P(f"== scenario {scen}: pass probability of each (b, F)")
        P("      " + "".join(f"F={F:<7}" for F in FS))
        for b in BS:
            P(f"b={b}:  " + "".join(f"{passp[(b, F)].mean():<9.3f}" for F in FS))
        chosen = np.full(NSIM, "review", dtype=object)
        done = np.zeros(NSIM, bool)
        for b in BS:
            for F in FS:
                hit = passp[(b, F)] & ~done
                chosen[hit] = f"b={b},F={F}"
                done |= hit
        vals, cnt = np.unique(chosen, return_counts=True)
        P("selected: " + ", ".join(f"{v} {c / NSIM:.3f}" for v, c in sorted(zip(vals, cnt), key=lambda x: -x[1])))
        P("")
    out.close()


if __name__ == "__main__":
    main()
