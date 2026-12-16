#!/usr/bin/env python
"""X158 A1 driver (A1-plan.md Rev 9, declared).

    python driver.py --cell <name> --start <r0> --count <k> [--out <dir>]
    python driver.py --smoke [--out <dir>]

``--start`` is the replicate index within the cell (0-based); replicate ``r`` uses seed
``first_seed + r`` of the cell's declared stream.  One JSONL line per fit goes to
``<out>/<cell>/chunk_<r0>_<k>.jsonl``; after each line the seed is appended to the chunk's
``.ckpt`` file, and a restart with the same arguments skips every seed the checkpoint holds.

Per fit and pair (the declaration's "Per-fit records"): the library TMLE estimate, SE, interval,
label and sample Kish; the paired one-step and its SE (``ddof=1``) on the captured density, the
rebuilt rule and the oracle ``Q``; the two mutated one-steps of C-interior (without the residual,
residual sign flipped); the true-``g`` one-step and re-target; the node Kish; the population
Kish.  Per fit: the oracle density statistic and the density's largest error.

Every fit runs the validity check: ``target_pair`` on the captured density, rule and ``Q`` must
reproduce the library's estimate to 1e-10 at every pair, or the run stops.  Oracle cells read the
density check (median of the per-fit statistic below 10%) every 20 fits and at chunk end, over
every fit of the cell in ``<out>/<cell>/``; a failing reading stops the run.
"""

from __future__ import annotations

import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "VECLIB_MAXIMUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

import argparse  # noqa: E402
import glob  # noqa: E402
import hashlib  # noqa: E402
import json  # noqa: E402
import platform  # noqa: E402
import subprocess  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402
import warnings  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import numpy as np  # noqa: E402

from law import (  # noqa: E402
    CELLS,
    PINNED_COMMIT,
    SMOKE_CELLS,
    SMOKE_CONTROL_SEEDS,
    SMOKE_SEEDS,
    TMLE_ROOT,
    ContrastHazard,
    ContrastQ,
    L,
    OracleHazard,
    OracleQ,
    Qf,
)
import truths as T  # noqa: E402

import cleverly.estimators.dose_response as M  # noqa: E402
from cleverly.dose_response import composite_rule, density_breaks, target_pair  # noqa: E402
from cleverly.estimators import DoseResponseTMLE  # noqa: E402
from cleverly.exceptions import DataError  # noqa: E402
from cleverly.learners.density import bin_edges, default_density_bins  # noqa: E402
from tests.studies.dose_response import hazard_learner  # noqa: E402

VALIDITY_TOL = 1e-10
DENSITY_BOUND = 0.10
PER_DRAW_BOUND = 0.1
DENSITY_EVERY = 20
#: Gated cells first, then the readings; the contrast pilot is listed on its own.
RUN_ORDER = ("alarm-a-2000", "alarm-a-4000", "dial", "contrast", "alarm-a-1000", "alarm-b",
             "alarm-a-lin", "twin")

# ------------------------------------------------------------------------ capturing

_CAP: dict = {}
_fit_nuisances = M.fit_nuisances


def _capturing_fit_nuisances(*args, **kwargs):
    out = _fit_nuisances(*args, **kwargs)
    _CAP["density"] = out.density
    return out


M.fit_nuisances = _capturing_fit_nuisances


class ValidityError(RuntimeError):
    pass


class DensityCheckError(RuntimeError):
    pass


def _clever(weight, g):
    """``w / g`` where the weight is nonzero and the density positive, zero elsewhere."""
    return np.divide(weight, g, out=np.zeros(np.broadcast(weight, g).shape),
                     where=(weight != 0) & (g > 0))


def weighted_median(x: np.ndarray, w: np.ndarray) -> float:
    """``x[k]`` at the first cumulative weight reaching half the total (review 7's ``wmed``)."""
    o = np.argsort(x, kind="stable")
    c = np.cumsum(w[o])
    return float(x[o][np.searchsorted(c, 0.5 * c[-1])])


