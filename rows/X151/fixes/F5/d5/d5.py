"""X151-F5 D5, the fresh selection and validation run (plan rev 5.2, section 6b.5): library fits.

Each replicate is fitted once. Per replicate and estimand the unit file stores everything the
selection reads at every (b, F) of the grid without a refit (declaration.md "Stored per fit"):
psi, the shipped se, lo and hi, the reference df, the label; per arm vs, vs_cl, Kish, the bound
share, the unbounded-mass share, the sigma-weighted count and the derived weighted count; the
share-weighted and pooled-H contrast counts; the pooled ATT counts `vs_attpool` and `vscl_attpool`
(new in D5); c_lab and c_fac (for the ATT, c_lab is `vs_attpool` and c_fac stays on the control
block, `d5laws.label_factor`); the constancy flag; the counts on the true propensity under the fit's bounds; and, for each b in 0..4, the corrected interval
`lo_b{b}`, `hi_b{b}` formed through the library's own interval rule (`emulate`), with the df it
used (`df_c`). F enters only through c_lab, so the selection reads every F from these columns.

The library change of plan 6b.7 has not landed at the cleverly commit this run pins (a8e33bfe), so
the corrected interval is formed here, not by the library (declaration.md "Readings", R1):
`interval_reference` on the estimate with its variance times the multiplier 1 + (2 + b)/c_fac and
its reference df capped at c_lab - 1, keeping the shipped interval shape (`emulate`). The literal
reading of 6b.7 item 1 (reference_df set on every estimate, which at this commit turns an
unclustered range-logit or MOVER interval into an identity t interval) is stored beside it as
`xlo_b{b}`, `xhi_b{b}`, report-only.

Usage (runner-brief.md; every command sets the thread variables to 1 itself):
  python d5.py routing --out DIR [--jobs J]                 # before phase A: the routed readings
  python d5.py run --out DIR --phase A|SL|B [--shard i/k] [--jobs J]
  python d5.py run ... --smoke [--cells a,b] [--reps R] [--unit U] [--seed-name S]
  python d5.py status --out DIR --phase P [--shard i/k]
  python d5.py plan --phase P [--shard i/k]
  python d5.py truths                                       # recompute truths.json (committed)
  python d5.py key                                          # the checkpoint key of this checkout

Phases: A (the 60 `C=1` cells), SL (the SuperLearner residual cell and the pre-pilot extension),
both at the plans commit RUN; B (the SuperLearner calibration cell), at RUN_B, the commit that adds
calibration.json. `run --phase A` without --smoke refuses to start until routing.json exists under
the key: the routing is computed before any fit.

Checkpoints, keyed on commit: each unit (replicates [a, b) of a cell) is written atomically to
DIR/<plans commit[:10]>_<cleverly commit[:10]>/<cell>/<a>-<b>.csv.gz (suffix -smoke on the key
for a smoke). A restart at the same commits skips every unit whose file exists.

Seeds: replicate `rep` of cell `c` uses the SeedSequence with entropy crc32("x151-f5-d5") and spawn
key (crc32(c), rep), as D3 with this prefix; its two spawned children seed the data draw and the
learners' `random_state`. No D3 or D4 replicate is reused: the entropy differs.
"""
from __future__ import annotations

import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS",
           "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

import argparse  # noqa: E402
import dataclasses  # noqa: E402
import json  # noqa: E402
import subprocess  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402
import typing  # noqa: E402
import zlib  # noqa: E402

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
D3DIR = os.path.join(HERE, "..", "d3")
sys.path.insert(0, HERE)
sys.path.insert(1, D3DIR)

import d3  # noqa: E402  (D3's fit settings: d3.fit)
import d5cells as C  # noqa: E402
import d5laws as L  # noqa: E402

CLEVERLY_COMMIT = "a8e33bfe54560aaab0459c1cd89ac5bfeda4e109"
SEED_NAME = "x151-f5-d5"
SMOKE_SEED = "x151-f5-d5-smoke"
TRUTHS_PATH = os.path.join(HERE, "truths.json")
PHASES = ("A", "SL", "B")
ROUTE_MIN = C.ROUTE_MIN               # routed when min(p1 t_c_fac, p1 t_c_lab) >= 400 (C.routed)
PLANS_PATHS = (HERE, D3DIR, os.path.join(L.L3.D2, "d2.py"), os.path.join(L.L3.D2, "cells.py"),
               os.path.join(L.L3.D2, "family.py"), os.path.join(L.L3.D2, "truths.json"),
               os.path.join(L.L3.S1, "_law.py"))
