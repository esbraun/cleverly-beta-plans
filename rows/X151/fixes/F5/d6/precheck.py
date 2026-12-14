"""X151-F5 D6: the outcome-blind sizing and the conditional OC, before launch (declaration.md).

  python precheck.py sizing --out DIR [--reps 200] [--jobs J]   # outcome-blind, stream x151-f5-d6-oc
  python precheck.py oc [--sims 60] [--boot 200] [--jobs J] [--shrink]   # EXPLORATORY, on D5's viewed units

Sizing (outcome-blind). Each replicate of every D6 cell is drawn as the run draws it, on the
stream x151-f5-d6-oc (neither D5's nor D6's run stream), its outcome column overwritten with a
fixed placeholder (0, 1, 0, 1, ...) before the library fit, and only the library's `ArmCount`s are
kept (recorded from its `with_arm_leverage` call, as d6.py records them): no psi, interval or truth.
Per cell and estimand it reports the supported share (c_lab >= F), the stratum share (supported,
c_fac < F, treatment varying within a cluster), the stratum's median c_fac / r_fac, A1's median
term, the median width ratios of A1 and A2 to A0 in the stratum (sqrt of the multiplier ratio:
every clustered fit reads the identity scale, D5 units), the expected supported and stratum fits
at D6's R, and T's label share on the clustered controls (rule 4's cost).

OC (EXPLORATORY, conditional on D5's viewed coverage). D5's run units of the 26 cells (2000
replicates each, coverage already seen) stand in for the truth: each simulated run resamples
D6's R replicates per cell from them with replacement, forms the five arms by scaling A0's
half-width (b = 0) by sqrt(m_k / m_0) at the same df, m = 1 + (2 + a) / max(c_fac, 1.01), with
a = kappa max(0, 1 - c_fac / r_fac) (A1), kappa (A2) or 4 (A3) where the treatment varies within a
cluster, labels the twin label (T), and runs `d6_select.judge` at a reduced bootstrap. It reports
P(pass) per arm and P(selected) per outcome. It is a plug-in of D5's empirical rates, so it
answers "what would D6 select if the truth were D5's sample"; it picks nothing.

--shrink replaces each stratum's plug-in coverage by a beta-binomial shrinkage before resampling.
A stratum is a (law, estimand) of the 12 `_id` cells restricted to the gated band: a fit without
error, c_lab >= F, c_fac < F, the treatment varying within a cluster. Its A0 coverage x / n is
shrunk toward mu, the coverage of its law family (the L ladder, mix6, ATT30) for that estimand in
the c_fac bins [0, 5), [5, 10), [10, 15), [15, F), weighted by the stratum's own bin shares:
p = (x + M mu) / (n + M), M = mu (1 - mu) / tau^2 - 1, tau^2 the method-of-moments between-stratum
variance of x / n about mu, pooled over every stratum (p = mu when tau^2 = 0). The stratum's
estimates are then moved toward or away from the truth by one factor t, the p-quantile of
|mid - truth| / half_A0, so that A0 covers at p and every arm stays nested; psi moves with them,
the twins do not.
"""
from __future__ import annotations

import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS",
           "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

import argparse  # noqa: E402
import glob  # noqa: E402
import sys  # noqa: E402

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import d6cells as C  # noqa: E402

OC_STREAM = "x151-f5-d6-oc"
OC_SEED = 20261210
D5_UNITS = os.path.join(HERE, "..", "d5", "result", "units", "9daf50e223_a8e33bfe54")
F = C.F


def mult(c_fac, a):
    return 1.0 + (2.0 + C.B + a) / np.maximum(c_fac, 1.01)


def a1_term(c_fac, r_fac, varies):
    return np.where(varies, C.KAPPA * np.maximum(1.0 - c_fac / r_fac, 0.0), 0.0)


# ------------------------------------------------------------------------------- sizing
def one(args):
    import d6  # noqa: I001  (first: it puts d5/ and d3/ on the path)
    import d3
    import d5laws as L
    name, rep = args
    cell = C.BY_NAME[name]
    rng, rs = d3.rep_seeds(name, rep, OC_STREAM)
    d, cov, _P, _arms = L.draw(cell, rng)
    d = d.assign(Y=(np.arange(len(d)) % 2).astype(float))   # placeholder: never an outcome
    rec = d6.Recorder()
    try:
        with rec.installed():
            d3.fit(cell, d, cov, rs)
    except Exception as ex:  # counted, as the run counts an errored replicate
        return [{"cell": name, "rep": rep, "est": e, "err": type(ex).__name__} for e in cell["estimands"]]
    rows = []
    for est in cell["estimands"]:
        fac, lab, row, varies = d6.aggregate(rec.calls[0][1], est)
        rows.append({"cell": name, "rep": rep, "est": est, "err": "", "c_fac": fac, "c_lab": lab, "r_fac": row,
                     "varies": bool(varies)})
    return rows