def _q(cell, frame, a):
    """The oracle's closed-form ``Q`` at doses ``a`` (``(n,)`` or ``(1, K)`` against the rows)."""
    if cell.law == "contrast":
        W = frame[["W1", "W2", "W3"]].to_numpy()
        if np.ndim(a) == 1:
            return L.q_bar(a, W)
        return np.column_stack([L.q_bar(np.full(len(W), x), W) for x in np.ravel(a)])
    w1 = frame["W1"].to_numpy()
    w2 = frame["W2"].to_numpy()
    if np.ndim(a) == 1:
        return Qf(a, w1, w2)
    return Qf(a, w1[:, None], w2[:, None])


def _learners(cell, edges, oracle_b):
    if cell.law == "contrast":
        return ContrastQ(), ContrastHazard(edges=edges)
    if cell.arm == "b":
        return OracleQ(), hazard_learner(2)
    return OracleQ(), OracleHazard(edges=edges, b=cell.b if oracle_b is None else oracle_b)


def fit_one(cell, seed: int, *, mutate: bool = False, oracle_b: float | None = None) -> dict:
    """One replicate: the library fit and every declared per-fit and per-pair record."""
    frame = cell.sample(seed)
    n = cell.n
    a = frame["A"].to_numpy()
    y = frame["Y"].to_numpy()
    curve = cell.curve()
    edges = bin_edges(a, default_density_bins(n))
    q_learner, g_learner = _learners(cell, edges, oracle_b)
    estimator = DoseResponseTMLE(curve, outcome_learner=q_learner, treatment_learner=g_learner,
                                 fluctuation=cell.fluctuation, random_state=seed)
    _CAP.clear()
    t0 = time.time()
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            result = estimator.fit(frame, outcome="Y", treatment="A",
                                   covariates=cell.covariates())
    except DataError as ex:
        return dict(cell=cell.name, seed=seed, n=n, refused=repr(ex), sec=time.time() - t0)
    lib_sec = time.time() - t0
    density = _CAP["density"]
    if not np.allclose(density.edges, edges):
        raise ValidityError(f"{cell.name} seed {seed}: captured density edges differ")

    # 1. The rule, as _quadrature builds it, and its masses.
    breaks = density_breaks(edges)
    rule = curve.quadrature(breaks)
    lo, hi = curve.support
    node_all, mass_all = composite_rule(lo, hi, np.concatenate([curve.breaks(), breaks]),
                                        int(curve.nodes_per_piece))
    if not np.array_equal(node_all, rule.nodes):
        raise ValidityError(f"{cell.name} seed {seed}: rebuilt masses do not match the rule")
    keep = np.flatnonzero(rule.used())
    nodes = rule.nodes[keep]
    mass = mass_all[keep]
    weights = rule.weights[:, keep]

    # 2. The fit's density at the observed doses and every used node.
    g_obs = density.density_at(a)
    g_nodes = np.column_stack([density.density_at(np.full(n, x)) for x in nodes])
    # 3. Q (closed form) and the true g.
    q_obs = _q(cell, frame, a)
    q_nodes = _q(cell, frame, nodes[None, :])
    g0 = T.true_density(cell.name, frame)
    g0_obs = g0(a)
    g0_nodes = g0(nodes[None, :])

    if mutate:  # the validity control: the density read one bin off at the observed dose
        bins = density.bin_of(a)
        shift = np.clip(bins + 1, 0, len(edges) - 2)
        g_mut = density.density_at(np.where(bins >= 0, 0.5 * (edges[shift] + edges[shift + 1]), a))

    ones = np.ones(n)
    rows = []
    support = {(s.bandwidth, s.dose): s for s in result.pair_support}
    w_obs_sq = np.zeros(n)
    for p, (h, a0) in enumerate(curve.pairs):
        wt = weights[p]
        u = wt != 0
        w_obs = curve.weight(h, a0, a)
        w_nodes = curve.weight(h, a0, nodes[u])
        w_obs_sq += w_obs * w_obs
        est = result.estimate(h, a0)
        ps = support[(h, a0)]
        lo_ci, hi_ci = est.plugin_interval

        h_obs = _clever(w_obs, g_obs)
        h_nodes = _clever(w_nodes[None, :], g_nodes[:, u])
        rt = target_pair(y, q_obs, q_nodes[:, u], h_obs, h_nodes, wt[u], ones,
                         fluctuation=cell.fluctuation)
        diff = abs(rt.psi - est.psi)
        if not diff <= VALIDITY_TOL:
            raise ValidityError(f"{cell.name} seed {seed} pair ({h}, {a0}): re-target "
                                f"{rt.psi!r} vs library {est.psi!r} (|diff| {diff:.3e})")
        plug = q_nodes[:, u] @ wt[u]
        resid = h_obs * (y - q_obs)
        onestep = plug + resid
        os_se = float(onestep.std(ddof=1) / np.sqrt(n))

        h0_obs = _clever(w_obs, g0_obs)
        h0_nodes = _clever(w_nodes[None, :], g0_nodes[:, u])
        os0 = plug + h0_obs * (y - q_obs)
        rt0 = target_pair(y, q_obs, q_nodes[:, u], h0_obs, h0_nodes, wt[u], ones,
                          fluctuation=cell.fluctuation)

        node_kish = n * float(np.abs(wt[u]).sum()) ** 2 / float(
            np.mean(_clever((wt[u] ** 2 / mass[u])[None, :], g_nodes[:, u]).sum(axis=1)))
        row = dict(
            h=h, a0=a0, T=T.truth(cell.name, h, a0),
            psi=est.psi, se=est.std_error, lo=float(lo_ci), hi=float(hi_ci),
            label=est.support.label, inference=est.inference, kish=float(ps.kish),
            node_kish=node_kish, pop_kish=T.cell_population_kish(cell.name, h, a0),
            os=float(onestep.mean()), os_se=os_se,
            noR=float(plug.mean()), flip=float((plug - resid).mean()),
            os_g0=float(os0.mean()), os_g0_se=float(os0.std(ddof=1) / np.sqrt(n)),
            rt_g0=rt0.psi, rt_g0_se=float(rt0.influence_curve.std(ddof=1) / np.sqrt(n)),
            validity_diff=diff,
        )
        if mutate:
            hm = _clever(w_obs, g_mut)
            rtm = target_pair(y, q_obs, q_nodes[:, u], hm, h_nodes, wt[u], ones,
                              fluctuation=cell.fluctuation)
            row["mutation_diff"] = abs(rtm.psi - est.psi)
        rows.append(row)

    # The oracle density statistic: the weighted median of |g_hat / g - 1| over every pair,
    # observed dose and node.  The error at a (row, dose) is the same for every pair, so each
    # atom carries its pairs' summed weight: sum_p w_p(A_i)^2 / g(A_i)^2 at the observed doses
    # and sum_p (m_k w_pk)^2 / g(a_k | W_i)^2 at the nodes (the same weighted median).
    err_obs = np.abs(g_obs / g0_obs - 1)
    err_nodes = np.abs(g_nodes / g0_nodes - 1)
    wgt_obs = w_obs_sq / g0_obs ** 2
    wgt_nodes = (weights ** 2).sum(axis=0)[None, :] / g0_nodes ** 2
    err = np.concatenate([err_obs, err_nodes.ravel()])
    wgt = np.concatenate([wgt_obs, wgt_nodes.ravel()])
    pos = wgt > 0
    dens = dict(
        stat=weighted_median(err[pos], wgt[pos]),
        obs=weighted_median(err_obs[wgt_obs > 0], wgt_obs[wgt_obs > 0]),
        nodes=weighted_median(err_nodes.ravel(), wgt_nodes.ravel()),
        max=float(err[pos].max()),
    )
    return dict(cell=cell.name, seed=seed, n=n, sec=time.time() - t0, lib_sec=lib_sec,
                n_nodes=int(rule.n_nodes), used_nodes=int(keep.size), dens=dens,
                oracle_b=oracle_b, rows=rows)