C_FAC_MIN, DF_MIN = 1.01, 1.0         # r51_oc.mult's guards


# ------------------------------------------------------------------------------- seeds
def rep_seeds(cell_name, rep, seed_name=SEED_NAME):
    return d3.rep_seeds(cell_name, rep, seed_name)


# ------------------------------------------------------------------------------- intervals
def _with_df(x, cap):
    object.__setattr__(x, "small_sample_df", float(cap))   # init=False field, computed in __post_init__
    return x


def _t_df(e, cap):
    """The curve t df of a capped unclustered estimate: cap, or min(its own curve df, cap) when it
    already declared the curve t reference (min(reference_df, cap) on the unclustered side)."""
    if e.curve_t_reference and e.small_sample_df is not None:
        return min(float(e.small_sample_df), float(cap))
    return float(cap)


class _Interval(typing.NamedTuple):
    lower: float
    upper: float
    interval_scale: str


def _mover_t(e2, comps):
    """Correlated MOVER of a bounded difference over its components' own limits.

    The library's `_mover_interval` with each component's range-logit limits read under the
    component's own reference (here the t of `curve_t_reference` at the capped df) in place of the
    normal: the component limits are the components' own `ci`, and the correlation is implied by
    the three (multiplied) variances as in the library. With every df infinite it reproduces
    `interval_reference(e2)` (test_d5_select.py, test_emulate_*)."""
    from cleverly.inference.influence import implied_correlation, mover_ci
    if e2.policy is not None:
        raise RuntimeError("emulation: a policy-weighted MOVER difference is not emulated")
    lims = [tuple(map(float, c.ci)) for c in comps]
    rho = implied_correlation(e2._default_variance(), comps[0]._default_variance(), comps[1]._default_variance())
    if not np.isfinite(rho):
        return _Interval(float("nan"), float("nan"), "mover")
    lo, hi = mover_ci(float(comps[0].psi), lims[0], float(comps[1].psi), lims[1], correlation=rho)
    return _Interval(float(lo), float(hi), "mover")


def emulate(e, m, cap):
    """The corrected interval (6b.7 item 1) through `interval_reference`, keeping the shipped shape.

    Clustered: variance x m, reference_df = min(reference_df or inf, cap). Unclustered: variance
    x m and the curve's t reference at df cap (the library floors it at 5). A MOVER difference
    scales and caps each component with the difference's m and cap, and its limits are correlated
    MOVER over the components' own (t) range-logit limits (`_mover_t`): at a8e33bfe the library's
    MOVER reads normal component limits whatever their reference, so `interval_reference` alone
    would drop the df cap on every unclustered contrast. Returns (interval with .lower, .upper,
    .interval_scale; df used or None for z)."""
    from cleverly.inference.influence import interval_reference
    R = dataclasses.replace
    if e.n_clusters < e.n:
        ref = cap if e.reference_df is None else min(float(e.reference_df), cap)
        e2 = R(e, variance=e.variance * m, reference_df=ref)
        return interval_reference(e2), e2.effective_df
    if e.interval_scale == "mover":
        comps = tuple(_with_df(R(c, variance=c.variance * m, curve_t_reference=True), _t_df(c, cap))
                      for c in e.components)
        e2 = R(e, variance=e.variance * m, components=comps)
        if e2.interval_scale != "mover":
            raise RuntimeError(f"emulation changed the interval scale: mover -> {e2.interval_scale}")
        return _mover_t(e2, comps), comps[0].effective_df
    e2 = _with_df(R(e, variance=e.variance * m, curve_t_reference=True), _t_df(e, cap))
    if e2.interval_scale != e.interval_scale:
        raise RuntimeError(f"emulation changed the interval scale: {e.interval_scale} -> {e2.interval_scale}")
    return interval_reference(e2), e2.effective_df


def literal(e, m, cap):
    """Report-only: reference_df = min(reference_df or inf, cap) set on every estimate."""
    from cleverly.inference.influence import interval_reference
    ref = cap if e.reference_df is None else min(float(e.reference_df), cap)
    kw = {"variance": e.variance * m, "reference_df": ref}
    if e.components is not None and e.n_clusters == e.n:
        kw["components"] = None            # an identity-scale difference refuses components
    return interval_reference(dataclasses.replace(e, **kw))


def multiplier(c_fac, b):
    return 1.0 + (2.0 + b) / max(float(c_fac), C_FAC_MIN)


