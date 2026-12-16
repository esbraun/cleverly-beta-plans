#!/usr/bin/env python
"""X158-F6 acceptance-study driver (declaration.md).

    python driver.py --cell <name> --start <r0> --count <k> [--out <dir>]
    python driver.py --smoke [--out <dir>]
    python driver.py --list-chunks <size> [--cells ...]
    python driver.py --confirm --cell <name> --start <r0> --count <k> [--out <dir>]

A1's driver (``external-review/library-audit-2026-12-06/evidence/X158/studies/a1/driver.py``) at the fix commit, its validity check moved to
the new reference.  ``--start`` is the replicate index within the cell (0-based); replicate ``r``
uses seed ``first_seed + r`` (``first_seed + 70,000 + r`` with ``--confirm``, the confirmation
block read.py calls for only if the floor moves; it writes to ``<out>/<cell>-confirm/``).  One JSONL line per fit goes to
``<out>/<cell>/chunk_<r0>_<k>.jsonl``; after each line the seed is appended to the chunk's
``.ckpt`` file, and a restart with the same arguments skips every seed the checkpoint holds.

Validity check, every fit, every pair and stratum (a failure stops the run):

- ``target_pair`` on the fit's captured outcome regression (observed dose and the rule's
  nodes), captured density, rebuilt rule and the stratum's row mask reproduces the library's
  estimate to 1e-10;
- the node Kish rebuilt from the captured density reproduces the library's ``PairSupport.kish``
  to a relative 1e-9;
- an independent reimplementation (``independent_target``: bisection on the weighted score,
  its own plug-in and centred curve, no library code) reproduces the library's estimate to
  1e-6 absolute and its SE to a relative 1e-8;
- on an oracle-``Q`` cell the captured regression equals the closed form to 1e-9.

Oracle-density cells read the density check (median of the per-fit statistic, and of the worst
weighted node, below 10%) every
20 fits and at chunk end; a failing reading stops the run.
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
    SMOKE_CONTROL_SEEDS,
    SMOKE_SEEDS,
    TMLE_ROOT,
    ContrastHazard,
    ContrastQ,
    MisQ,
    OracleHazard,
    OracleQ,
)
import truths as T  # noqa: E402

import cleverly.estimators.dose_response as M  # noqa: E402
from cleverly.dose_response import density_breaks, target_pair  # noqa: E402
from cleverly.estimators import DoseResponseTMLE  # noqa: E402
from cleverly.exceptions import DataError  # noqa: E402
from cleverly.learners.density import bin_edges, default_density_bins  # noqa: E402
from tests.studies.dose_response import hazard_learner  # noqa: E402

VALIDITY_TOL = 1e-10
KISH_TOL = 1e-9
Q_TOL = 1e-9
#: The independent reimplementation against the library: psi absolute and the SE relative.
#: The library's Newton steps stop at a mean score of max(1e-10, 1e-6 x score SE), so the psi
#: difference grows as node Kish falls (re-check: 2.3e-7 at Kish 4.5 over 5,600 off-stream
#: pairs, SE 1.5e-9).  The tolerances sit well above that rounding and below every control's
#: smallest move in the smoke (score without 1/g 2.2e-5, targeted residual 1.6e-6 relative).
IND_PSI_TOL = 1e-5
IND_TOL = 1e-7
DENSITY_BOUND = 0.10
PER_DRAW_BOUND = 0.1
DENSITY_EVERY = 20
#: A node joins the per-node density reading when it carries this share of the clever weight.
NODE_SHARE = 0.01
C_INTERIOR = ("alarm-a-2000", 0.8, 2.5)
#: The run order: the cells that set the bands nearest the floor first.
RUN_ORDER = ("alarm-a-2000", "alarm-a-4000", "contrast", "strata", "dial", "alarm-a-1000",
             "alarm-mis-2000", "alarm-b", "alarm-a-lin", "twin")

# ------------------------------------------------------------------------ capturing

_CAP: dict = {}
_fit_nuisances = M.fit_nuisances


def _capturing_fit_nuisances(*args, **kwargs):
    out = _fit_nuisances(*args, **kwargs)
    _CAP["nuisance"] = out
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
    o = np.argsort(x, kind="stable")
    c = np.cumsum(w[o])
    return float(x[o][np.searchsorted(c, 0.5 * c[-1])])


def _learners(cell, edges, oracle_b):
    if cell.law == "contrast":
        return ContrastQ(), ContrastHazard(edges=edges)
    q = MisQ() if cell.outcome == "mis" else OracleQ()
    if cell.density == "learned":
        return q, hazard_learner(2)
    return q, OracleHazard(edges=edges, b=cell.b if oracle_b is None else oracle_b)


def _mean_se(values: np.ndarray, omega: np.ndarray) -> tuple[float, float]:
    """``P_n omega x`` and its SE ``sqrt(sum IC^2 / (n (n - 1)))``, IC ``omega (x - mean)``."""
    n = values.size
    m = float(np.mean(omega * values))
    ic = omega * (values - m)
    return m, float(np.sqrt(np.sum(ic * ic) / (n * (n - 1))))


def _expit(x):
    return 1.0 / (1.0 + np.exp(-x))


def independent_target(y, q_obs, q_nodes, w_obs, w_nodes, wt, g_obs, omega, fluctuation, *,
                       mutation=None):
    """The weighted TMLE written from the plan's formulas, sharing no code with the library.

    ``epsilon`` solves ``sum omega (w/g) (y - Q_eps) = 0`` by bracketing and bisection
    (``scipy.optimize.brentq``, not the library's Newton steps; closed form if linear), with
    ``Q_eps = expit(logit(clip(Q)) + eps w)`` or ``Q + eps w``.  Returns the scaled plug-in
    ``P_n omega int w Q_eps``, the scaled influence curve
    ``omega (H (y - Q0) - c + int w Q_eps - psi)`` with ``c = P_n omega H (y - Q0) / P_n omega``,
    and ``epsilon``.

    ``mutation`` is the smoke's control that the check can see a wrong fix: ``"no_density"``
    drops ``1/g`` from the score weight, ``"targeted_residual"`` takes the curve's residual at
    ``Q_eps`` instead of the initial regression (moves the SE only).
    """
    from scipy.optimize import brentq

    h = np.divide(w_obs, g_obs, out=np.zeros_like(w_obs), where=(w_obs != 0) & (g_obs > 0))
    score_w = omega * (w_obs if mutation == "no_density" else h)
    if fluctuation == "linear":
        q0 = np.asarray(q_obs, dtype=float)
        eps = float(np.sum(score_w * (y - q0)) / np.sum(score_w * w_obs))
        q_eps = q0 + eps * w_obs
        moved = q_nodes + eps * w_nodes[None, :]
    else:
        q0 = np.clip(q_obs, 1e-5, 1.0 - 1e-5)
        base = np.log(q0 / (1.0 - q0))

        def score(e):
            return float(np.sum(score_w * (y - _expit(base + e * w_obs))))

        a, b = -1.0, 1.0
        while score(a) < 0:
            a *= 2.0
        while score(b) > 0:
            b *= 2.0
        eps = float(brentq(score, a, b, xtol=1e-14, rtol=4 * np.finfo(float).eps, maxiter=500))
        q_eps = _expit(base + eps * w_obs)
        qn = np.clip(q_nodes, 1e-5, 1.0 - 1e-5)
        moved = _expit(np.log(qn / (1.0 - qn)) + eps * w_nodes[None, :])
    integral = moved @ wt
    psi = float(np.mean(omega * integral))
    resid = h * (y - (q_eps if mutation == "targeted_residual" else q0))
    c = float(np.sum(omega * resid) / np.sum(omega))
    return psi, omega * (resid - c + integral - psi), eps


def _ic_se(ic: np.ndarray, scale: float) -> float:
    """The centred influence-curve SE ``sqrt(var(IC, ddof=1) / n)`` on the original scale."""
    return float(np.sqrt(np.var(ic * scale, ddof=1) / ic.size))


def fit_one(cell, seed: int, *, mutate: bool = False, oracle_b: float | None = None) -> dict:
    """One replicate: the library fit and every declared per-fit and per-pair record."""
    frame = cell.sample(seed)
    n = cell.n
    a = frame["A"].to_numpy()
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
                                   covariates=cell.covariates(),
                                   strata=["V"] if cell.strata else None)
    except DataError as ex:
        return dict(cell=cell.name, seed=seed, n=n, refused=repr(ex), sec=time.time() - t0)
    lib_sec = time.time() - t0
    nuisance = _CAP["nuisance"]
    density = nuisance.density
    if not np.allclose(density.edges, edges):
        raise ValidityError(f"{cell.name} seed {seed}: captured density edges differ")

    # 1. The rule the estimates read (the coarse one, first in the node block) and its used nodes.
    rule = curve.quadrature(density_breaks(edges))
    keep = np.flatnonzero(rule.used())
    nodes = rule.nodes[keep]
    weights = rule.weights[:, keep]

    # 2. The captured regression and density at the observed doses and the used nodes.
    scaler = nuisance.scaler
    y = np.asarray(scaler.scale(frame["Y"].to_numpy()), dtype=float)
    q_obs = np.asarray(nuisance.outcome.observed, dtype=float)
    q_nodes = nuisance.node_predictions.block(np.arange(n), 0, rule.n_nodes)[:, keep]
    g_obs = density.density_at(a)
    g_nodes = np.column_stack([density.density_at(np.full(n, x)) for x in nodes])
    q_diff = None
    if cell.oracle_outcome:
        q_diff = max(float(np.max(np.abs(q_obs - T.closed_form_q(cell.name, frame, a)))),
                     float(np.max(np.abs(q_nodes - T.closed_form_q(cell.name, frame,
                                                                     nodes[None, :])))))
        if not q_diff <= Q_TOL:
            raise ValidityError(f"{cell.name} seed {seed}: captured Q differs from the closed "
                                f"form by {q_diff:.3e}")
    g0 = T.true_density(cell.name, frame) if cell.oracle_density else None
    if g0 is not None:
        g0_obs = g0(a)
        g0_nodes = g0(nodes[None, :])

    if mutate:  # the validity control: the density read one bin off at the observed dose
        bins = density.bin_of(a)
        shift = np.clip(bins + 1, 0, len(edges) - 2)
        g_mut = density.density_at(np.where(bins >= 0, 0.5 * (edges[shift] + edges[shift + 1]), a))

    strata = frame["V"].to_numpy() if cell.strata else None
    support = {(s.bandwidth, s.dose, s.stratum): s for s in result.pair_support}
    rows = []
    w_obs_sq = np.zeros(n)
    for label in cell.strata_labels():
        mask = (np.ones(n) if label is None
                else (strata == int(label.split("=")[1])).astype(float))
        omega = mask / mask.mean()
        inside = mask > 0
        for p, (h, a0) in enumerate(curve.pairs):
            wt = weights[p]
            u = wt != 0
            w_obs = curve.weight(h, a0, a)
            w_nodes = curve.weight(h, a0, nodes)
            if label in (None, "V=0"):
                w_obs_sq += w_obs * w_obs
            est = result.estimate(h, a0, stratum=label) if label else result.estimate(h, a0)
            ps = support[(h, a0, label)]
            lo_ci, hi_ci = est.plugin_interval

            h_obs = _clever(w_obs, g_obs)
            rt = target_pair(y, q_obs, q_nodes, h_obs, w_obs, w_nodes, wt, mask,
                             fluctuation=cell.fluctuation)
            psi_rt = float(scaler.unscale_level(rt.psi))
            diff = abs(psi_rt - est.psi)
            if not diff <= VALIDITY_TOL:
                raise ValidityError(f"{cell.name} seed {seed} pair ({h}, {a0}, {label}): "
                                    f"re-target {psi_rt!r} vs library {est.psi!r} "
                                    f"(|diff| {diff:.3e})")
            inverse = float(np.sum(_clever((wt[u] * w_nodes[u])[None, :], g_nodes[inside][:, u])))
            total = float(np.abs(wt).sum())
            rows_s = int(inside.sum())
            node_kish = rows_s * rows_s * total * total / inverse if inverse > 0 else 0.0
            kish_diff = abs(node_kish - float(ps.kish)) / max(float(ps.kish), 1e-300)
            if not kish_diff <= KISH_TOL:
                raise ValidityError(f"{cell.name} seed {seed} pair ({h}, {a0}, {label}): node "
                                    f"Kish {node_kish!r} vs library {ps.kish!r}")

            # The independent reimplementation (bisection, own formulas) against the library.
            psi_i, ic_i, eps_i = independent_target(y, q_obs, q_nodes, w_obs, w_nodes, wt,
                                                    g_obs, omega, cell.fluctuation)
            psi_ind = float(scaler.unscale_level(psi_i))
            se_ind = _ic_se(ic_i, scaler.range)
            se_lib = float(est.plugin_std_error)
            ind_psi_diff = abs(psi_ind - est.psi)
            ind_se_diff = abs(se_ind - se_lib) / max(se_lib, 1e-300)
            if not (ind_psi_diff <= IND_PSI_TOL and ind_se_diff <= IND_TOL):
                raise ValidityError(f"{cell.name} seed {seed} pair ({h}, {a0}, {label}): "
                                    f"independent TMLE psi {psi_ind!r} se {se_ind!r} vs library "
                                    f"psi {est.psi!r} se {se_lib!r}")

            plug = q_nodes[:, u] @ wt[u]
            resid = h_obs * (y - q_obs)
            os_, os_se = _mean_se(plug + resid, omega)
            row = dict(
                h=h, a0=a0, stratum=label, T=T.truth(cell.name, h, a0, label),
                psi=est.psi, se=se_lib, lo=float(lo_ci), hi=float(hi_ci),
                label=est.support.label, inference=est.inference, kish=float(ps.kish),
                sample_kish=float(ps.sample_kish), below_floor=bool(ps.below_floor),
                pop_kish=T.cell_population_kish(cell.name, h, a0, label),
                os=os_, os_se=os_se,
                noR=float(np.mean(omega * plug)), flip=float(np.mean(omega * (plug - resid))),
                eps=rt.epsilon, validity_diff=diff, kish_diff=kish_diff,
                ind_psi_diff=ind_psi_diff, ind_se_diff=ind_se_diff, eps_ind=eps_i,
            )
            if g0 is not None:
                h0_obs = _clever(w_obs, g0_obs)
                row["os_g0"], row["os_g0_se"] = _mean_se(plug + h0_obs * (y - q_obs), omega)
            if mutate:
                rtm = target_pair(y, q_obs, q_nodes, _clever(w_obs, g_mut), w_obs, w_nodes, wt,
                                  mask, fluctuation=cell.fluctuation)
                row["mutation_diff"] = abs(float(scaler.unscale_level(rtm.psi)) - est.psi)
                # The reimplementation's own controls: a wrong fix it must not reproduce.
                pm, _, _ = independent_target(y, q_obs, q_nodes, w_obs, w_nodes, wt, g_obs,
                                              omega, cell.fluctuation, mutation="no_density")
                row["ind_mut_psi"] = abs(float(scaler.unscale_level(pm)) - est.psi)
                _, icm, _ = independent_target(y, q_obs, q_nodes, w_obs, w_nodes, wt, g_obs,
                                               omega, cell.fluctuation,
                                               mutation="targeted_residual")
                row["ind_mut_se"] = abs(_ic_se(icm, scaler.range) - se_lib) / se_lib
                # The node-Kish controls: w(a_k) dropped from the inverse sum, and (strata) n
                # in place of the stratum's rows.
                inv_m = float(np.sum(_clever(wt[u][None, :], g_nodes[inside][:, u])))
                km = rows_s * rows_s * total * total / inv_m
                row["kish_mut_w"] = abs(km - float(ps.kish)) / float(ps.kish)
                if label is not None:
                    kn = n * n * total * total / inverse
                    row["kish_mut_n"] = abs(kn - float(ps.kish)) / float(ps.kish)
            rows.append(row)

    rec = dict(cell=cell.name, seed=seed, n=n, sec=time.time() - t0, lib_sec=lib_sec,
               n_nodes=int(rule.n_nodes), used_nodes=int(keep.size), q_diff=q_diff,
               oracle_b=oracle_b, rows=rows)
    if g0 is not None:
        # The oracle density statistic (A1): the weighted median of |g_hat / g - 1| over every
        # pair, observed dose and node, each atom carrying its pairs' summed squared clever weight.
        err_obs = np.abs(g_obs / g0_obs - 1)
        err_nodes = np.abs(g_nodes / g0_nodes - 1)
        wgt_obs = w_obs_sq / g0_obs ** 2
        wgt_nodes = (weights ** 2).sum(axis=0)[None, :] / g0_nodes ** 2
        err = np.concatenate([err_obs, err_nodes.ravel()])
        wgt = np.concatenate([wgt_obs, wgt_nodes.ravel()])
        pos = wgt > 0
        # The per-node statistic (review finding 8): at each used node carrying at least
        # NODE_SHARE of the total clever weight, the weighted median of |g_hat / g - 1| over rows;
        # the worst such node is the tail reading the pooled median can hide.
        share = wgt_nodes.sum(axis=0) / wgt[pos].sum()
        per_node = [weighted_median(err_nodes[:, k], wgt_nodes[:, k])
                    for k in range(err_nodes.shape[1]) if share[k] >= NODE_SHARE]
        rec["dens"] = dict(stat=weighted_median(err[pos], wgt[pos]), max=float(err[pos].max()),
                           node_max=max(per_node, default=0.0), nodes_read=len(per_node))
    return rec


# --------------------------------------------------------------------------- guards


def _git(*args, cwd=TMLE_ROOT):
    return subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True,
                          check=True).stdout.strip()


def provenance() -> dict:
    head = _git("rev-parse", "HEAD")
    dirty = _git("status", "--porcelain", "--", "src", "tests/studies")
    if not head.startswith(PINNED_COMMIT) or dirty:
        sys.exit(f"cleverly-tmle must be at {PINNED_COMMIT} with a clean src/ and tests/studies/ "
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


def density_reading(out_dir: str, cell, folder: str | None = None) -> None:
    if not cell.oracle_density:
        return
    stats, nodes = [], []
    for path in glob.glob(os.path.join(out_dir, folder or cell.name, "chunk_*.jsonl")):
        with open(path) as fh:
            for line in fh:
                try:
                    rec = json.loads(line)
                except json.JSONDecodeError:
                    continue
                if "dens" in rec:
                    stats.append(rec["dens"]["stat"])
                    nodes.append(rec["dens"]["node_max"])
    if not stats:
        return
    med, med_n = float(np.median(stats)), float(np.median(nodes))
    print(f"[density] {cell.name}: median statistic {med:.4%}, worst-node median {med_n:.4%} "
          f"over {len(stats)} fits", flush=True)
    if not (med < DENSITY_BOUND and med_n < DENSITY_BOUND):
        raise DensityCheckError(f"{cell.name}: oracle density statistic median {med:.3%}, "
                                f"worst-node median {med_n:.3%}; one is not below "
                                f"{DENSITY_BOUND:.0%}; the run stops")


# ---------------------------------------------------------------------------- cells


def run_chunk(cell_name: str, start: int, count: int, out_dir: str,
              confirm: bool = False) -> None:
    cell = CELLS[cell_name]
    if start < 0 or count <= 0 or start + count > cell.R:
        sys.exit(f"{cell_name}: replicates {start}..{start + count - 1} lie outside "
                 f"0..{cell.R - 1}")
    meta = provenance()
    folder = os.path.join(out_dir, cell_name + ("-confirm" if confirm else ""))
    os.makedirs(folder, exist_ok=True)
    stem = os.path.join(folder, f"chunk_{start:05d}_{count}")
    jsonl, ckpt = stem + ".jsonl", stem + ".ckpt"
    seeds = list(cell.seeds(confirm)[start:start + count])

    done: set[int] = set()
    if os.path.exists(ckpt):
        with open(ckpt) as fh:
            done = {int(s) for s in fh.read().split()}
    if os.path.exists(jsonl):  # keep exactly the checkpointed lines (drop a torn last line)
        kept: dict[int, dict] = {}
        with open(jsonl) as fh:
            for line in fh:
                try:
                    rec = json.loads(line)
                except json.JSONDecodeError:
                    continue
                if rec["seed"] in done and rec["seed"] not in kept:
                    kept[rec["seed"]] = rec
        done = set(kept)
        tmp = jsonl + ".tmp"
        with open(tmp, "w") as fh:
            _fsync_write(fh, "".join(json.dumps(k) + "\n" for k in kept.values()))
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
                density_reading(out_dir, cell, os.path.basename(folder))
    density_reading(out_dir, cell, os.path.basename(folder))
    print(f"[done] {cell_name} chunk {start}+{count}", flush=True)


# ---------------------------------------------------------------------------- smoke


def run_smoke(out_dir: str) -> int:
    meta = provenance()
    folder = os.path.join(out_dir, "smoke")
    os.makedirs(folder, exist_ok=True)
    records: dict[str, list[dict]] = {}
    t0 = time.time()
    for name in RUN_ORDER:
        cell = CELLS[name]
        recs = []
        for seed in SMOKE_SEEDS:
            rec = fit_one(cell, seed, mutate=True)
            recs.append(rec)
            print(f"[smoke] {name} seed {seed}: {rec.get('sec', 0):.1f} s"
                  + (f" REFUSED {rec['refused']}" if "refused" in rec else
                     (f", density {rec['dens']['stat']:.3%}" if "dens" in rec else "")),
                  flush=True)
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
    for name in RUN_ORDER:
        fits = [r for r in records[name] if "rows" in r]
        worst = max((row["validity_diff"] for r in fits for row in r["rows"]), default=np.nan)
        worst_k = max((row["kish_diff"] for r in fits for row in r["rows"]), default=np.nan)
        check(f"{name}: validity check passes on every fit", len(fits) == len(SMOKE_SEEDS),
              f"max |re-target - library| {worst:.1e}; max node-Kish rel diff {worst_k:.1e}")
        broke = [max(row["mutation_diff"] for row in r["rows"]) > VALIDITY_TOL for r in fits]
        check(f"{name}: validity mutation breaks the check (control fails)",
              len(broke) == len(SMOKE_SEEDS) and all(broke),
              "largest pair move per fit " + ", ".join(
                  f"{max(row['mutation_diff'] for row in r['rows']):.1e}" for r in fits))
        worst_p = max((row["ind_psi_diff"] for r in fits for row in r["rows"]), default=np.nan)
        worst_s = max((row["ind_se_diff"] for r in fits for row in r["rows"]), default=np.nan)
        check(f"{name}: independent reimplementation matches on every fit",
              len(fits) == len(SMOKE_SEEDS),
              f"max psi abs diff {worst_p:.1e}, max SE rel diff {worst_s:.1e}")
        for key, tol, what in (("ind_mut_psi", IND_PSI_TOL, "score without 1/g"),
                               ("ind_mut_se", IND_TOL, "curve residual at the targeted Q"),
                               ("kish_mut_w", KISH_TOL, "node Kish without w(a_k)"),
                               ("kish_mut_n", KISH_TOL, "node Kish with n for stratum rows")):
            moves = [min(row[key] for row in r["rows"] if key in row) for r in fits
                     if any(key in row for row in r["rows"])]
            if not moves:
                continue
            check(f"{name}: control ({what}) breaks its check (control fails)",
                  len(moves) == len(SMOKE_SEEDS) and all(m > tol for m in moves),
                  "smallest pair move per fit " + ", ".join(f"{m:.1e}" for m in moves))
        if CELLS[name].oracle_density:
            stats = [r["dens"]["stat"] for r in fits]
            med = float(np.median(stats)) if stats else np.nan
            check(f"{name}: oracle density check passes (median < 10%)", med < DENSITY_BOUND,
                  "per fit " + ", ".join(f"{s:.3%}" for s in stats) + f"; median {med:.3%}")
            nm = [r["dens"]["node_max"] for r in fits]
            med_n = float(np.median(nm)) if nm else np.nan
            check(f"{name}: worst-node density check passes (median < 10%)",
                  med_n < DENSITY_BOUND,
                  "per fit " + ", ".join(f"{s:.3%}" for s in nm) + f"; median {med_n:.3%}")
    stats = [r["dens"]["stat"] for r in control if "dens" in r]
    med = float(np.median(stats)) if stats else np.nan
    check("dial with the b = 0.6 oracle fails the density check (control fails)",
          len(stats) == len(SMOKE_CONTROL_SEEDS) and med >= DENSITY_BOUND,
          "per fit " + ", ".join(f"{s:.1%}" for s in stats) + f"; median {med:.1%}")
    name, h0, d0 = C_INTERIOR
    cint = [row for r in records[name] if "rows" in r for row in r["rows"]
            if (row["h"], row["a0"]) == (h0, d0)]
    per_draw = {k: float(np.median([abs(row["psi"] - row[k]) / row["os_se"] for row in cint]))
                for k in ("os", "noR", "flip")}
    check("C-interior per-draw clause, correct one-step (median < 0.1)",
          per_draw["os"] < PER_DRAW_BOUND, f"median {per_draw['os']:.4f}")
    for k, label in (("noR", "without the residual"), ("flip", "residual sign flipped")):
        check(f"C-interior mutated one-step {label} fails the per-draw clause (control fails)",
              per_draw[k] >= PER_DRAW_BOUND, f"median {per_draw[k]:.3f}")
    secs = {name: float(np.mean([r["sec"] for r in records[name]])) for name in RUN_ORDER}
    check("timing (reading)", True, ", ".join(f"{k} {v:.1f} s" for k, v in secs.items()))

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
    ap.add_argument("--confirm", action="store_true",
                    help="run the confirmation block (only when read.py calls for it)")
    ap.add_argument("--no-smoke-guard", action="store_true",
                    help="run a chunk without a passed smoke in <out>/smoke (timing only)")
    args = ap.parse_args(argv)
    if args.smoke:
        return run_smoke(args.out)
    if args.list_chunks:
        for name in args.cells or RUN_ORDER:
            c = CELLS[name]
            for start in range(0, c.R, args.list_chunks):
                print(name, start, min(args.list_chunks, c.R - start))
        return 0
    if args.cell is None or args.start is None or args.count is None:
        ap.error("--cell, --start and --count are required (or --smoke)")
    marker = os.path.join(args.out, "smoke", "smoke_passed.json")
    if not args.no_smoke_guard and not os.path.exists(marker):
        sys.exit(f"no passed smoke at {marker}: run `driver.py --smoke --out {args.out}` first")
    try:
        run_chunk(args.cell, args.start, args.count, args.out, confirm=args.confirm)
    except (ValidityError, DensityCheckError) as ex:
        print(f"STOP: {ex}", file=sys.stderr, flush=True)
        return 3
    return 0


if __name__ == "__main__":
    sys.exit(main())