# --------------------------------------------------------------------------- guards


def _git(*args, cwd=TMLE_ROOT):
    return subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True,
                          check=True).stdout.strip()


def provenance() -> dict:
    head = _git("rev-parse", "HEAD")
    dirty = _git("status", "--porcelain", "--", "src")
    if not head.startswith(PINNED_COMMIT) or dirty:
        sys.exit(f"cleverly-tmle must be at {PINNED_COMMIT} with a clean src/ "
                 f"(HEAD {head[:10]}, dirty: {bool(dirty)})")
    import cleverly
    import numpy
    import scipy
    import sklearn

    digest = hashlib.sha256()
    for name in ("driver.py", "law.py", "truths.py"):
        with open(os.path.join(HERE, name), "rb") as fh:
            digest.update(fh.read())
    return dict(cleverly_commit=head, cleverly=cleverly.__version__, numpy=numpy.__version__,
                scipy=scipy.__version__, sklearn=sklearn.__version__,
                python=platform.python_version(), code_sha256=digest.hexdigest(),
                host=platform.node())


def _fsync_write(fh, text: str) -> None:
    fh.write(text)
    fh.flush()
    os.fsync(fh.fileno())


def cell_density_median(out_dir: str, cell_name: str) -> tuple[float, int]:
    stats = []
    for path in glob.glob(os.path.join(out_dir, cell_name, "chunk_*.jsonl")):
        with open(path) as fh:
            for line in fh:
                try:
                    rec = json.loads(line)
                except json.JSONDecodeError:
                    continue
                if "dens" in rec:
                    stats.append(rec["dens"]["stat"])
    return (float(np.median(stats)) if stats else float("nan")), len(stats)