def corrected(e, c_lab, c_fac):
    """{lo_b*, hi_b*, xlo_b*, xhi_b*, df_c, scale_c} for b in the grid."""
    out = {}
    ok = e is not None and np.isfinite(c_lab) and np.isfinite(c_fac)
    cap = max(float(c_lab) - 1.0, DF_MIN) if ok else np.nan
    out["cap"] = cap
    for b in C.BS:
        if not ok:
            out.update({f"lo_b{b}": np.nan, f"hi_b{b}": np.nan, f"xlo_b{b}": np.nan, f"xhi_b{b}": np.nan})
            continue
        m = multiplier(c_fac, b)
        ir, df = emulate(e, m, cap)
        out[f"lo_b{b}"], out[f"hi_b{b}"] = float(ir.lower), float(ir.upper)
        if b == 0:
            out["df_c"] = float(df) if df is not None else np.inf
            out["scale_c"] = str(ir.interval_scale)
        try:
            xr = literal(e, m, cap)
            out[f"xlo_b{b}"], out[f"xhi_b{b}"] = float(xr.lower), float(xr.upper)
        except Exception:                  # report-only; a refusal is recorded as NaN
            out[f"xlo_b{b}"], out[f"xhi_b{b}"] = np.nan, np.nan
    if not ok:
        out["df_c"], out["scale_c"] = np.nan, ""
    return out


# ------------------------------------------------------------------------------- one fit
def _lib(e):
    from cleverly.exceptions import CapabilityError
    row = {"psi": float(e.psi), "label": str(e.support.label), "row": str(e.support.row),
           "scale": str(e.interval_scale), "n_clusters": int(e.n_clusters),
           "ref_df": float(e.reference_df) if e.reference_df is not None else np.nan,
           "eff_df": float(e.effective_df) if e.effective_df is not None else np.nan}
    try:
        se, ci = e.std_error, e.ci
    except CapabilityError:            # psi on the parameter's boundary: no SE or interval
        se, ci = None, None
        row["label"] = "boundary:" + row["label"]
    row["se"] = float(se) if se is not None else np.nan
    row["lo"], row["hi"] = (float(ci[0]), float(ci[1])) if ci is not None else (np.nan, np.nan)
    return row, (e if se is not None else None)


def fit_counts(r, d, P_true, arms, clustered):
    A = d["A"].to_numpy().astype(float); w = d["w"].to_numpy().astype(float)
    cl = d["cl"].to_numpy() if clustered else None
    lb, ub = r.config.g_bounds
    lbc, ubc = r.config.g_bounds_conditional
    prop = r.nuisance.propensity
    cols = [prop.column_for(a) for a in arms]
    P = np.asarray(r.nuisance.bounded_propensity((lb, ub)), float)[:, cols]
    Praw = np.asarray(prop.values, float)[:, cols]
    binary = len(arms) == 2
    Pc = np.asarray(r.nuisance.bounded_propensity((lbc, ubc)), float)[:, cols] if binary else None
    Q = r.nuisance.outcome.arms
    Qbar = {a: np.asarray(Q[a], float) for a in arms}
    out = {"lb": float(lb), "lbc": float(lbc)}
    out.update(L.all_counts(A, w, P, Pc, Praw, arms, cl, lb, lbc, Qbar))
    out.update(L.true_counts(A, w, P_true, arms, cl, (lb, ub), (lbc, ubc)))
    out["const_cl"] = float(L.const_within_clusters(A, d["cl"].to_numpy())) if clustered else np.nan
    return out


def contrast_cols(est, cnt, arms):
    ja = L.est_arms(est, arms)
    if len(ja) != 2:
        return {"c_sw": np.nan, "c_pool": np.nan, "c_share": np.nan}
    j0, j1 = ja
    return {"c_sw": cnt[f"csw_{j1}v{j0}"], "c_pool": cnt[f"cpool_{j1}v{j0}"], "c_share": cnt[f"share_{j1}v{j0}"]}


