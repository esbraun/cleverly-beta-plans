"""Rev 5.2: operating characteristics of the fresh-run selection, in-sample cells excluded, with
the rev 5.2 near-floor bands.

EXPLORATORY: the plug-in truths are D3 phase A's (viewed) corrected coverages. This is
`r51_oc.py` with two changes (plan 6b.5, rev 5.2):

- C2 of the confirmation of rev 5.1: the in-sample cells W, W0.16, A3 and A3_0.12 are dropped
  before the selection, which 6b.5 declares on the three cross-fitted groups only (the
  reviewer's reading (ii); promoted from the review's scratch `oc_xf.py`);
- C1: rule 1' gains, per gated cell-estimand, the near-floor band [F, 4F/3) on c_lab and, for a
  clustered cell-estimand, the band c_fac < F (each tested when it holds >= 200 replicates); rule
  2' gains, per group, the pooled near-floor band, read against the 99% Clopper-Pearson bar 0.92
  only (tested when it holds >= 2000 replicates, where a calibrated band fails the bar with
  probability 0.002; a smaller band is reported, not tested; not merged, not in the 0.95 Holm
  family). At 400 replicates the bar fails a calibrated band in 0.62 of runs (r52_c1.txt).

The overlapping bands are simulated from disjoint atoms (cell, estimand, c_lab band, near-floor,
c_fac < F), so a replicate counts once in each band that holds it. Everything else is r51_oc.py:
counts, multiplier, routing, rule 2' merging of the c_lab bands, rule 3' (a)-(c), selection,
scenarios, NSIM and the seed.

  .venv/bin/python r52_oc.py                         # out/r52_oc.txt
  R5_TAU=0.95 .venv/bin/python r52_oc.py             # out/r52_oc_tau95.txt (b grid to 8)

The C2 reproduction alone (no new bands, the reviewer's exact draws) is `r52_oc_xf.py`.

Run `r51_cl.py` first (it writes the ignored `out/r51_cl_ratio.csv.gz`).
"""
from __future__ import annotations

import os
import sys

import numpy as np
from scipy import stats

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from r5_common import load  # noqa: E402
from r51_oc import counts, cp_lo, mult  # noqa: E402

FS = (10, 15, 20, 25)
TAU, NSIM = float(os.environ.get("R5_TAU", "0.935")), 2000
SUFFIX = "" if TAU == 0.935 else f"_tau{round(TAU * 100)}"
NF_POOL_MIN = 2000
BS = (0, 1, 2, 3, 4) if TAU == 0.935 else (0, 1, 2, 3, 4, 6, 8)
CTL = ["ct_equal100", "iid_equal100"]
INSAMPLE = ["W", "W0.16", "A3", "A3_0.12"]


def holm(pvals, level=0.01):
    """Rows of a (NSIM, m) p-value array with any Holm rejection at family-wise `level`."""
    bp = np.sort(pvals, axis=1)
    m = bp.shape[1]
    rej = np.zeros(bp.shape[0], bool)
    alive = np.ones(bp.shape[0], bool)
    for j in range(m):
        hit = alive & (bp[:, j] <= level / (m - j))
        rej |= hit
        alive &= hit
    return rej


def build(df, cv, F):
    """Atoms and band membership for one (b, F): returns atom n, p, and the band lists."""
    m = (df.gated & (df.c_vs >= F)).values
    s = df[m].assign(cv=cv[m])
    s["band"] = np.digitize(s.c_vs, [2 * F, 4 * F])
    s["nf"] = (s.c_vs < 4 * F / 3)
    s["lf"] = (s.clustered & (s.c_fac < F))
    at = s.groupby(["cell", "est", "band", "nf", "lf"]).agg(
        n=("cv", "size"), p=("cv", "mean"), grp=("grp", "first")).reset_index()
    n = at.n.to_numpy()
    r1, cl_bands, nf_pool = [], [], {}
    for (cell, est), g in at.groupby(["cell", "est"]):
        for bd in sorted(g.band.unique()):
            ii = g.index[g.band == bd].to_numpy()
            if n[ii].sum() >= 200:
                r1.append(ii)
                cl_bands.append((g.grp.iloc[0], bd, ii))
        for flag in ("nf", "lf"):
            ii = g.index[g[flag].astype(bool)].to_numpy()
            if len(ii) and n[ii].sum() >= 200:
                r1.append(ii)
    nf_rep = {}
    for grp, g in at.groupby("grp"):
        ii = g.index[g.nf.astype(bool)].to_numpy()
        if n[ii].sum() >= NF_POOL_MIN:
            nf_pool[grp] = ii
        elif len(ii):
            nf_rep[grp] = ii
    return n, at.p.to_numpy(), at.grp.to_numpy(), r1, cl_bands, nf_pool, nf_rep