def density_reading(out_dir: str, cell) -> None:
    if not cell.oracle:
        return
    med, k = cell_density_median(out_dir, cell.name)
    print(f"[density] {cell.name}: median statistic {med:.4%} over {k} fits", flush=True)
    if k and not med < DENSITY_BOUND:
        raise DensityCheckError(f"{cell.name}: oracle density statistic median {med:.3%} "
                                f"is not below {DENSITY_BOUND:.0%}; the run stops")


# ---------------------------------------------------------------------------- cells


def run_chunk(cell_name: str, start: int, count: int, out_dir: str) -> None:
    cell = CELLS[cell_name]
    if start < 0 or count <= 0 or start + count > cell.R:
        sys.exit(f"{cell_name}: replicates {start}..{start + count - 1} lie outside 0..{cell.R - 1}")
    meta = provenance()
    folder = os.path.join(out_dir, cell_name)
    os.makedirs(folder, exist_ok=True)
    stem = os.path.join(folder, f"chunk_{start:05d}_{count}")
    jsonl, ckpt = stem + ".jsonl", stem + ".ckpt"
    seeds = [cell.first_seed + r for r in range(start, start + count)]

    done: set[int] = set()
    if os.path.exists(ckpt):
        with open(ckpt) as fh:
            done = {int(s) for s in fh.read().split()}
    if os.path.exists(jsonl):  # keep exactly the checkpointed lines (drop a torn last line)
        kept = []
        with open(jsonl) as fh:
            for line in fh:
                try:
                    rec = json.loads(line)
                except json.JSONDecodeError:
                    continue
                if rec["seed"] in done and rec["seed"] not in {k["seed"] for k in kept}:
                    kept.append(rec)
        done = {k["seed"] for k in kept}
        tmp = jsonl + ".tmp"
        with open(tmp, "w") as fh:
            _fsync_write(fh, "".join(json.dumps(k) + "\n" for k in kept))
        os.replace(tmp, jsonl)
        with open(ckpt + ".tmp", "w") as fh:
            _fsync_write(fh, "".join(f"{s}\n" for s in sorted(done)))
        os.replace(ckpt + ".tmp", ckpt)
    with open(stem + ".meta.json", "a") as fh:
        _fsync_write(fh, json.dumps(dict(cell=cell_name, start=start, count=count,
                                         resumed_with=len(done), started=time.time(), **meta))
                     + "\n")
    todo = [s for s in seeds if s not in done]
    print(f"[start] {cell_name} replicates {start}..{start + count - 1}: {len(done)} done, "
          f"{len(todo)} to go", flush=True)
    t_chunk = time.time()
    with open(jsonl, "a") as out, open(ckpt, "a") as ck:
        for i, seed in enumerate(todo, 1):
            rec = fit_one(cell, seed)
            _fsync_write(out, json.dumps(rec) + "\n")
            _fsync_write(ck, f"{seed}\n")
            if i % DENSITY_EVERY == 0 or i == len(todo):
                rate = (time.time() - t_chunk) / i
                print(f"[ckpt] {cell_name} seed {seed}: {len(done) + i}/{count} "
                      f"({rate:.2f} s/fit)", flush=True)
                density_reading(out_dir, cell)
    density_reading(out_dir, cell)
    print(f"[done] {cell_name} chunk {start}+{count}", flush=True)