def one_rep(cell, rep, truths, seed_name):
    rng, rs = rep_seeds(cell["name"], rep, seed_name)
    d, cov, P_true, arms = L.draw(cell, rng)
    r = d3.fit(cell, d, cov, rs)
    clustered = bool(cell["id"])
    cnt = fit_counts(r, d, P_true, arms, clustered)
    rows = []
    for est in cell["estimands"]:
        lib, e = _lib(r[est])
        c_lab, c_fac = L.label_factor(est, cnt, arms, clustered)
        t_lab, t_fac = L.label_factor(est, cnt, arms, clustered, prefix="t_")
        row = {"rep": rep, "est": est, "truth": truths[est], **lib, "clustered": int(clustered),
               "c_lab": c_lab, "c_fac": c_fac, "t_c_lab": t_lab, "t_c_fac": t_fac,
               "c_kish": L.est_count(est, cnt, arms, "kish"), "c_sigw": L.est_count(est, cnt, arms, "sw"),
               "c_wd": L.est_count(est, cnt, arms, "wd"), "c_bs": L.est_count(est, cnt, arms, "bs", agg=max),
               "c_um": L.est_count(est, cnt, arms, "um", agg=max),
               **contrast_cols(est, cnt, arms), **corrected(e, c_lab, c_fac), **cnt}
        rows.append(row)
    return rows


# ------------------------------------------------------------------------------- routing
def route_rep(cell, rep, seed_name):
    """{est: (t_c_lab, t_c_fac)} of one replicate: the true-g counts, from the draw alone (no fit, no
    outcome read)."""
    rng, _ = rep_seeds(cell["name"], rep, seed_name)
    d, _cov, P_true, arms = L.draw(cell, rng)
    A = d["A"].to_numpy().astype(float); w = d["w"].to_numpy().astype(float)
    clustered = bool(cell["id"])
    cl = d["cl"].to_numpy() if clustered else None
    bounds, bounds_c = L.auto_bounds(w)          # w = 1 unless the law is weighted: n, else the Kish n
    t = L.true_counts(A, w, P_true, arms, cl, bounds, bounds_c)
    return {est: L.label_factor(est, t, arms, clustered, prefix="t_") for est in cell["estimands"]}


def route_cell(args):
    name, reps, seed_name = args
    cell = C.BY_NAME[name]
    vals = {est: [] for est in cell["estimands"]}
    for rep in range(reps):
        for est, v in route_rep(cell, rep, seed_name).items():
            vals[est].append(v)
    return name, vals


def routing(cells, reps, seed_name, jobs):
    todo = [(c["name"], min(reps or c["R"], c["R"]), seed_name) for c in cells if c["cross_fit"] and c["phase"] == "A"]
    if jobs == 1:
        res = list(map(route_cell, todo))
    else:
        import multiprocessing as mp
        with mp.get_context("fork").Pool(jobs) as pool:
            res = pool.map(route_cell, todo)
    out = []
    p1 = lambda v: float(np.nanpercentile(v, 1)) if np.isfinite(v).any() else np.nan  # noqa: E731
    for name, vals in res:
        for est, v in vals.items():
            v = np.asarray(v, float)                  # (reps, 2): t_c_lab, t_c_fac
            p1_lab, p1_fac = p1(v[:, 0]), p1(v[:, 1])
            out.append({"cell": name, "est": est, "n": int(v.shape[0]), "p1": p1_fac, "p1_lab": p1_lab,
                        "median": float(np.nanmedian(v[:, 1])), "median_lab": float(np.nanmedian(v[:, 0])),
                        "routed": C.routed(name, p1_fac, p1_lab), "forced_gated": name in C.CONTROLS_CL})
    return out


# ------------------------------------------------------------------------------- units
def unit_path(out, key, name, a, b):
    return os.path.join(out, key, name, f"{a:05d}-{b:05d}.csv.gz")


def run_unit(args):
    out, key, name, a, b, meta = args
    cell = C.BY_NAME[name]
    path = unit_path(out, key, name, a, b)
    if os.path.exists(path):
        return name, a, b, 0.0, 0, "skip"
    truths = load_truths()[name]
    rows, nerr = [], 0
    t0 = time.process_time()
    for rep in range(a, b):
        t = time.process_time()
        try:
            rr = one_rep(cell, rep, truths, meta["seed_name"])
            err = ""
        except Exception as ex:  # recorded, never raised: a failed fit is a counted replicate
            err = f"{type(ex).__name__}: {str(ex)[:300]}"
            rr = [{"rep": rep, "est": est, "truth": truths[est]} for est in cell["estimands"]]
            nerr += 1
        cpu = time.process_time() - t
        for x in rr:
            x["err"] = err; x["cpu"] = cpu
        rows += rr
    df = pd.DataFrame(rows)
    for k in ("plans_commit", "cleverly_commit", "seed_name"):
        df[k] = meta[k]
    df["cell"] = name
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path[:-3] + f".tmp{os.getpid()}"
    df.to_csv(tmp, index=False, compression="gzip")
    os.replace(tmp, path)
    return name, a, b, time.process_time() - t0, nerr, "done"


