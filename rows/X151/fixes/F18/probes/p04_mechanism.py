"""X151-F18 probe 4: the mechanism probe P04 of the F18 plan (development, not gated).

Plan: plans ``rows/X151/fixes/F18/plan.md`` rev 4, section 5, step 1 (budget D6, Eric
2026-12-19 06:40Z "P04 with the default arm, D-F18-2").

Scale law ``_mix(120, 0.9, 0.0065, J=400, M=20)``, n = 8,000, unclustered. Data and fold
splits are seeded by ``[18, 4, rep]`` and shared by every arm, so arms differ only in the
learner. An R1 prototype swaps the fitted propensity for its isotonic calibration (section 4.1,
constrained PAVA with equal-value pooling) before targeting; it reuses the draw's nuisance fits,
so a variant costs a targeting step, not a fit (``ProbeTMLE._nuisances``, the extension point
C-TMLE uses). No library code changes.

Arms (the plan's table): a1 D2 g (penalized logistic, W and v), a2 unpenalized W and v, a3
penalized v only, a4 unpenalized v only, a5 D2 g in sample, a6 D2 g with a rigid Q (logistic on
A, W0-W5, A*W3, no v), a7 D2 g plus 30 N(0, 1) noise covariates in g only (they join the
covariates and a column selector keeps them out of Q), a8 known g, a10 the default learner
library for g and Q (120 draws, the D6 cap; see DRAWS). a10's known-g baseline (the plan's a10k)
is its ``known`` variant: the true g swapped into the same fit under the auto bound, which
reproduces a known-g fit exactly (checked against a8 on D2's Q and against a10k on 2 draws).
Every arm but a6 and a10 uses D2's outcome learner.
The unpenalized logistic fits spell "no penalty" as ``C=np.inf``: scikit-learn 1.10 removed
``penalty=None``, and 1.9 fits the same coefficients under either spelling.

Variants (no refit): ``raw`` (shipped); ``known`` (a10 only: the true g); ``o1k1`` (R1, k_min = 1, no clip under auto: D7 option
1, Eric's choice); ``o2k1`` (calibrate, then the auto bound); ``o3k1`` (clip raw g at the auto
bound, calibrate, no further clip); ``unc`` (R1 without D8: k_min = 0, plain isotonic; a
control-only block takes the arm's smallest treated value, vdL's truncation 1/max(c, g*)); ``o1k5`` (k_min = 5);
``m2`` (ranks of g shuffled before calibration); ``m3`` (calibration against 1(A != a));
``strict`` (PAVA pools only on a violation, not on equal values).

Per fit and variant, for EY1 and the ATE: the estimate, the raw IC SE (the variance over the
leverage multiplier), the factor count c, the multiplier, the t degrees of freedom and the
shipped half-width, the interval's ends, its effective degrees of freedom and its scale. Per
fit, on raw g: B, B_g (at raw g and at g clipped to the auto bound), t_R, N_R, the dispersion of
1/g over R's treated rows, whether t_R/N_R falls below the auto bound, whether the clip binds in
R and on how many of R's treated rows, and the replayed plug-in SE of EY1 and the ATE at raw g,
at raw g clipped to the auto bound (what the shipped SE reads) and at the true g (initial Q held
fixed), with s, R's share of the true-g plug-in variance. Per calibrated variant: the level
sets in R, their treated counts, the control-only rows in R, the level sets straddling R and
the high region, max alpha* x (auto bound) for each arm, whether any level set's t_L/N_L in R
falls below the auto bound, and the replayed plug-in SE at alpha*.

Usage (from a cleverly-tmle checkout at the brief's commit)::

    PYTHONPATH=src:. python p04_mechanism.py run <arm> <reps> <jobs> <out_dir>
    PYTHONPATH=src:. python p04_mechanism.py time <arm> <reps> <jobs>
    PYTHONPATH=src:. python p04_mechanism.py summarize <out_dir> <out.txt>

``run`` appends one JSON line per draw to ``<out_dir>/<arm>.jsonl`` and skips draws already
there, so a restarted run resumes.
"""