def sizing(out, reps, jobs):
    todo = [(c["name"], rep) for c in C.CELLS for rep in range(reps)]
    if jobs == 1:
        res = list(map(one, todo))
    else:
        import multiprocessing as mp
        with mp.get_context("fork").Pool(jobs) as pool:
            res = pool.map(one, todo, chunksize=10)
    df = pd.DataFrame([r for rr in res for r in rr])
    os.makedirs(out, exist_ok=True)
    df.to_csv(os.path.join(out, f"{OC_STREAM}-sizing.csv.gz"), index=False)
    ok = df[df.err == ""]
    print(f"Sizing: {OC_STREAM}, {reps} replicates a cell, {len(todo)} fits, "
          f"{df[df.err != ''].groupby(['cell', 'rep']).ngroups} errored")
    print(f"{'cell':16s} {'est':4s} {'R':>6s} {'sup':>6s} {'strat':>6s} {'fac/row':>7s} {'a_A1':>6s} "
          f"{'wA1':>6s} {'wA2':>6s} {'E sup':>7s} {'E strat':>7s}")
    tot = {}
    for c in C.CELLS:
        for est in c["estimands"]:
            g = ok[(ok.cell == c["name"]) & (ok.est == est)]
            sup = g.c_lab >= F
            st = sup & (g.c_fac < F) & g.varies
            s = g[st]
            a1 = a1_term(s.c_fac.to_numpy(), s.r_fac.to_numpy(), s.varies.to_numpy())
            m0 = mult(s.c_fac.to_numpy(), 0.0)
            w1 = np.sqrt(mult(s.c_fac.to_numpy(), a1) / m0)
            w2 = np.sqrt(mult(s.c_fac.to_numpy(), C.KAPPA) / m0)
            med = lambda v: float(np.median(v)) if len(v) else float("nan")  # noqa: E731
            es, et = sup.mean() * c["R"], st.mean() * c["R"]
            if c["gated"]:
                t = tot.setdefault(C.GROUP[est], [0.0, 0.0]); t[0] += es; t[1] += et
            print(f"{c['name']:16s} {est:4s} {c['R']:6d} {sup.mean():6.3f} {st.mean():6.3f} "
                  f"{med(s.c_fac / s.r_fac):7.3f} {med(a1):6.3f} {med(w1):6.3f} {med(w2):6.3f} {es:7.0f} {et:7.0f}")
    print("gated, expected supported and stratum fits per group: "
          + "; ".join(f"{g} {v[0]:.0f} / {v[1]:.0f}" for g, v in tot.items()))
    for cell in C.CONTROLS_CL:
        for est in C.BY_NAME[cell]["estimands"]:
            g = ok[(ok.cell == cell) & (ok.est == est)]
            sup = g.c_lab >= F
            lab = sup & (g.c_fac < F) & g.varies
            print(f"rule 4 cost of T: {cell} {est}: {lab.sum()} of {sup.sum()} supported fits newly labelled "
                  f"(kept share {1 - lab.sum() / max(sup.sum(), 1):.4f}; bar {0.99})")


# ------------------------------------------------------------------------------- the OC
BINS = (0.0, 5.0, 10.0, 15.0, F)


def family(cell):
    return "L" if cell.startswith("L0.") else cell.split("_")[0]


SHRINK_LOG = []


