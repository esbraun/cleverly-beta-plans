"""Rev 5.2 (C1 of the confirmation of rev 5.1): what the clustered sparse-arm stratum vs_cl < 15
is, and the operating characteristics of the rev 5.2 rules that read it.

EXPLORATORY: D3 phase A (viewed), the declared rev 5.1 counts and multiplier of `r51_oc.py`
(c_lab = row vs of the bounding arm, c_fac = vs_cl for a clustered fit). Sections:

1. Coverage by fine c_lab bin for the clustered sparse cells (the twelve `_id` laws: L, ATT30,
   mix6), split at c_fac 15, against their unclustered `_noid` twins at the same c_lab.
2. Matched comparison: the clustered c_fac < 15 stratum against its twins matched on law,
   estimand and fine c_lab bin (twin rate per key, weighted by the stratum's key counts), with the
   standard error and the one-sided 99% upper bound of (clustered - twin). This is the rev 5.2
   twin test (plan 6b.5); its trigger is an upper bound under 0.
3. The twin test's trigger probability, simulated on the D3 key sizes: calibrated (every key at
   0.95 on both sides), equal (both sides at the twin's D3 rate per key) and plug-in (each side at
   its own D3 rate per key).
4. Per gated cell-estimand at F = 15: the near-floor band [F, 4F/3) on c_lab and, for a clustered
   cell, the band c_fac < F, with coverage at b = 0..2 (bands of >= 200 replicates).
5. Rule 4' per band: calibrated (true 0.95) probability that a band of n is filed under the
   review's literal reading (99% Clopper-Pearson lower end under 0.92) and under a point bar
   (coverage under 0.92), with their family-wise calibrated false-file probability over the D3
   rule 1' bands at F = 15; then the declared rev 5.2 per-band bar (point under 0.92 and rejected
   by Holm at family-wise 0.05 over the bands, one-sided Binomial H0 coverage >= 0.95): detection
   by n, its simulated calibrated false-file probability, and its D3 and plug-in filings. The
   CP-bar column also fixes the rule 2' near-floor pooled minimum at 2000.
6. Cost of the contingency label (`sparse_arm_plugin` on c_fac < F for a clustered fit whose
   treatment varies within clusters): supported share lost per clustered cell at F = 15 and the
   coverage of what stays supported; ct_equal100 is untouched (treatment constant within every
   cluster); iid_equal100's loss is the one rule 3' (a) would see if it read the label.

  .venv/bin/python r52_c1.py      # out/r52_c1.txt

Run `r51_cl.py` first (it writes the ignored `out/r51_cl_ratio.csv.gz`).
"""
from __future__ import annotations

import os
import sys

import numpy as np
import pandas as pd
from scipy import stats

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from r5_common import load  # noqa: E402
from r51_oc import counts, cp_lo, mult  # noqa: E402

F = 15
CTL = ["ct_equal100", "iid_equal100"]
INSAMPLE = ["W", "W0.16", "A3", "A3_0.12"]
Z99 = stats.norm.ppf(0.99)
NSIM = 20000


def fine_edges(F):
    """Declared matching bins on c_lab: one row wide up to F + 5, then wider."""
    return [F + d for d in (0, 1, 2, 3, 4, 5, 7, 9, 11, 13, 15, 20, 25, 35, 45)] + [np.inf]


def cov(d, b):
    k = mult(d.c_fac, d.c_vs, b)
    return ((d.truth >= d.psi - (d.psi - d.lo) * k) & (d.truth <= d.psi + (d.hi - d.psi) * k)).to_numpy()


def twin_keys(df, F):
    """Stratum (clustered sparse, c_fac < F, c_lab >= F) and twin (unclustered _noid) key tables."""
    e = fine_edges(F)
    sp = df.clustered & ~df.cell.isin(CTL) & (df.c_vs >= F)
    s = df[sp & (df.c_fac < F)].assign(law=lambda d: d.cell.str.replace("_id", ""))
    t = df[df.cell.str.endswith("_noid") & (df.c_vs >= F)].assign(
        law=lambda d: d.cell.str.replace("_noid", ""))
    s = s[s.law.isin(set(t.law))]
    s = s.assign(bin=np.digitize(s.c_vs, e))
    t = t.assign(bin=np.digitize(t.c_vs, e))
    return s, t