from __future__ import annotations

import json
import math
import os
import sys
import time
import warnings
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from pathlib import Path

import numpy as np

N = 8000
LO = 0.0065
HI = 0.9
AUTO = 5.0 / (math.sqrt(N) * math.log(N))  # g_bounds="auto" lower bound at n = 8,000: 0.00622
EST = ("ey1", "ate")
NOISE = 30

D2_ARMS = ("a1", "a2", "a3", "a4", "a5", "a6", "a7", "a8")
DEFAULT_ARMS = ("a10",)
ARMS = D2_ARMS + DEFAULT_ARMS
#: The plan's 200 default-library draws are capped by D6's 10 core-hours. a10 timed at 274 core-s a
#: draw on 4 cores (12-19); its known-g baseline is a variant on the same fit, so 120 draws is
#: about 9.1 core-hours.
DRAWS = {**{a: 600 for a in D2_ARMS}, **{a: 120 for a in DEFAULT_ARMS}}

#: The calibrated variants each arm runs, besides ``raw`` (plan section 5, step 1).
VARIANTS = {
    "a1": ("o1k1", "o2k1", "o3k1", "unc", "o1k5", "m2", "m3", "strict"),
    "a2": ("o1k1",),
    "a3": ("o1k1",),
    "a4": ("o1k1", "o2k1", "o3k1"),
    "a5": ("o1k1", "unc", "o1k5"),
    "a6": ("o1k1",),
    "a7": ("o1k1", "o1k5"),
    "a8": (),
    "a10": ("known", "o1k1", "o1k5"),
}


# ---------------------------------------------------------------------------------------------
# Constrained PAVA (plan section 4.1)


def _equal(sw_a: float, s_w: float, tw_a: float, t_w: float) -> bool:
    return abs(sw_a * t_w - tw_a * s_w) <= 1e-12 * s_w * t_w


def calibrate(g: np.ndarray, y: np.ndarray, w: np.ndarray, k_min: int, *, strict: bool = False):
    """Isotonic fit of ``y`` on ``g`` under the level-set invariant.

    Returns ``(values, block_id)``: the calibrated value of every row and its level set (ids in
    ascending order of g). Rows are sorted by ``g``, ties pooled into initial blocks, then PAVA
    pools adjacent blocks on a violation or (unless ``strict``) on equal values. The merge rule
    then merges every block whose count (rows with y = 1 and w > 0) is below ``k_min``, smallest
    g first, into the adjacent block whose merge raises the weighted squared error least (lower
    neighbour on a tie), re-pooling equal values after each merge.
    """
    order = np.argsort(g, kind="mergesort")
    gs, ys, ws = g[order], y[order], w[order]
    # Initial blocks: runs of equal g.
    starts = np.flatnonzero(np.r_[True, np.diff(gs) != 0])
    ends = np.r_[starts[1:], len(gs)]
    blocks = []  # [start, end, sum w*y, sum w, count]
    for a, b in zip(starts, ends):
        blocks.append([a, b, float(np.sum(ws[a:b] * ys[a:b])), float(np.sum(ws[a:b])),
                       int(np.sum((ys[a:b] == 1) & (ws[a:b] > 0)))])

    def merge(i: int) -> None:  # merge block i with block i + 1
        x, z = blocks[i], blocks[i + 1]
        blocks[i] = [x[0], z[1], x[2] + z[2], x[3] + z[3], x[4] + z[4]]
        del blocks[i + 1]

    def mean(blk) -> float:
        return blk[2] / blk[3] if blk[3] > 0 else 0.0

    def pool(i: int) -> int:
        """Pool around block i until no violation (or equal value) with a neighbour."""
        while True:
            if i > 0:
                p, c = blocks[i - 1], blocks[i]
                viol = p[2] * c[3] > c[2] * p[3] + 1e-12 * p[3] * c[3]
                if viol or (not strict and _equal(p[2], p[3], c[2], c[3])):
                    merge(i - 1)
                    i -= 1
                    continue
            if i + 1 < len(blocks):
                c, nx = blocks[i], blocks[i + 1]
                viol = c[2] * nx[3] > nx[2] * c[3] + 1e-12 * c[3] * nx[3]
                if viol or (not strict and _equal(c[2], c[3], nx[2], nx[3])):
                    merge(i)
                    continue
            return i

    i = 0
    while i < len(blocks):
        i = pool(i) + 1
    if k_min > 0:
        total = sum(b[4] for b in blocks)
        if total < k_min:
            while len(blocks) > 1:
                merge(0)
        else:
            while True:
                deficient = [j for j, b in enumerate(blocks) if b[4] < k_min]
                if not deficient:
                    break
                j = deficient[0]  # blocks are in ascending g, so the first is the smallest g

                def cost(a: int) -> float:
                    x, z = blocks[a], blocks[a + 1]
                    if x[3] <= 0 or z[3] <= 0:
                        return 0.0
                    return x[3] * z[3] / (x[3] + z[3]) * (mean(x) - mean(z)) ** 2

                options = []
                if j > 0:
                    options.append((cost(j - 1), 0, j - 1))
                if j + 1 < len(blocks):
                    options.append((cost(j), 1, j))
                _, _, a = min(options)
                merge(a)
                if not strict:
                    pool(a)
    values = np.empty(len(gs))
    ids = np.empty(len(gs), dtype=int)
    for k, b in enumerate(blocks):
        values[b[0]:b[1]] = mean(b)
        ids[b[0]:b[1]] = k
    out_v, out_id = np.empty_like(values), np.empty_like(ids)
    out_v[order], out_id[order] = values, ids
    return out_v, out_id