def shrunk(g, varies, mid, half, psi):
    """Mid and psi with each stratum's A0 coverage shrunk (module docstring, --shrink)."""
    truth = g.truth.to_numpy(float)
    st = (g.cell.isin(C.STRATUM) & (g.err == "") & (g.c_lab >= F) & (g.c_fac < F)).to_numpy() & varies
    u = np.abs(mid - truth) / half
    s = pd.DataFrame({"cell": g.cell, "est": g.est, "fam": g.cell.map(family), "cov": u <= 1.0, "u": u,
                      "bin": np.digitize(g.c_fac.to_numpy(float), BINS[1:-1])})[st]
    fb = s.groupby(["fam", "est", "bin"])["cov"].mean()
    strata = []
    for (cell, est), h in s.groupby(["cell", "est"]):
        w = h["bin"].value_counts(normalize=True)
        mu = float(sum(w[b] * fb[(family(cell), est, b)] for b in w.index))
        strata.append((cell, est, int(h["cov"].sum()), len(h), mu))
    n = np.array([t[3] for t in strata], float)
    x = np.array([t[2] for t in strata], float)
    mu = np.array([t[4] for t in strata])
    tau2 = max(0.0, float(np.sum(n * ((x / n - mu) ** 2 - mu * (1 - mu) / n)) / n.sum()))
    mid, psi = mid.copy(), psi.copy()
    SHRINK_LOG.clear()
    SHRINK_LOG.append(f"tau^2 {tau2:.6f} over {len(strata)} strata")
    for (cell, est, xj, nj, mj) in strata:
        if tau2 > 0:
            M = mj * (1 - mj) / tau2 - 1.0
            p = (xj + M * mj) / (nj + M)
        else:
            p = mj
        rows = np.flatnonzero(st & (g.cell == cell).to_numpy() & (g.est == est).to_numpy())
        t = float(np.quantile(u[rows], p))
        mid[rows] = truth[rows] + (mid[rows] - truth[rows]) / t
        psi[rows] = truth[rows] + (psi[rows] - truth[rows]) / t
        SHRINK_LOG.append(f"{cell}/{est}: n {nj}, plug-in {xj / nj:.4f}, mu {mj:.4f}, shrunk {p:.4f}")
    return mid, psi


def d5_frame(shrink=False):
    """D5's units of the 26 cells in D6's columns, the arms emulated (module docstring)."""
    parts = []
    for c in C.CELLS:
        fs = sorted(glob.glob(os.path.join(D5_UNITS, c["name"], "*.csv.gz")))
        g = pd.concat([pd.read_csv(f) for f in fs], ignore_index=True)
        g["err"] = g["err"].astype(object).fillna("").astype(str)
        g["cell"] = c["name"]
        parts.append(g)
    g = pd.concat(parts, ignore_index=True)
    cl = g.clustered.fillna(0).astype(bool)
    assert (g.loc[cl & (g.err == ""), "scale_c"] == "identity").all(), "a clustered fit off the identity scale"
    est = g.est.to_numpy()
    r_fac = np.select([est == "ate", est == "ey1", est == "ey0", est == "att"],
                      [np.minimum(g.vs_a0, g.vs_a1), g.vs_a1, g.vs_a0, g.vs_att], np.nan)
    varies = cl.to_numpy() & (g.const_cl.to_numpy() == 0)
    c_fac = g.c_fac.to_numpy(float)
    m0 = mult(c_fac, 0.0)
    a = {}
    for name, allow, transfer, _label in C.ARMS:
        a[name] = (a1_term(c_fac, r_fac, varies) * allow / C.KAPPA if transfer
                   else np.where(varies, allow, 0.0))
    mid, half = ((g.lo_b0 + g.hi_b0) / 2).to_numpy(), ((g.hi_b0 - g.lo_b0) / 2).to_numpy()
    psi = g.psi.to_numpy(float).copy()
    if shrink:
        mid, psi = shrunk(g, varies, mid, half, psi)
    out = g[["cell", "rep", "est", "truth", "err", "clustered", "c_lab", "c_fac", "const_cl"]].copy()
    out["psi"], out["r_fac"], out["varies"], out["viol"] = psi, r_fac, varies.astype(int), ""
    for k in C.ARM_NAMES:
        s = np.sqrt(mult(c_fac, a[k]) / m0)
        s = np.where(np.isfinite(s), s, 1.0)
        out[f"lo_{k}"], out[f"hi_{k}"], out[f"df_{k}"] = mid - half * s, mid + half * s, g.df_c
        out[f"lab_{k}"] = 0
    import d6_select as S
    ok = (g.err == "").to_numpy()
    out["lab_T"] = (S.D5S.twin_label(g.clustered.fillna(0), g.c_lab.where(ok, -np.inf), g.c_fac.where(ok, -np.inf),
                                     g.const_cl, F) & ok).astype(int)
    return out


