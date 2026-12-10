"""X151-F5 D5: the outcome-blind rule 3' (a) pre-check (review-rule6.md, Q3 item 6), before launch.

Propensity fits only: each replicate of the three rule 3' (a) controls is drawn as the run draws it,
its outcome column is overwritten with a fixed placeholder (0, 1, 0, 1, ...) before the fit, and
only the counts are kept (no psi, no interval, no truth). The propensity fit does not read Y, which
the plumbing check confirms: on D4's stream the recomputed vs_att equals D4's stored vs_att column.

  python precheck.py fit --stream x151-f5-d4 --out DIR [--jobs J]      # plumbing stream (D4's seeds)
  python precheck.py fit --stream x151-f5-d5-oc --out DIR [--jobs J]   # the OC stream (independent)
  python precheck.py plumbing --out DIR      # recomputed vs_att against D4's stored column only
  python precheck.py oc --out DIR            # shares, P(rule 3' (a)), P(rule 6'), P(F = 15)

Streams. `x151-f5-d4` is D4's run stream: its coverage has been seen, so it serves only the
plumbing check (only the columns rep, est and vs_att of D4's units are read). `x151-f5-d5-oc` is a
stream of its own, neither D4's nor D5's run stream `x151-f5-d5`, which stays undrawn until launch.

The OC. Rule 3' (a) is simulated from the OC stream's per-cell shares (2000 fits a cell, the
run's R) as binomial plug-ins under the law average, for D4's control-only ATT count and D5's
pooled count. Rules 1', 2' and 3' (b) are `probes/r52_oc.py`'s plug-in simulation on D3 phase A's
viewed coverage (EXPLORATORY), unchanged: its ATT bands read the control-only count, which D3's
units cannot replace (they store vs_att, not the treated block). The result is a design check, not
an input to the selection; it picks neither F nor b.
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
import d5cells as C  # noqa: E402

D4_UNITS = os.path.join(HERE, "..", "d4", "result", "units", "5bae430c62_a8e33bfe54")
STREAMS = ("x151-f5-d4", "x151-f5-d5-oc")
OC_STREAM = "x151-f5-d5-oc"
OC_SEED = 20261212                    # probes/r52_oc.py's seed
FS = C.FS
SHARE = 0.99


# ------------------------------------------------------------------------------- fits
def one(args):
    import d5
    import d5laws as L
    name, rep, stream = args
    cell = C.BY_NAME[name]
    rng, rs = d5.rep_seeds(name, rep, stream)
    d, cov, P_true, arms = L.draw(cell, rng)
    d = d.assign(Y=(np.arange(len(d)) % 2).astype(float))   # placeholder: the outcome is never fitted on
    r = d5.d3.fit(cell, d, cov, rs)
    A = d["A"].to_numpy().astype(float); w = d["w"].to_numpy().astype(float)
    clustered = bool(cell["id"])
    cl = d["cl"].to_numpy() if clustered else None
    lb, ub = r.config.g_bounds
    lbc, ubc = r.config.g_bounds_conditional
    prop = r.nuisance.propensity
    cols = [prop.column_for(a) for a in arms]
    P = np.asarray(r.nuisance.bounded_propensity((lb, ub)), float)[:, cols]
    Pc = np.asarray(r.nuisance.bounded_propensity((lbc, ubc)), float)[:, cols]
    Praw = np.asarray(prop.values, float)[:, cols]
    cnt = L.all_counts(A, w, P, Pc, Praw, arms, cl, lb, lbc)
    rows = []
    for est in cell["estimands"]:
        c_lab, c_fac = L.label_factor(est, cnt, arms, clustered)
        rows.append({"cell": name, "rep": rep, "est": est, "c_lab_d5": c_lab, "c_fac": c_fac,
                     "c_lab_d4": L.est_count(est, cnt, arms, "vs"), "n_t": int((A == arms[1]).sum()),
                     **{k: cnt[k] for k in ("vs_att", "vs_attpool", "vscl_att", "vscl_attpool")}})
    return rows


def fit(stream, out, jobs, reps=None):
    todo = [(c, rep, stream) for c in C.CONTROLS_3A for rep in range(reps or C.BY_NAME[c]["R"])]
    if jobs == 1:
        res = list(map(one, todo))
    else:
        import multiprocessing as mp
        with mp.get_context("fork").Pool(jobs) as pool:
            res = pool.map(one, todo, chunksize=20)
    os.makedirs(out, exist_ok=True)
    df = pd.DataFrame([r for rr in res for r in rr])
    df.to_csv(os.path.join(out, f"{stream}.csv.gz"), index=False)
    print(f"{stream}: {len(todo)} fits, {len(df)} rows written")


# ------------------------------------------------------------------------------- plumbing
def plumbing(out):
    df = pd.read_csv(os.path.join(out, "x151-f5-d4.csv.gz"))
    df = df[df.est == "att"]
    worst = 0.0
    for cell in C.CONTROLS_3A:
        fs = sorted(glob.glob(os.path.join(D4_UNITS, cell, "*.csv.gz")))
        d4 = pd.concat([pd.read_csv(f, usecols=["rep", "est", "vs_att"]) for f in fs], ignore_index=True)
        d4 = d4[d4.est == "att"]
        m = df[df.cell == cell].merge(d4, on="rep", suffixes=("", "_d4"))
        rel = float(np.max(np.abs(m.vs_att / m.vs_att_d4 - 1)))
        worst = max(worst, rel)
        print(f"plumbing {cell}: {len(m)} of {len(d4)} D4 ATT fits matched, max relative difference of "
              f"vs_att {rel:.2e}")
    print(f"plumbing: {'PASS' if worst < 1e-9 else 'FAIL'} (max relative difference {worst:.2e})")


# ------------------------------------------------------------------------------- the OC
def law_shares(df, col, F):
    """{est: (law average, {cell: share})} of the share with col >= F (the rule 3' (a) reading)."""
    out = {}
    for est in sorted(df.est.unique()):
        cells = {c: float((df[(df.cell == c) & (df.est == est)][col] >= F).mean()) for c in C.CONTROLS_3A}
        laws = [float(np.mean(np.concatenate([(df[(df.cell == c) & (df.est == est)][col] >= F).to_numpy()
                                              for c in law]))) for law in C.LAWS_3A]
        out[est] = (float(np.mean(laws)), cells)
    return out


def sim_3a(cell_p, rng, nsim, R=2000):
    """(nsim,) pass of rule 3' (a) under the law average, from per-cell plug-in shares."""
    ok = np.ones(nsim, bool)
    for est in sorted({e for (_c, e) in cell_p}):
        laws = []
        for law in C.LAWS_3A:
            x = sum(rng.binomial(R, cell_p[(c, est)], nsim) for c in law)
            laws.append(x / (R * len(law)))
        ok &= np.mean(laws, axis=0) >= SHARE
    return ok


def oc(out):
    df = pd.read_csv(os.path.join(out, f"{OC_STREAM}.csv.gz"))
    print(f"OC stream {OC_STREAM}: {df.groupby('cell').rep.nunique().to_dict()} fits a cell (propensity only)")
    att = df[df.est == "att"]
    print("ATT counts on the OC stream, median (1st percentile): control-only vs_att / pooled vs_attpool / "
          "pooled cluster-sum vscl_attpool / n_t")
    for c, g in att.groupby("cell"):
        q = lambda v: f"{v.median():.1f} ({v.quantile(0.01):.1f})"  # noqa: E731
        print(f"  {c:18s} {q(g.vs_att)} / {q(g.vs_attpool)} / "
              f"{q(g.vscl_attpool) if g.vscl_attpool.notna().any() else '-'} / {g.n_t.median():.0f}")
    print(f"  pooled below control-only in {(att.vs_attpool < att.vs_att).mean():.4f} of ATT fits")
    print()
    print("Rule 3' (a) law-average share on the OC stream (one draw of what the run would read), per F:")
    shares = {}
    for lab, col in (("D4 count (control-only ATT)", "c_lab_d4"), ("D5 count (pooled ATT)", "c_lab_d5")):
        print(f" {lab}")
        for F in FS:
            s = law_shares(df, col, F)
            shares[(lab, F)] = s
            print(f"  F={F:2d}: " + ", ".join(f"{e} {v[0]:.4f}" for e, v in s.items()) +
                  "   ATT cells: " + ", ".join(f"{c} {p:.4f}" for c, p in s["att"][1].items()))
    if "vscl_attpool" in att:
        cl = att[att.cell.isin(C.CONTROLS_CL)]
        print("  report-only, the ATT on the clustered controls at the cluster-sum pooled count: " +
              "; ".join(f"F={F} " + ", ".join(f"{c} {(g.vscl_attpool >= F).mean():.4f}"
                                              for c, g in cl.groupby("cell")) for F in FS))
    print()
    # rules 1', 2', 3' (b): probes/r52_oc.py's plug-in simulation, unchanged; 3' (a) replaced
    sys.path.insert(0, os.path.join(HERE, "..", "probes"))
    from scipy import stats

    import r52_oc as O
    d3 = O.load()
    d3 = d3[np.isfinite(d3.c_vs) & (d3.se > 0)].reset_index(drop=True)
    d3 = O.counts(d3)
    p1 = d3.groupby(["cell", "est"]).t_fac.quantile(0.01)
    routed = set(p1[p1 >= 400].index)
    d3["gated"] = [(c, e) not in routed for c, e in zip(d3.cell, d3.est)]
    ctl = d3[d3.cell.isin(O.CTL)]
    d3 = d3[~d3.cell.isin(O.INSAMPLE)].reset_index(drop=True)
    w3 = {}
    for b in O.BS:
        iid = ctl[ctl.cell == "iid_equal100"]
        kb = O.mult(iid.c_vs, iid.c_vs, b)
        w3[b] = np.median(kb) <= 1.02 and np.quantile(kb, 0.9) <= 1.06
    rng = np.random.default_rng(OC_SEED)
    nsim = O.NSIM
    pass12 = {}
    for scen in ("plug-in", "D3 - 0.005"):
        for b in O.BS:
            k = O.mult(d3.c_fac, d3.c_vs, b)
            cv = ((d3.truth >= d3.psi - (d3.psi - d3.lo) * k) & (d3.truth <= d3.psi + (d3.hi - d3.psi) * k)).values
            for F in FS:
                n, p0, grp, r1, clb, nfp, _nfr = O.build(d3, cv, F)
                p = (p0 if scen == "plug-in" else p0 - 0.005).clip(0, 1)
                X = rng.binomial(n, p, (nsim, len(n)))
                pv = np.column_stack([stats.binom.cdf(X[:, ii].sum(1), n[ii].sum(), O.TAU) for ii in r1])
                ok = ~(pv.min(axis=1) <= 0.01 / (2 * len(r1)))
                unres = np.zeros(nsim, bool)
                bandp = []
                for g in sorted(set(grp)):
                    cols = {}
                    for gg, bd, ii in clb:
                        if gg == g:
                            cols.setdefault(bd, []).append(ii)
                    cols = {bd: np.concatenate(v) for bd, v in cols.items()}
                    merged, carry = [], None
                    for bd in sorted(cols, reverse=True):
                        ii = cols[bd] if carry is None else np.concatenate([cols[bd], carry])
                        if n[ii].sum() < 400:
                            carry = ii
                        else:
                            merged.append(ii); carry = None
                    if carry is not None:
                        if merged:
                            merged[-1] = np.concatenate([merged[-1], carry])
                        else:
                            unres |= True
                            continue
                    for ii in merged:
                        nb, xb = n[ii].sum(), X[:, ii].sum(1)
                        ok &= O.cp_lo(xb, nb) >= 0.92
                        bandp.append(stats.binom.cdf(xb, nb, 0.95))
                if bandp:
                    ok &= ~O.holm(np.column_stack(bandp))
                for _g, ii in nfp.items():
                    ok &= O.cp_lo(X[:, ii].sum(1), n[ii].sum()) >= 0.92
                pass12[(scen, b, F)] = ok & ~unres & w3[b]
    print(f"OC ({nsim} simulated runs, seed {OC_SEED}): rules 1', 2', 3' (b) from probes/r52_oc.py's plug-in on D3 "
          "(ATT bands on the control-only count); rule 3' (a) from the OC stream's per-cell shares")
    for scen in ("plug-in", "D3 - 0.005"):
        for lab, col in (("D4 count", "c_lab_d4"), ("D5 count", "c_lab_d5")):
            p3 = {F: sim_3a({(c, e): float((g[col] >= F).mean()) for (c, e), g in df.groupby(["cell", "est"])},
                            rng, nsim) for F in FS}
            chosen = np.full(nsim, "rule 6'", dtype=object)
            done = np.zeros(nsim, bool)
            for b in O.BS:
                for F in FS:
                    hit = pass12[(scen, b, F)] & p3[F] & ~done
                    chosen[hit] = f"b={b},F={F}" if b != O.BS[-1] else "review (top of grid)"
                    done |= hit
            vals, cnt = np.unique(chosen, return_counts=True)
            f15 = float(np.mean([c.endswith("F=15") for c in chosen]))
            p6 = float(np.mean(chosen == "rule 6'"))
            print(f" {scen:10s} {lab}: P(3' (a)) by F " + ", ".join(f"{F}: {p3[F].mean():.3f}" for F in FS) +
                  f"; P(rule 6') {p6:.3f}; P(F = 15) {f15:.3f}")
            print("    selected: " + ", ".join(f"{v} {c / nsim:.3f}" for v, c in
                                              sorted(zip(vals, cnt), key=lambda x: -x[1])))
            print("    rules 1'/2'/3'(b) alone, P(pass) at F=15 and F=20 by b: " +
                  ", ".join(f"b={b} {pass12[(scen, b, 15)].mean():.3f}/{pass12[(scen, b, 20)].mean():.3f}"
                            for b in O.BS))


def main():
    p = argparse.ArgumentParser()
    p.add_argument("cmd", choices=("fit", "plumbing", "oc"))
    p.add_argument("--out", required=True)
    p.add_argument("--stream", choices=STREAMS)
    p.add_argument("--jobs", type=int, default=1)
    p.add_argument("--reps", type=int, default=None)
    a = p.parse_args()
    if a.cmd == "fit":
        fit(a.stream, a.out, a.jobs, a.reps)
    elif a.cmd == "plumbing":
        plumbing(a.out)
    else:
        oc(a.out)


if __name__ == "__main__":
    main()