def calibrated(g1: np.ndarray, A: np.ndarray, variant: str, rng: np.random.Generator):
    """The two arms' calibrated propensities ``(g1*, g0*)`` and arm 1's level sets."""
    w = np.ones_like(g1)
    k_min = {"unc": 0, "o1k5": 5}.get(variant, 1)
    strict = variant == "strict"
    g1_in, g0_in = g1.copy(), 1.0 - g1
    if variant == "o3k1":
        g1_in = np.clip(g1_in, AUTO, 1.0 - AUTO)
        g0_in = 1.0 - g1_in
    if variant == "m2":
        perm = rng.permutation(len(g1))
        g1_in, g0_in = g1_in[perm], g0_in[perm]
    y1 = (A == 1).astype(float)
    y0 = 1.0 - y1
    if variant == "m3":
        y1, y0 = y0, y1
    v1, id1 = calibrate(g1_in, y1, w, k_min, strict=strict)
    v0, _ = calibrate(g0_in, y0, w, k_min, strict=strict)
    if variant == "unc":
        # vdL's truncation: a control-only block takes the arm's smallest treated value.
        v1 = np.maximum(v1, v1[y1 == 1].min())
        v0 = np.maximum(v0, v0[y0 == 1].min())
    return v1, v0, id1


# ---------------------------------------------------------------------------------------------
# The probe estimator: TMLE whose nuisances are fitted once per draw and reused per variant


def _probe_class():
    from cleverly.estimators import TMLE
    from cleverly.estimators._nuisance import Propensity

    class ProbeTMLE(TMLE):
        """TMLE that reuses one draw's nuisance fit and swaps its propensity per variant."""

        def _nuisances(self, data, folds, scaler, config, intermediate_value, seed=None):
            store = self.__dict__.setdefault("_probe_store", {})
            if "fit" not in store:
                store["fit"] = super()._nuisances(
                    data, folds, scaler, config, intermediate_value, seed=seed
                )
            nuisance, extra = store["fit"]
            swap = store.get("swap")
            if swap is not None:
                prop = nuisance.propensity
                cols = np.column_stack([swap[float(a)] for a in prop.arms])
                nuisance = replace(nuisance, propensity=Propensity(cols, prop.arms, simplex=False))
            return nuisance, extra

    return ProbeTMLE