def main():
    df = load()
    df = df[np.isfinite(df.c_vs) & (df.se > 0)].reset_index(drop=True)
    df = counts(df)
    p1 = df.groupby(["cell", "est"]).t_fac.quantile(0.01)
    routed = set(p1[p1 >= 400].index)
    df["gated"] = [(c, e) not in routed for c, e in zip(df.cell, df.est)]
    ctl = df[df.cell.isin(CTL)]
    df = df[~df.cell.isin(INSAMPLE)].reset_index(drop=True)
    rng = np.random.default_rng(20261212)
    path = os.path.join(HERE, "out", f"r52_oc{SUFFIX}.txt")
    out = open(path, "w")
    P = lambda *a: print(*a, file=out)  # noqa: E731
    P(__doc__)
    P(f"Rule 1' null coverage TAU = {TAU}; b grid {BS}; near-floor pooled bar at n >= {NF_POOL_MIN}; "
      f"in-sample cells {', '.join(INSAMPLE)} excluded from the selection.")
    ng = df.groupby(["cell", "est"]).gated.first()
    P(f"cross-fitted cell-estimands: {len(ng)}, gated {int(ng.sum())}, routed {int((~ng).sum())}")
    P("")
    w3 = {}
    for b in BS:
        iid = ctl[ctl.cell == "iid_equal100"]
        kb = mult(iid.c_vs, iid.c_vs, b)
        w3[b] = np.median(kb) <= 1.02 and np.quantile(kb, 0.9) <= 1.06
    spec = {}
    for b in BS:
        k = mult(df.c_fac, df.c_vs, b)
        cv = ((df.truth >= df.psi - (df.psi - df.lo) * k) & (df.truth <= df.psi + (df.hi - df.psi) * k)).values
        for F in FS:
            share = ctl.groupby("est").c_vs.apply(lambda v: (v >= F).mean()).values
            spec[(b, F)] = build(df, cv, F) + (share,)
    n15 = spec[(2, 15)]
    P(f"At F = 15: {len(n15[3])} rule 1' bands of >= 200 (each gives two tests); "
      f"near-floor pooled bands tested: {sorted(n15[5])}, reported only: {sorted(n15[6])}")
    for b in BS:
        nn, pp, grp, r1, clb, nfp, nfr = spec[(b, 15)][:7]
        P(f"  b={b}, F=15: pooled near-floor coverage " + ", ".join(
            f"{g} {np.dot(nn[ii], pp[ii]) / nn[ii].sum():.3f} (n {nn[ii].sum()}{'' if g in nfp else ', reported'})"
            for g, ii in sorted({**nfp, **nfr}.items())))
    P("")
    for scen in ("plug-in", "calibrated", "D3 - 0.005"):
        passp, passp_nw, nfail = {}, {}, {}
        for (b, F), (n, p0, grp, r1, clb, nfp, _nfr, share) in spec.items():
            p = {"plug-in": p0, "calibrated": np.full(len(n), 0.95), "D3 - 0.005": p0 - 0.005}[scen].clip(0, 1)
            sh = share if scen != "calibrated" else np.ones_like(share)
            X = rng.binomial(n, p, (NSIM, len(n)))
            pv = np.column_stack([stats.binom.cdf(X[:, ii].sum(1), n[ii].sum(), TAU) for ii in r1])
            m = 2 * len(r1)
            ok1 = ~(pv.min(axis=1) <= 0.01 / m)
            ok2 = np.ones(NSIM, bool)
            unres = np.zeros(NSIM, bool)
            bandp = []
            for g in sorted(set(grp)):
                gb = [(bd, ii) for gg, bd, ii in clb if gg == g]
                cols = {}
                for bd, ii in gb:
                    cols.setdefault(bd, []).append(ii)
                cols = {bd: np.concatenate(v) for bd, v in cols.items()}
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
                    nb, xb = n[ii].sum(), X[:, ii].sum(1)
                    ok2 &= cp_lo(xb, nb) >= 0.92
                    bandp.append(stats.binom.cdf(xb, nb, 0.95))
            if bandp:
                ok2 &= ~holm(np.column_stack(bandp))
            oknf = np.ones(NSIM, bool)
            for g, ii in nfp.items():
                oknf &= cp_lo(X[:, ii].sum(1), n[ii].sum()) >= 0.92
            ctlx = rng.binomial(2000, sh, (NSIM, len(sh)))
            r3a = (ctlx >= 0.99 * 2000).all(1)
            base = ok1 & ok2 & oknf & r3a & ~unres
            nfail[(b, F)] = (1 - ok1.mean(), 1 - oknf.mean())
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
        P(f"   {scen}: failure probability of rule 1' (all bands) / of the rule 2' near-floor CP bar, F = 15: "
          + "; ".join(f"b={b} {nfail[(b, 15)][0]:.3f} / {nfail[(b, 15)][1]:.3f}" for b in BS))
        P("")
    out.close()
    print(open(path).read())


if __name__ == "__main__":
    main()