def phase_cells(phase):
    return [c for c in C.CELLS if c["phase"] == phase]


def units(cells, reps=None, unit=None):
    U = []
    for c in cells:
        R = c["R"] if reps is None else min(reps, c["R"])
        u = unit or c["unit"]
        for a in range(0, R, u):
            U.append((c["name"], a, min(R, a + u)))
    return U


def unit_cost(u):
    return (u[2] - u[1]) * C.BY_NAME[u[0]]["cost"]


def shard_units(U, i, k):
    """Greedy longest-first assignment of units to k shards; deterministic."""
    load = [0.0] * k; assign = [[] for _ in range(k)]
    for u in sorted(U, key=lambda u: (-unit_cost(u), u)):
        j = min(range(k), key=lambda j: (load[j], j))
        assign[j].append(u); load[j] += unit_cost(u)
    return sorted(assign[i - 1], key=lambda u: (u[0], u[1])), load


# ------------------------------------------------------------------------------- provenance
def provenance():
    import cleverly
    croot = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(cleverly.__file__))))
    g = d3._git
    return {"plans_commit": g(HERE, "rev-parse", "HEAD"),
            "plans_dirty": bool(g(HERE, "status", "--porcelain", "--untracked-files=all", "--", *PLANS_PATHS)),
            "cleverly_commit": g(croot, "rev-parse", "HEAD"),
            "cleverly_dirty": bool(g(croot, "status", "--porcelain", "--", "src")),
            "cleverly_path": cleverly.__file__, "python": sys.version.split()[0], "numpy": np.__version__,
            "pandas": pd.__version__, "scipy": __import__("scipy").__version__,
            "sklearn": __import__("sklearn").__version__, "nproc": os.cpu_count()}


def run_key(meta, smoke):
    k = f"{meta['plans_commit'][:10] or 'nogit'}_{meta['cleverly_commit'][:10] or 'nogit'}"
    return k + "-smoke" if smoke else k


def load_truths():
    with open(TRUTHS_PATH) as fh:
        return json.load(fh)


def select_cells(phase, arg):
    cells = phase_cells(phase)
    if not arg:
        return cells
    names = arg.split(",")
    bad = [n for n in names if n not in C.BY_NAME or C.BY_NAME[n]["phase"] != phase]
    if bad:
        raise SystemExit(f"unknown cells for phase {phase}: {bad}")
    return [C.BY_NAME[n] for n in names]