def _sim(args):
    import d6_select as S
    i, boot = args
    base = _sim.base
    rng = np.random.default_rng([OC_SEED, i])
    parts = []
    for c in C.CELLS:
        g = base[base.cell == c["name"]]
        reps = np.unique(g.rep.to_numpy())
        pick = rng.choice(reps, c["R"], replace=True)
        idx = g.groupby("rep").indices
        rows = np.concatenate([idx[r] for r in pick])
        newrep = np.repeat(np.arange(c["R"]), [len(idx[r]) for r in pick])
        parts.append(g.iloc[rows].assign(rep=newrep))
    d = S.prepare(pd.concat(parts, ignore_index=True))
    out = S.judge(d, boot)
    res = {"sim": i, "selected": out["selected"] or "rule6"}
    for arm in C.ARM_NAMES:
        r = out[arm]
        res[f"pass_{arm}"] = r["pass"]
        res[f"g12_{arm}"] = r["gated"]["outcome"]
        res[f"g1_{arm}"] = len(r["gated"]["rule1_rejected"])
        res[f"g2_{arm}"] = ",".join(g for g, v in r["gated"]["rule2"].items() if v["status"] == "fail")
        res[f"new_{arm}"] = len(r["new_outside"])
        res[f"r12_{arm}"] = r["eval"]["outcome"]
        res[f"tw_{arm}"] = len(r["twin"]["rejected"])
        res[f"twl_{arm}"] = ",".join(sorted(f"{x['law']}/{x['est']}" for x in r["twin"]["rejected"]))
        res[f"r1l_{arm}"] = ",".join(sorted({f"{t[1][0]}/{t[1][1]}" for t in r["gated"]["rule1_rejected"]}))
        res[f"cs_{arm}"] = len(r["control"]["fail"])
    return res


def oc(sims, boot, jobs, shrink=False):
    import d6_select as S
    base = d5_frame(shrink)
    if shrink:
        print("shrinkage: " + "; ".join(SHRINK_LOG))
    S.checks(S.prepare(base))
    _sim.base = base
    todo = [(i, boot) for i in range(sims)]
    if jobs == 1:
        res = list(map(_sim, todo))
    else:
        import multiprocessing as mp
        with mp.get_context("fork").Pool(jobs) as pool:
            res = pool.map(_sim, todo, chunksize=1)
    r = pd.DataFrame(res)
    print(f"OC (EXPLORATORY, conditional on D5's viewed units{', strata shrunk' if shrink else ''}): {sims} "
          f"simulated runs at D6's R, bootstrap {boot}")
    for arm in C.ARM_NAMES:
        print(f"  arm {arm}: P(pass) {r[f'pass_{arm}'].mean():.2f}; P(gated rules 1-2 fail) "
              f"{(r[f'g12_{arm}'] != 'pass').mean():.2f} (mean rule 1 rejections {r[f'g1_{arm}'].mean():.1f}; "
              f"rule 2 groups failing {r[f'g2_{arm}'].value_counts().to_dict()}); P(guard fail) "
              f"{(r[f'new_{arm}'] > 0).mean():.2f}; P(twin fail) {(r[f'tw_{arm}'] > 0).mean():.2f}; "
              f"P(controls fail) {(r[f'cs_{arm}'] > 0).mean():.2f}; P(full rules fail, report-only) "
              f"{(r[f'r12_{arm}'] != 'pass').mean():.2f}")
    for arm in C.ARM_NAMES:
        pairs = pd.Series([x for v in r[f"twl_{arm}"] for x in v.split(",") if x]).value_counts() / sims
        cells = pd.Series([x for v in r[f"r1l_{arm}"] for x in v.split(",") if x]).value_counts() / sims
        print(f"  arm {arm}: P(twin pair rejected) {pairs.round(2).to_dict()}; P(rule 1 rejects in) "
              f"{cells.round(2).to_dict()}")
    print(f"  selected: {r.selected.value_counts(normalize=True).round(2).to_dict()}")


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument("cmd", choices=("sizing", "oc"))
    p.add_argument("--out", default="/tmp/x151-d6-precheck")
    p.add_argument("--reps", type=int, default=200)
    p.add_argument("--sims", type=int, default=60)
    p.add_argument("--boot", type=int, default=200)
    p.add_argument("--jobs", type=int, default=1)
    p.add_argument("--shrink", action="store_true")
    a = p.parse_args(argv)
    if a.cmd == "sizing":
        sizing(a.out, a.reps, a.jobs)
    else:
        oc(a.sims, a.boot, a.jobs, a.shrink)


if __name__ == "__main__":
    main()