# ---------------------------------------------------------------------------------------------
# Learners and data


def _select(cov, names, learner):
    from sklearn.compose import ColumnTransformer
    from sklearn.pipeline import Pipeline

    sel = ColumnTransformer([("s", "passthrough", [cov.index(c) for c in names])],
                            remainder="drop")
    return Pipeline([("sel", sel), ("m", learner)])


def _first_columns(k, learner):
    from sklearn.compose import ColumnTransformer
    from sklearn.pipeline import Pipeline

    sel = ColumnTransformer([("s", "passthrough", list(range(k)))], remainder="drop")
    # Flattened, so the library routes a sample weight to the final step as it does for D2's Q.
    return Pipeline([("sel", sel), *learner.steps])


def _rigid_q():
    """Logistic on A, W0-W5 and A*W3, with no v (the outcome X is [A, w0..w5, v])."""
    from sklearn.linear_model import LogisticRegression
    from sklearn.pipeline import Pipeline
    from sklearn.preprocessing import FunctionTransformer

    def features(x):
        x = np.asarray(x, dtype=float)
        return np.column_stack([x[:, 0:7], x[:, 0] * x[:, 4]])

    return Pipeline([("f", FunctionTransformer(features)),
                     ("m", LogisticRegression(max_iter=2000))])


def _setup(arm: str, rep: int):
    from sklearn.linear_model import LogisticRegression

    from tests.studies import cluster_mass_concentration_laws as d2
    from tests.studies import sparse_arm_support as s
    from tests.studies import sparse_arm_support_laws as laws

    law = s._mix(120, HI, LO, J=400, M=20)
    rng = np.random.default_rng([18, 4, rep])
    d, cov = laws.draw(law, rng)
    noise_rng = np.random.default_rng([18, 4, rep, 7])
    noise = [f"z{k}" for k in range(NOISE)]
    if arm == "a7":
        for k, name in enumerate(noise):
            d[name] = noise_rng.standard_normal(len(d))
    q, g = d2.learners()
    kw = {"outcome": "Y", "treatment": "A", "covariates": cov}
    est_kw = {"estimands": EST, "cross_fit": arm != "a5", "random_state": rep}
    if arm == "a2":
        g = LogisticRegression(C=np.inf, max_iter=2000)
    elif arm == "a3":
        g = _select(cov, ["v"], LogisticRegression(max_iter=2000))
    elif arm == "a4":
        g = _select(cov, ["v"], LogisticRegression(C=np.inf, max_iter=2000))
    elif arm == "a6":
        q = _rigid_q()
    elif arm == "a7":
        # The library takes treatment covariates only as a subset of the adjustment set, so the
        # noise joins the covariates and Q drops it: the outcome X is [A, w0..w5, v, z0..z29].
        kw["covariates"] = list(cov) + noise
        q = _first_columns(1 + len(cov), q)
    if arm == "a8":
        p1 = np.where(d["v"] == 1, HI, LO)
        d["g1"], d["g0"] = p1, 1 - p1
        kw["treatment_probabilities"] = {1: "g1", 0: "g0"}
    if arm == "a10":
        learners = {}
    else:
        learners = {"outcome_learner": q, "treatment_learner": g}
    return d, kw, {**est_kw, **learners}


# ---------------------------------------------------------------------------------------------
# Readings


def _read(result) -> dict:
    out = {}
    for e in EST:
        x = result[e]
        lev = x.leverage
        mult = float(lev.multiplier) if lev is not None and lev.scales_variance else 1.0
        lo_, hi_ = map(float, x.ci)
        out[e] = [
            float(x.psi),
            math.sqrt(float(x.variance) / mult),
            None if lev is None else float(lev.factor_count),
            mult,
            None if lev is None else float(lev.df),
            (hi_ - lo_) / 2.0,
            lo_,
            hi_,
            None if x.effective_df is None else float(x.effective_df),
            str(x.interval_scale),
        ]
    return out


