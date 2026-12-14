"""Rev 5.2 (C2 of the confirmation of rev 5.1): r51_oc.py with the in-sample cells excluded.

Promoted unchanged from the review's scratch `oc_xf.py` (reading (ii)); it differs from
`r51_oc.py` only by dropping W, W0.16, A3 and A3_0.12 before the selection, by the output name
and by this paragraph, so it reproduces the review's figures draw for draw. The rev 5.2 declared
design (this exclusion plus the near-floor bands) is `r52_oc.py`.

Rev 5.1 docstring follows.

EXPLORATORY: the plug-in truths are D3 phase A's (viewed) corrected coverages per gated
cell-estimand and band. Declared design read here (plan 6b.3 and 6b.5, rev 5.1):

- label count c_lab = row vs of the bounding arm (ATE: minimum over arms); `sparse_arm_plugin`
  below F; the bands [F, 2F), [2F, 4F), [4F, inf) are on c_lab;
- factor count c_fac = c_lab for an unclustered fit, the cluster count vs_cl for a clustered fit
  (ATE: minimum over arms), approximated per replicate as vs_fit x (t_vs_cl / t_vs) from
  `out/r51_cl_ratio.csv.gz` (true g, seed-regenerated);
- half-width multiplier sqrt(1 + (2 + b)/c_fac) x t(c_lab - 1)/z on the shipped interval;
- routed: the declared factor count on the true bounded g has p1 >= 400 (t_ columns; for the fresh
  run the same computation on the x151-f5-d4 seeds, before any fit); everything else is gated,
  the two clustered controls included.

Rules simulated: rule 1' (per cell-estimand and band with >= 200 replicates, Binomial H0 coverage
>= TAU, Holm at FWER 0.01 over 2 x bins tests; the SE-ratio tests counted in m, not simulated);
rule 2' (per group, pooled bands, < 400 merges down, no band of 400 = unresolved; Holm at 0.01 over
one-sided Binomial tests of H0 coverage >= 0.95, and every band's 99% Clopper-Pearson lower end
>= 0.92, which replaces rev 5's point >= 0.94 clause); rule 3' (a) label share c_lab >= F in
>= 0.99 of 2000 control fits per estimand, simulated; (b) unclustered inertness, median multiplier
<= 1.02 and p90 <= 1.06 on the row count of iid_equal100 (the stand-in for the new unclustered
control), gated; and (c) the clustered controls' width, reported against a tentative cap (median
<= 1.25, p90 <= 1.75) to show what such a cap would do, not gated. (b) and (c) are deterministic
given the counts and are read, not simulated.
Selection: smallest b, then smallest F; a selection at the top of the b grid returns to review.
Scenarios: plug-in (D3 rates), calibrated (every band 0.95, shares 1), D3 - 0.005.

  .venv/bin/python r52_oc_xf.py                 # out/r52_oc_xf.txt
  R5_TAU=0.95 .venv/bin/python r52_oc_xf.py     # out/r52_oc_xf_tau95.txt (b grid to 8)
"""
from __future__ import annotations

import os
import sys

import numpy as np
import pandas as pd
from scipy import stats

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from r5_common import ARM, PAIR, Z, load  # noqa: E402

FS = (10, 15, 20, 25)
TAU, NSIM = float(os.environ.get("R5_TAU", "0.935")), 2000
SUFFIX = "" if TAU == 0.935 else f"_tau{round(TAU * 100)}"
BS = (0, 1, 2, 3, 4) if TAU == 0.935 else (0, 1, 2, 3, 4, 6, 8)
CTL = ["ct_equal100", "iid_equal100"]