def twin_test(s, t, col):
    """Matched difference, its SE and one-sided 99% upper bound; keys without a twin dropped."""
    ks = s.groupby(["law", "est", "bin"])[col].agg(["sum", "size"])
    kt = t.groupby(["law", "est", "bin"])[col].agg(["sum", "size"])
    k = ks.add_suffix("_s").join(kt.add_suffix("_t"), how="inner")
    return k, *twin_stat(k["sum_s"].to_numpy(), k["size_s"].to_numpy(),
                         k["sum_t"].to_numpy(), k["size_t"].to_numpy())


def twin_stat(xs, ns, xt, nt):
    w = ns / ns.sum(axis=-1, keepdims=True)
    d = (w * (xs / ns - xt / nt)).sum(axis=-1)
    pk = (xs + xt) / (ns + nt)
    se = np.sqrt((w ** 2 * pk * (1 - pk) * (1 / ns + 1 / nt)).sum(axis=-1))
    return d, se, d + Z99 * se


def main():
    df = load()
    df = df[np.isfinite(df.c_vs) & (df.se > 0)].reset_index(drop=True)
    df = counts(df)
    for b in (0, 1, 2):
        df[f"cv{b}"] = cov(df, b)
    path = os.path.join(HERE, "out", "r52_c1.txt")
    out = open(path, "w")
    P = lambda *a: print(*a, file=out)  # noqa: E731
    P(__doc__)

    P("== 1. Coverage by fine c_lab bin: clustered sparse cells by c_fac, and the unclustered twins")
    sp = df.clustered & ~df.cell.isin(CTL)
    tw = df.cell.str.endswith("_noid") & ~df.cell.str.startswith(("ATT15", "ATT30_0.6"))
    for b in (0, 2):
        P(f"b = {b}")
        for lo, hi in ((15, 17.5), (17.5, 20), (20, 25), (25, 30), (30, 60), (60, np.inf)):
            s = df[sp & (df.c_vs >= lo) & (df.c_vs < hi)]
            t = df[tw & (df.c_vs >= lo) & (df.c_vs < hi)]
            lt = (s.c_fac < 15).to_numpy()
            c = s[f"cv{b}"].to_numpy()
            P(f"  c_lab [{lo:>4}, {hi:>4}): clustered c_fac < 15 n {lt.sum():5d} {c[lt].mean() if lt.any() else np.nan:.3f}"
              f" | c_fac >= 15 n {(~lt).sum():5d} {c[~lt].mean():.3f} | unclustered twins n {len(t):5d} "
              f"{t[f'cv{b}'].mean():.3f}")
    P("")

    P("== 2. Matched twin comparison (law, estimand, fine c_lab bin), F = 15")
    s, t = twin_keys(df, F)
    for b in (0, 1, 2):
        k, d, se, ub = twin_test(s, t, f"cv{b}")
        twin_rate = (k.size_s * k.sum_t / k.size_t).sum() / k.size_s.sum()
        P(f"  b = {b}: stratum n {int(k.size_s.sum())} of {len(s)} matched, coverage "
          f"{k.sum_s.sum() / k.size_s.sum():.3f}; matched twins {twin_rate:.3f}; difference {d:+.4f} "
          f"(SE {se:.4f}), one-sided 99% upper bound {ub:+.4f} -> {'TRIGGER' if ub < 0 else 'no trigger'}")
    s2 = df[sp & (df.c_vs >= F) & (df.c_fac >= F)].assign(law=lambda d: d.cell.str.replace("_id", ""))
    s2 = s2.assign(bin=np.digitize(s2.c_vs, fine_edges(F)))
    for b in (0, 2):
        k, d, se, ub = twin_test(s2, t, f"cv{b}")
        P(f"  for comparison, clustered c_fac >= 15, b = {b}: n {int(k.size_s.sum())}, difference {d:+.4f} "
          f"(SE {se:.4f})")
    P("  per law, supported fits (c_lab >= 15), clustered vs twin, b = 0 / 2:")
    for law in sorted(set(s.law)):
        for est in ("ey1", "ate", "att"):
            a = df[(df.cell == law + "_id") & (df.est == est) & (df.c_vs >= F)]
            u = df[(df.cell == law + "_noid") & (df.est == est) & (df.c_vs >= F)]
            if len(a) >= 200 and len(u) >= 200:
                P(f"    {law:11} {est:4} id {a.cv0.mean():.3f} / {a.cv2.mean():.3f} (n {len(a)}, "
                  f"c_fac < 15 share {(a.c_fac < 15).mean():.2f})   noid {u.cv0.mean():.3f} / {u.cv2.mean():.3f} (n {len(u)})")
    P("")

    P("== 3. Twin-test trigger probability on the D3 key sizes (one-sided 99% upper bound < 0)")
    rng = np.random.default_rng(20261209)
    for b in (0, 1, 2):
        k, *_ = twin_test(s, t, f"cv{b}")
        ns, nt = k.size_s.to_numpy(), k.size_t.to_numpy()
        ps, pt = (k.sum_s / k.size_s).to_numpy(), (k.sum_t / k.size_t).to_numpy()
        res = []
        for lab, a, c in (("calibrated", np.full_like(ps, 0.95), np.full_like(pt, 0.95)),
                          ("equal (twin D3 rate both sides)", pt, pt),
                          ("plug-in (own D3 rates)", ps, pt),
                          ("clustered 0.02 below twins", (pt - 0.02).clip(0, 1), pt)):
            xs = rng.binomial(ns, a, (NSIM, len(ns)))
            xt = rng.binomial(nt, c, (NSIM, len(nt)))
            _, _, ub = twin_stat(xs, ns, xt, nt)
            res.append(f"{lab} {np.mean(ub < 0):.4f}")
        P(f"  b = {b}: " + "; ".join(res))
    P("")

    P("== 4. Per gated cell-estimand, F = 15: near-floor band [15, 20) and c_fac < 15 band (n >= 200)")
    p1 = df.groupby(["cell", "est"]).t_fac.quantile(0.01)
    routed = set(p1[p1 >= 400].index)
    g = df[~df.cell.isin(INSAMPLE) & (df.c_vs >= F)]
    g = g[[(c, e) not in routed for c, e in zip(g.cell, g.est)]]
    rows, allb = [], []
    for (cell, est), d in g.groupby(["cell", "est"]):
        bd = np.digitize(d.c_vs, [2 * F, 4 * F])
        kinds = [(f"c_lab band {k}", bd == k) for k in range(3)]
        kinds += [("near-floor", (d.c_vs < 4 * F / 3).to_numpy()), ("c_fac < F", (d.clustered & (d.c_fac < F)).to_numpy())]
        for nm, m in kinds:
            dd = d[m]
            if len(dd) >= 200:
                r = dict(cell=cell, est=est, band=nm, n=len(dd), b0=dd.cv0.mean(), b1=dd.cv1.mean(), b2=dd.cv2.mean())
                allb.append(r)
                if not nm.startswith("c_lab"):
                    rows.append(r)
    t4, ta = pd.DataFrame(rows), pd.DataFrame(allb)
    P(t4.round(3).sort_values(["band", "b2"]).to_string(index=False))
    for b in (0, 1, 2):
        short = t4[t4[f"b{b}"] < 0.92]
        P(f"  b = {b}: {len(t4)} sub-bands; point under 0.92: {len(short)}"
          + (": " + ", ".join(f"{r.cell} {r.est} {r.band}" for r in short.itertuples()) if len(short) else ""))
    P(f"  all rule 1' bands at F = 15 (c_lab bands and sub-bands, each >= 200): {len(ta)}")
    P("")

    P("== 5. Filing bars by band size (exact Binomial)")
    P("   n     P(CP99 lower < 0.92 | 0.95)  P(point < 0.92 | 0.95)  P(point < 0.92 | 0.92)  P(point < 0.92 | 0.90)")
    for n in (200, 300, 400, 600, 1000, 1200, 1500, 2000, 4000):
        x = np.arange(n + 1)
        cpbad = cp_lo(x, n) < 0.92
        ptbad = x / n < 0.92
        pr = lambda p, bad: stats.binom.pmf(x, n, p)[bad].sum()  # noqa: E731
        P(f"  {n:5d}  {pr(0.95, cpbad):.4f}                       {pr(0.95, ptbad):.4f}                  "
          f"{pr(0.92, ptbad):.4f}                  {pr(0.90, ptbad):.4f}")
    ns = ta.n.to_numpy()
    pf = np.array([stats.binom.cdf(np.ceil(0.92 * n) - 1, n, 0.95) for n in ns])
    pc = np.array([stats.binom.pmf(np.arange(n + 1), n, 0.95)[cp_lo(np.arange(n + 1), n) < 0.92].sum() for n in ns])
    P(f"  family-wise over the {len(ns)} D3 rule 1' bands at F = 15 (calibrated, bands treated as independent): "
      f"point bar alone P(any filed) {1 - np.prod(1 - pf):.3f}, expected files {pf.sum():.2f}; "
      f"literal per-band CP bar P(any filed) {1 - np.prod(1 - pc):.3f}, expected files {pc.sum():.1f}")
    m = len(ns)
    P(f"  declared per-band bar: point coverage under 0.92 AND rejected by Holm at family-wise 0.05 over the m = {m}")
    P("  bands, one-sided Binomial H0 coverage >= 0.95. Detection of a lone short band of n (first Holm step):")
    for n in (200, 300, 400, 600, 800, 1500, 2000):
        x = np.arange(n + 1)
        xm = min(x[stats.binom.cdf(x, n, 0.95) <= 0.05 / m].max(), int(np.ceil(0.92 * n)) - 1)
        P(f"    n {n:5d}: filed at <= {xm} ({xm / n:.3f}); P(filed) at true 0.95 / 0.92 / 0.90 / 0.88: "
          f"{stats.binom.cdf(xm, n, 0.95):.4f} / {stats.binom.cdf(xm, n, 0.92):.3f} / {stats.binom.cdf(xm, n, 0.90):.3f} / "
          f"{stats.binom.cdf(xm, n, 0.88):.3f}")

    def filed(x, n):
        pv = stats.binom.cdf(x, n, 0.95)
        o = np.argsort(pv, axis=-1)
        ps = np.take_along_axis(pv, o, axis=-1)
        ok = np.cumprod(ps <= 0.05 / (m - np.arange(m)), axis=-1).astype(bool)
        hit = np.zeros_like(ok)
        np.put_along_axis(hit, o, ok, axis=-1)
        return hit & (x / n < 0.92)

    X = rng.binomial(ns, 0.95, (NSIM, m))
    P(f"    calibrated P(any band filed), simulated on the D3 sizes: {filed(X, ns).any(axis=1).mean():.4f}")
    for b in (0, 1, 2):
        x = np.rint(ta[f"b{b}"] * ta.n).astype(int).to_numpy()
        hit = filed(x[None, :], ns[None, :])[0]
        P(f"    D3 at b = {b}: filed {hit.sum()}" + (": " + ", ".join(
            f"{r.cell} {r.est} {r.band} {getattr(r, f'b{b}'):.3f} (n {r.n})" for r in ta[hit].itertuples()) if hit.any() else ""))
        Xp = rng.binomial(ns, ta[f"b{b}"].to_numpy(), (NSIM, m))
        fp = filed(Xp, ns)
        top = pd.Series(fp.mean(0), index=[f"{r.cell} {r.est} {r.band}" for r in ta.itertuples()]).sort_values(ascending=False)
        P(f"      plug-in at b = {b}: expected bands filed {fp.sum(1).mean():.2f}; most often: " +
          ", ".join(f"{k} {v:.2f}" for k, v in top.head(6).items()))
    P("")

    P("== 6. Contingency label cost, F = 15 (label on c_fac < F where treatment varies within clusters)")
    for cell in sorted(df[df.clustered].cell.unique()):
        d = df[(df.cell == cell) & ~df.est.eq("att")]
        sup = d[d.c_vs >= F]
        if cell == "ct_equal100":
            P(f"  {cell:13} treatment constant within every cluster: untouched (supported share "
              f"{len(sup) / len(d):.3f})")
            continue
        lose = (sup.c_fac < F).to_numpy()
        stay = sup[~lose]
        P(f"  {cell:13} supported {len(sup) / len(d):.3f} -> {len(stay) / len(d):.3f} (loses {lose.mean():.3f} of supported);"
          f" coverage b = 0 / 2 before {sup.cv0.mean():.3f} / {sup.cv2.mean():.3f}, after {stay.cv0.mean():.3f} / "
          f"{stay.cv2.mean():.3f}")
    iid = df[df.cell == "iid_equal100"]
    P("  iid_equal100 share with c_lab >= F and c_fac < F, per estimand: " + ", ".join(
        f"{e} {((x.c_vs >= F) & (x.c_fac < F)).mean():.3f}" for e, x in iid.groupby("est")))
    out.close()
    print(open(path).read())


if __name__ == "__main__":
    main()