def _replay(g1, g0, A, Y, q1, q0) -> dict:
    """Plug-in SE of EY1 and the ATE at the given propensities, initial Q held fixed."""
    n = len(A)
    ic1 = A / g1 * (Y - q1) + q1
    ic0 = (1 - A) / g0 * (Y - q0) + q0
    ate = ic1 - ic0
    return {"ey1": float(np.std(ic1, ddof=1) / math.sqrt(n)),
            "ate": float(np.std(ate, ddof=1) / math.sqrt(n))}, (ic1 - ic1.mean(), ate - ate.mean())


def _region(g1, A, R) -> dict:
    T = R & (A == 1)
    inv = 1.0 / g1[T]
    return {
        "t_R": int(T.sum()),
        "N_R": int(R.sum()),
        "B": float(inv.sum() / R.sum()),
        "disp": float(T.sum() * np.sum(inv ** 2) / inv.sum() ** 2) if T.any() else None,
        "region_below": bool(T.sum() / R.sum() < AUTO),
        "clip_binds": bool(np.any(g1[R] < AUTO)),
        "clipped_treated_R": int(np.sum(g1[T] < AUTO)),
    }


def one(task):
    arm, rep = task
    ProbeTMLE = _probe_class()
    d, kw, est_kw = _setup(arm, rep)
    est = ProbeTMLE(**est_kw)
    rng = np.random.default_rng([18, 4, rep, 99])
    t0 = time.perf_counter()
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        raw = est.fit(d, **kw).single()
    fit_s = time.perf_counter() - t0
    nuisance, _ = est.__dict__["_probe_store"]["fit"]
    prop = nuisance.propensity
    g1 = np.asarray(prop.values[:, prop.column_for(1.0)], dtype=float)
    A = d["A"].to_numpy().astype(float)
    Y = d["Y"].to_numpy().astype(float)
    R = d["v"].to_numpy() == 0
    q1 = np.asarray(nuisance.outcome.arms[1.0], dtype=float)
    q0 = np.asarray(nuisance.outcome.arms[0.0], dtype=float)
    gt1 = np.where(~R, HI, LO)
    rec = {"arm": arm, "rep": rep, "fit_s": round(fit_s, 2), "variants": {"raw": _read(raw)}}
    rec["region"] = _region(g1, A, R)
    gb1 = np.clip(g1, AUTO, 1.0 - AUTO)
    rec["region"]["B_g"] = float(np.sum(1 / g1[R & (A == 1)]) / np.sum(1 / gt1[R & (A == 1)]))
    rec["region"]["B_g_bounded"] = float(
        np.sum(1 / gb1[R & (A == 1)]) / np.sum(1 / gt1[R & (A == 1)])
    )
    se_true, (ic1, ate) = _replay(gt1, 1 - gt1, A, Y, q1, q0)
    s_share = {"ey1": float(np.sum(ic1[R] ** 2) / np.sum(ic1 ** 2)),
               "ate": float(np.sum(ate[R] ** 2) / np.sum(ate ** 2))}
    se_raw, _ = _replay(g1, 1 - g1, A, Y, q1, q0)
    se_raw_b, _ = _replay(gb1, 1 - gb1, A, Y, q1, q0)
    rec["replay"] = {"true": se_true, "raw": se_raw, "raw_bounded": se_raw_b, "s": s_share}
    for variant in VARIANTS[arm]:
        if variant == "known":
            store = est.__dict__["_probe_store"]
            store["swap"] = {1.0: gt1, 0.0: 1.0 - gt1}
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                res = est.fit(d, **kw).single()
            store.pop("swap")
            rec["variants"]["known"] = _read(res)
            continue
        v1, v0, ids = calibrated(g1, A, variant, rng)
        store = est.__dict__["_probe_store"]
        store["swap"] = {1.0: v1, 0.0: v0}
        # Option 1 and its kin take no clip under auto; option 2 keeps the auto bound.
        est_v = est
        if variant != "o2k1":
            est_v = ProbeTMLE(**{**est_kw, "g_bounds": (1e-12, 1.0 - 1e-12)})
            est_v.__dict__["_probe_store"] = store
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            res = est_v.fit(d, **kw).single()
        store.pop("swap")
        se_a, _ = _replay(np.maximum(v1, 1e-12), np.maximum(v0, 1e-12), A, Y, q1, q0)
        in_R = np.unique(ids[R])
        t_L = [int(np.sum((ids == k) & (A == 1))) for k in in_R]
        N_L = [int(np.sum(ids == k)) for k in in_R]
        ctrl_only = int(sum(n for n, t in zip(N_L, t_L) if t == 0))
        straddle = int(sum(1 for k in in_R if np.any((ids == k) & ~R)))
        rec["variants"][variant] = _read(res)
        rec["variants"][variant]["cal"] = {
            "replay": se_a,
            "levels_R": len(in_R),
            "t_L": t_L if len(t_L) <= 12 else t_L[:12] + [-1],
            "ctrl_only_R": ctrl_only,
            "straddling": straddle,
            "max_alpha_x_auto": float(np.max(1.0 / np.maximum(v1[A == 1], 1e-300)) * AUTO),
            "max_alpha0_x_auto": float(np.max(1.0 / np.maximum(v0[A == 0], 1e-300)) * AUTO),
            "any_level_below": bool(any(t / n < AUTO for t, n in zip(t_L, N_L) if n)),
        }
    return rec