def counts(df):
    r = pd.read_csv(os.path.join(HERE, "out", "r51_cl_ratio.csv.gz"))
    df = df.merge(r, on=["cell", "rep"], how="left", suffixes=("", "_r"))
    cl = df.t_vscl_a1.notna().to_numpy()
    fac = df.c_vs.to_numpy().copy(); tfac = df.c_t_vs.to_numpy().copy()
    for est, a in ARM.items():
        m = (df.est == est).to_numpy() & cl
        if f"t_vscl_{a}" in df:
            fac[m] = (df[f"vs_{a}"] * df[f"t_vscl_{a}"] / df[f"t_vs_{a}_r"])[m]
            tfac[m] = df.loc[m, f"t_vscl_{a}"]
    for est, (a, b) in PAIR.items():
        m = (df.est == est).to_numpy() & cl
        if f"t_vscl_{b}" in df:
            fa = df[f"vs_{a}"] * df[f"t_vscl_{a}"] / df[f"t_vs_{a}_r"]
            fb = df[f"vs_{b}"] * df[f"t_vscl_{b}"] / df[f"t_vs_{b}_r"]
            fac[m] = np.minimum(fa, fb)[m]
            tfac[m] = np.minimum(df[f"t_vscl_{a}"], df[f"t_vscl_{b}"])[m]
    df["c_fac"], df["t_fac"], df["clustered"] = fac, tfac, cl
    return df


def mult(c_fac, c_lab, b):
    return np.sqrt(1 + (2 + b) / np.maximum(c_fac, 1.01)) * stats.t.ppf(0.975, np.maximum(c_lab - 1, 1)) / Z


def cp_lo(x, n):
    return np.where(x > 0, stats.beta.ppf(0.005, np.maximum(x, 1e-9), n - x + 1), 0.0)