# ---------------------------------------------------------------------------- smoke


def run_smoke(out_dir: str) -> int:
    meta = provenance()
    folder = os.path.join(out_dir, "smoke")
    os.makedirs(folder, exist_ok=True)
    records: dict[str, list[dict]] = {}
    t0 = time.time()
    for name in SMOKE_CELLS:
        cell = CELLS[name]
        recs = []
        for seed in SMOKE_SEEDS:
            rec = fit_one(cell, seed, mutate=True)
            recs.append(rec)
            print(f"[smoke] {name} seed {seed}: {rec.get('sec', 0):.1f} s"
                  + (f" REFUSED {rec['refused']}" if "refused" in rec else
                     f", density {rec['dens']['stat']:.3%}"), flush=True)
        records[name] = recs
    control = []
    for seed in SMOKE_CONTROL_SEEDS:
        rec = fit_one(CELLS["dial"], seed, oracle_b=0.6)
        control.append(rec)
        print(f"[smoke] dial with the b = 0.6 oracle, seed {seed}: "
              + (f"REFUSED {rec['refused']}" if "refused" in rec
                 else f"density {rec['dens']['stat']:.3%}"), flush=True)
    records["dial-oracle-b0.6-control"] = control
    for name, recs in records.items():
        with open(os.path.join(folder, f"{name}.jsonl"), "w") as fh:
            fh.write("".join(json.dumps(r) + "\n" for r in recs))

    checks = []

    def check(what: str, ok: bool, detail: str) -> None:
        checks.append(dict(check=what, ok=bool(ok), detail=detail))

    refused = [(k, r["seed"]) for k, v in records.items() for r in v if "refused" in r]
    check("no smoke replicate refused", not refused, str(refused))
    for name in SMOKE_CELLS:
        fits = [r for r in records[name] if "rows" in r]
        worst = max((row["validity_diff"] for r in fits for row in r["rows"]), default=np.nan)
        check(f"{name}: validity check passes on every fit", len(fits) == len(SMOKE_SEEDS),
              f"max |re-target - library| {worst:.1e}")
        broke = [max(row["mutation_diff"] for row in r["rows"]) > VALIDITY_TOL for r in fits]
        moves = [min(row["mutation_diff"] for row in r["rows"]) for r in fits]
        check(f"{name}: validity mutation breaks the check (control fails)",
              len(broke) == len(SMOKE_SEEDS) and all(broke),
              "largest pair move per fit " + ", ".join(
                  f"{max(row['mutation_diff'] for row in r['rows']):.1e}" for r in fits)
              + "; smallest " + ", ".join(f"{m:.1e}" for m in moves))
        stats = [r["dens"]["stat"] for r in fits]
        if CELLS[name].oracle:
            med = float(np.median(stats)) if stats else np.nan
            check(f"{name}: oracle density check passes (median < 10%)", med < DENSITY_BOUND,
                  "per fit " + ", ".join(f"{s:.3%}" for s in stats) + f"; median {med:.3%}")
        else:
            check(f"{name}: density error (reading, learned density)", True,
                  "per fit " + ", ".join(f"{s:.3%}" for s in stats)
                  + "; max ratio error " + ", ".join(f"{r['dens']['max']:.2f}" for r in fits))
    stats = [r["dens"]["stat"] for r in control if "dens" in r]
    med = float(np.median(stats)) if stats else np.nan
    check("dial with the b = 0.6 oracle fails the density check (control fails)",
          len(stats) == len(SMOKE_CONTROL_SEEDS) and med >= DENSITY_BOUND,
          "per fit " + ", ".join(f"{s:.1%}" for s in stats) + f"; median {med:.1%}")
    worst = max((row["validity_diff"] for r in control if "rows" in r for row in r["rows"]),
                default=np.nan)
    check("dial b = 0.6 control fits pass the validity check", len(stats) == len(control),
          f"max |re-target - library| {worst:.1e}")
    cint = [row for r in records["alarm-a-2000"] if "rows" in r for row in r["rows"]
            if (row["h"], row["a0"]) == (0.8, 2.5)]
    per_draw = {k: float(np.median([abs(row["psi"] - row[k]) / row["os_se"] for row in cint]))
                for k in ("os", "noR", "flip")}
    check("C-interior per-draw clause, correct one-step (median < 0.1)",
          per_draw["os"] < PER_DRAW_BOUND, f"median {per_draw['os']:.4f}")
    for k, label in (("noR", "without the residual"), ("flip", "residual sign flipped")):
        check(f"C-interior mutated one-step {label} fails the per-draw clause (control fails)",
              per_draw[k] >= PER_DRAW_BOUND, f"median {per_draw[k]:.3f}")

    ok = all(c["ok"] for c in checks)
    print("\nSMOKE VERDICT")
    for c in checks:
        print(f"  [{'PASS' if c['ok'] else 'FAIL'}] {c['check']}: {c['detail']}")
    print(f"smoke {'PASSED' if ok else 'FAILED'} in {time.time() - t0:.0f} s")
    summary = dict(passed=ok, checks=checks, seconds=time.time() - t0, finished=time.time(),
                   **meta)
    with open(os.path.join(folder, "smoke_verdict.json"), "w") as fh:
        json.dump(summary, fh, indent=1)
    marker = os.path.join(folder, "smoke_passed.json")
    if ok:
        with open(marker, "w") as fh:
            json.dump(summary, fh, indent=1)
    elif os.path.exists(marker):
        os.remove(marker)
    return 0 if ok else 1


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--cell", choices=sorted(CELLS))
    ap.add_argument("--start", type=int)
    ap.add_argument("--count", type=int)
    ap.add_argument("--out", default=os.path.join(HERE, "results"))
    ap.add_argument("--smoke", action="store_true")
    ap.add_argument("--list-chunks", type=int, metavar="SIZE",
                    help="print '<cell> <start> <count>' for every chunk of SIZE replicates")
    ap.add_argument("--cells", nargs="*", help="with --list-chunks: these cells, in this order")
    ap.add_argument("--no-smoke-guard", action="store_true",
                    help="run a chunk without a passed smoke in <out>/smoke (timing only)")
    args = ap.parse_args(argv)
    if args.smoke:
        return run_smoke(args.out)
    if args.list_chunks:
        for name in args.cells or RUN_ORDER:
            for start in range(0, CELLS[name].R, args.list_chunks):
                print(name, start, min(args.list_chunks, CELLS[name].R - start))
        return 0
    if args.cell is None or args.start is None or args.count is None:
        ap.error("--cell, --start and --count are required (or --smoke)")
    marker = os.path.join(args.out, "smoke", "smoke_passed.json")
    if not args.no_smoke_guard and not os.path.exists(marker):
        sys.exit(f"no passed smoke at {marker}: run `driver.py --smoke --out {args.out}` first")
    try:
        run_chunk(args.cell, args.start, args.count, args.out)
    except (ValidityError, DensityCheckError) as ex:
        print(f"STOP: {ex}", file=sys.stderr, flush=True)
        return 3
    return 0


if __name__ == "__main__":
    sys.exit(main())