# ---------------------------------------------------------------------------------------------
# Driver


def _compact(x):
    """Floats to 7 significant digits, so 5,280 draws stay near the plan's 5 MB."""
    if isinstance(x, float):
        return float(f"{x:.7g}") if math.isfinite(x) else None
    if isinstance(x, dict):
        return {k: _compact(v) for k, v in x.items()}
    if isinstance(x, list):
        return [_compact(v) for v in x]
    return x


def _done(path: Path) -> set[int]:
    if not path.exists():
        return set()
    done = set()
    for line in path.read_text().splitlines():
        try:
            done.add(int(json.loads(line)["rep"]))
        except (ValueError, KeyError):
            continue
    return done


def run(arm: str, reps: int, jobs: int, out_dir: str) -> None:
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    path = out / f"{arm}.jsonl"
    if path.exists():
        # A run killed mid-write leaves a partial last line: cut it so the next append is clean.
        raw = path.read_bytes()
        if raw and not raw.endswith(b"\n"):
            path.write_bytes(raw[: raw.rfind(b"\n") + 1])
    todo = [(arm, r) for r in range(reps) if r not in _done(path)]
    print(f"{arm}: {len(todo)} draws to run", flush=True)
    with ProcessPoolExecutor(jobs) as ex, path.open("a") as fh:
        for k, rec in enumerate(ex.map(one, todo, chunksize=1)):
            fh.write(json.dumps(_compact(rec), separators=(",", ":")) + "\n")
            fh.flush()
            if (k + 1) % 20 == 0:
                print(f"{arm}: {k + 1}/{len(todo)}", flush=True)


def timing(arm: str, reps: int, jobs: int) -> None:
    t0 = time.perf_counter()
    with ProcessPoolExecutor(jobs) as ex:
        recs = list(ex.map(one, [(arm, 10_000 + r) for r in range(reps)]))
    wall = time.perf_counter() - t0
    fits = [r["fit_s"] for r in recs]
    print(f"{arm}: {reps} draws in {wall:.0f} s on {jobs} jobs; first fit {np.mean(fits):.1f} s "
          f"mean; {wall * jobs / reps:.1f} core-s per draw")


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "run":
        run(sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), sys.argv[5])
    elif cmd == "time":
        timing(sys.argv[2], int(sys.argv[3]), int(sys.argv[4]))
    elif cmd == "summarize":
        from p04_summary import summarize

        summarize(sys.argv[2], sys.argv[3])
    else:
        raise SystemExit(__doc__)