def main():
    df = load()
    df = df[np.isfinite(df.c_vs) & (df.se > 0)].reset_index(drop=True)
    df = counts(df)
    df = df[~df.cell.isin(["W", "W0.16", "A3", "A3_0.12"])].reset_index(drop=True)
    p1 = df.groupby(["cell", "est"]).t_fac.quantile(0.01)
    routed = set(p1[p1 >= 400].index)
    df["gated"] = [(c, e) not in routed for c, e in zip(df.cell, df.est)]
    ctl = df[df.cell.isin(CTL)]
    rng = np.random.default_rng(20261212)
    out = open(os.path.join(HERE, "out", f"r52_oc_xf{SUFFIX}.txt"), "w")
    P = lambda *a: print(*a, file=out)
    P(__doc__)
    P(f"Rule 1' null coverage TAU = {TAU}; b grid {BS}.")
    ng = df.groupby(["cell", "est"]).gated.first()
    P(f"cell-estimands: {len(ng)}, gated {int(ng.sum())}, routed {int((~ng).sum())}; "
      f"clustered cell-estimands gated: {int(df[df.clustered].groupby(['cell', 'est']).gated.first().sum())}")
    P("routed (declared factor count p1 >= 400 on the true g): " + ", ".join(f"{c}:{e}" for c, e in sorted(routed)))
    P("")
    P("Rule 3' (b), (c), deterministic: multiplier median / p90")
    w3 = {}
    for b in BS:
        iid = ctl[ctl.cell == "iid_equal100"]
        kb = mult(iid.c_vs, iid.c_vs, b)
        kc = mult(ctl.c_fac, ctl.c_vs, b)
        okb = np.median(kb) <= 1.02 and np.quantile(kb, 0.9) <= 1.06
        okc = all(np.median(mult(g.c_fac, g.c_vs, b)) <= 1.25 and np.quantile(mult(g.c_fac, g.c_vs, b), 0.9) <= 1.75
                  for _, g in ctl.groupby(["cell", "est"]))
        worst = max(((np.median(mult(g.c_fac, g.c_vs, b)), np.quantile(mult(g.c_fac, g.c_vs, b), 0.9), k)
                     for k, g in ctl.groupby(["cell", "est"])), key=lambda x: x[1])
        w3[b] = okb   # (c) is reported, not gated (plan 6b.5 rule 3')
        P(f"b={b}: unclustered (iid row count) {np.median(kb):.3f} / {np.quantile(kb, .9):.3f} "
          f"{'ok' if okb else 'FAIL'}; clustered controls worst p90 {worst[2]} {worst[0]:.3f} / {worst[1]:.3f} "
          f"{'within' if okc else 'over'} the tentative cap")
    P("")
    spec = {}
    for b in BS:
        k = mult(df.c_fac, df.c_vs, b)
        cv = ((df.truth >= df.psi - (df.psi - df.lo) * k) & (df.truth <= df.psi + (df.hi - df.psi) * k)).values
        for F in FS:
            m = (df.gated & (df.c_vs >= F)).values
            s = df[m].assign(cv=cv[m])
            s["band"] = np.digitize(s.c_vs, [2 * F, 4 * F])
            bins = s.groupby(["cell", "est", "band"]).agg(n=("cv", "size"), p=("cv", "mean"), grp=("grp", "first"))
            bins = bins[bins.n >= 200]
            share = ctl.groupby("est").c_vs.apply(lambda v: (v >= F).mean()).values
            spec[(b, F)] = (bins.reset_index(), share)
    P("Plug-in rates, gated clustered cell-estimands at b = 0 and 2 (F = 15, every band pooled):")
    for b in (0, 2):
        k = mult(df.c_fac, df.c_vs, b)
        cv = (df.truth >= df.psi - (df.psi - df.lo) * k) & (df.truth <= df.psi + (df.hi - df.psi) * k)
        g = df.assign(cv=cv)[df.clustered & df.gated & (df.c_vs >= 15)].groupby(["cell", "est"]).cv.agg(["mean", "size"])
        P(f" b={b}: " + ", ".join(f"{c}:{e} {r['mean']:.3f}" for (c, e), r in g.iterrows()))
    P("")
    for scen in ("plug-in", "calibrated", "D3 - 0.005"):
        passp, passp_nw = {}, {}
        for (b, F), (bins, share) in spec.items():
            n = bins.n.values
            p = {"plug-in": bins.p.values, "calibrated": np.full(len(n), 0.95),
                 "D3 - 0.005": bins.p.values - 0.005}[scen].clip(0, 1)
            sh = share if scen != "calibrated" else np.ones_like(share)
            X = rng.binomial(n, p, (NSIM, len(n)))
            pv = stats.binom.cdf(X, n, TAU)
            m = 2 * len(n)
            r1 = ~(np.sort(pv, axis=1)[:, 0] <= 0.01 / m)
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
                    r2 &= cp_lo(xb, nb) >= 0.92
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
            r3a = (ctlx >= 0.99 * 2000).all(1)
            base = r1 & r2 & r3a & ~unres
            passp_nw[(b, F)] = base
            passp[(b, F)] = base & (w3[b] or scen == "calibrated")
        for lab, pp in (("declared (rule 3' (a) and (b))", passp), ("without rule 3' (b)", passp_nw)):
            P(f"== scenario {scen}, {lab}: pass probability of each (b, F)")
            P("      " + "".join(f"F={F:<7}" for F in FS))
            for b in BS:
                P(f"b={b}:  " + "".join(f"{pp[(b, F)].mean():<9.3f}" for F in FS))
            chosen = np.full(NSIM, "review", dtype=object)
            done = np.zeros(NSIM, bool)
            for b in BS:
                for F in FS:
                    hit = pp[(b, F)] & ~done
                    chosen[hit] = f"b={b},F={F}" if b != BS[-1] else "review (top of grid)"
                    done |= hit
            vals, cnt = np.unique(chosen, return_counts=True)
            P("selected: " + ", ".join(f"{v} {c / NSIM:.3f}" for v, c in sorted(zip(vals, cnt), key=lambda x: -x[1])))
            P("")
    out.close()
    print(open(os.path.join(HERE, "out", f"r52_oc_xf{SUFFIX}.txt")).read())


if __name__ == "__main__":
    main()