def guard(meta, a):
    if a.seed_name == SEED_NAME and a.smoke:
        raise SystemExit(f"run guard: a smoke never draws the run's seed stream; use --seed-name {SMOKE_SEED}")
    if a.seed_name != SEED_NAME and not a.smoke:
        raise SystemExit("run guard: --seed-name is for smoke runs only (add --smoke)")
    if not a.smoke:
        if not meta["plans_commit"]:
            raise SystemExit(f"run guard: the plans files are not a git checkout at a recorded commit: {meta}")
        if meta["plans_dirty"] or meta["cleverly_dirty"] or meta["cleverly_commit"] != CLEVERLY_COMMIT:
            raise SystemExit(f"run guard: plans or cleverly files changed, or cleverly not at {CLEVERLY_COMMIT}: {meta}")
        if a.reps is not None or a.cells or a.unit is not None:
            raise SystemExit("run guard: --reps, --cells and --unit are for smoke runs only (add --smoke)")


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument("cmd", choices=("run", "routing", "status", "plan", "truths", "key"))
    p.add_argument("--out"); p.add_argument("--phase", choices=PHASES, default="A")
    p.add_argument("--cells"); p.add_argument("--shard", default="1/1")
    p.add_argument("--jobs", type=int, default=1); p.add_argument("--reps", type=int); p.add_argument("--unit", type=int)
    p.add_argument("--smoke", action="store_true", help="allow a dirty tree; requires another seed name")
    p.add_argument("--seed-name", default=None, help=f"smoke only: default {SMOKE_SEED} with --smoke")
    a = p.parse_args(argv)
    if a.seed_name is None:
        a.seed_name = SMOKE_SEED if a.smoke else SEED_NAME
    if a.cmd == "truths":
        T = {c["name"]: {e: L.law_truths(c["law"])[e] for e in c["estimands"]} for c in C.C1 + C.sl_cells(0.05)}
        T.pop("SLcal_noid")            # the mix truths do not depend on lo; keyed once for any lo
        T["SLcal_noid"] = {e: L.law_truths(C._mix(30, 0.9, 0.05))[e] for e in ("ate", "ey1")}
        with open(TRUTHS_PATH, "w") as fh:
            json.dump(T, fh, indent=1, sort_keys=True)
        print(f"{len(T)} cells written to {TRUTHS_PATH}"); return
    meta = provenance()
    if a.cmd == "key":
        print(run_key(meta, a.smoke)); return
    key = run_key(meta, a.smoke)
    if a.cmd == "routing":
        guard(meta, a)
        cells = select_cells("A", a.cells)
        t0 = time.time()
        res = routing(cells, a.reps, a.seed_name, a.jobs)
        doc = {"rule": f"routed when min(p1 t_c_fac, p1 t_c_lab), the declared factor and label counts on the "
                       f"true bounded g, >= {ROUTE_MIN:g}; "
                       "clustered controls always gated; in-sample and report-only cells never routed",
               "seed_name": a.seed_name, "meta": meta, "readings": res,
               "routed": sorted([x["cell"], x["est"]] for x in res if x["routed"])}
        os.makedirs(os.path.join(a.out, key), exist_ok=True)
        path = os.path.join(a.out, key, "routing.json")
        with open(path + ".tmp", "w") as fh:
            json.dump(doc, fh, indent=1)
        os.replace(path + ".tmp", path)
        print(f"{time.strftime('%H:%M:%S')} routing: {len(res)} cross-fitted readings, {len(doc['routed'])} routed, "
              f"{time.time() - t0:.0f} s wall; wrote {path}", flush=True)
        return
    i, k = map(int, a.shard.split("/"))
    U = units(select_cells(a.phase, a.cells), a.reps, a.unit)
    mine, load = shard_units(U, i, k)
    if a.cmd == "plan":
        print(f"phase {a.phase} shard {i}/{k}: {len(mine)} units, {sum(u[2] - u[1] for u in mine)} replicates, "
              f"{sum(unit_cost(u) for u in mine) / 3600:.2f} CPU-h; shard loads (CPU-h) {[round(x / 3600, 2) for x in load]}")
        for u in mine:
            print(*u)
        return
    if a.cmd == "status":
        done = [u for u in mine if os.path.exists(unit_path(a.out, key, *u))]
        nd = sum(u[2] - u[1] for u in done); nt = sum(u[2] - u[1] for u in mine)
        print(f"phase {a.phase} shard {i}/{k} key {key}: units {len(done)}/{len(mine)}, replicates {nd}/{nt}")
        return
    meta["seed_name"] = a.seed_name
    meta["study"] = "X151-F5 D5"
    guard(meta, a)
    if a.phase == "B" and "SLcal_noid" not in C.BY_NAME:
        raise SystemExit("run guard: phase B needs calibration.json (d5_select.py calibration), committed")
    if a.phase == "A" and not a.smoke and not os.path.exists(os.path.join(a.out, key, "routing.json")):
        raise SystemExit("run guard: phase A runs after `d5.py routing` has written routing.json under the key")
    os.makedirs(os.path.join(a.out, key), exist_ok=True)
    with open(os.path.join(a.out, key, f"provenance-{a.phase}-{i}of{k}.json"), "w") as fh:
        json.dump(meta, fh, indent=1)
    todo = [(a.out, key, *u, meta) for u in mine]
    print(f"{time.strftime('%H:%M:%S')} phase {a.phase} shard {i}/{k}: {len(mine)} units, jobs {a.jobs}, key {key}, "
          f"{meta}", flush=True)
    n_done = 0
    if a.jobs == 1:
        it = map(run_unit, todo)
    else:
        import multiprocessing as mp
        pool = mp.get_context("fork").Pool(a.jobs, maxtasksperchild=20)
        it = pool.imap_unordered(run_unit, sorted(todo, key=lambda t: -unit_cost(t[2:5])))
    for name, ua, ub, cpu, nerr, what in it:
        n_done += 1
        if what == "done":
            print(f"{time.strftime('%H:%M:%S')} {n_done}/{len(todo)} {name} {ua}-{ub} cpu/rep {cpu / (ub - ua):.3f}s "
                  f"errors {nerr}", flush=True)
    print(f"{time.strftime('%H:%M:%S')} phase {a.phase} shard {i}/{k} finished", flush=True)


if __name__ == "__main__":
    main()
