"""P04c (X151-F18, development, not gated): a level-only calibration of the variance's weights.

The rev 5 review found the estimator self-normalizes in the sparse region: it ignores ĝ's level
there but reads its shape (R1 raised the SD 3.5-6.5%). The plug-in at α* (R1v) flattens the shape
inside each level set, so with dispersed 1/ĝ it can fall below the estimator's variance (a7).
R1s keeps the shape and fixes the level: on each level set L of the constrained calibration (k_min
treated rows), the treated weight is (1/ĝ_i)·N_L / Σ_{treated in L}(1/ĝ), so Σ_{treated in L} w = N_L
(balance) while the ratios between rows stay ĝ's. Arm 0 alike on 1 − ĝ. Replay only: one fit per
draw, no re-targeting (the estimate is unchanged under R1v and R1s).

Arms a1, a3, a5, a6, a7 and a9 (P04b's misspecified rigid Q), P04's seeds [18, 4, rep], so the raw
estimates equal P04's. Per draw: the raw read, the replays at the true g, the bounded raw ĝ, α* and
R1s at k_min 1 and 5 (shape from raw ĝ, ``s``; from the auto-bounded ĝ the estimator
targets with, ``b``), the largest arm-1 weight times the auto bound for each, the dispersion of 1/ĝ over R's treated rows, and each level set count in R.
Usage, from a cleverly-tmle checkout on PYTHONPATH:  python p04c_shape.py run a7 600 4 p04_out
"""

import json
import sys
import time
import warnings
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

import p04b_misspecified_q  # noqa: F401  (registers a9)
import p04_mechanism as m


def _shape(g, y, ids):
    """Balanced, shape-keeping propensity on the rows with y = 1: N_L/Σ_{y=1 in L} 1/g per level set."""
    out = np.ones_like(g)
    for k in np.unique(ids):
        L = ids == k
        T = L & (y == 1)
        if T.any():
            out[T] = g[T] * np.sum(1.0 / g[T]) / L.sum()
    return out


def one(task):
    arm, rep = task
    ProbeTMLE = m._probe_class()
    d, kw, est_kw = m._setup(arm, rep)
    est = ProbeTMLE(**est_kw)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        raw = est.fit(d, **kw).single()
    nuisance, _ = est.__dict__["_probe_store"]["fit"]
    prop = nuisance.propensity
    g1 = np.asarray(prop.values[:, prop.column_for(1.0)], dtype=float)
    A = d["A"].to_numpy().astype(float)
    Y = d["Y"].to_numpy().astype(float)
    R = d["v"].to_numpy() == 0
    q1 = np.asarray(nuisance.outcome.arms[1.0], dtype=float)
    q0 = np.asarray(nuisance.outcome.arms[0.0], dtype=float)
    gt1 = np.where(~R, m.HI, m.LO)
    gb1 = np.clip(g1, m.AUTO, 1.0 - m.AUTO)
    T = R & (A == 1)
    inv = 1.0 / g1[T]
    rec = {"arm": arm, "rep": rep, "raw": m._read(raw),
           "disp": float(T.sum() * np.sum(inv ** 2) / np.sum(inv) ** 2),
           "replay": {"true": m._replay(gt1, 1 - gt1, A, Y, q1, q0)[0],
                      "raw_bounded": m._replay(gb1, 1 - gb1, A, Y, q1, q0)[0]}}
    w = np.ones_like(g1)
    y1, y0 = (A == 1).astype(float), (A == 0).astype(float)
    for k in (1, 5):
        v1, id1 = m.calibrate(g1, y1, w, k)
        v0, id0 = m.calibrate(1.0 - g1, y0, w, k)
        s1, s0 = _shape(g1, y1, id1), _shape(1.0 - g1, y0, id0)
        # The estimator's own shape: the auto-bounded ĝ (review 3, B1).
        b1, b0 = _shape(gb1, y1, id1), _shape(1.0 - gb1, y0, id0)
        rec["replay"][f"a{k}"] = m._replay(np.maximum(v1, 1e-12), np.maximum(v0, 1e-12), A, Y, q1, q0)[0]
        rec["replay"][f"s{k}"] = m._replay(s1, s0, A, Y, q1, q0)[0]
        rec["replay"][f"b{k}"] = m._replay(b1, b0, A, Y, q1, q0)[0]
        rec[f"max_w_x_auto_s{k}"] = float(np.max(1.0 / s1[A == 1]) * m.AUTO)
        rec[f"max_w_x_auto_b{k}"] = float(np.max(1.0 / b1[A == 1]) * m.AUTO)
        rec[f"max_w_x_auto_a{k}"] = float(np.max(1.0 / np.maximum(v1[A == 1], 1e-300)) * m.AUTO)
        rec[f"levels_R{k}"] = int(len(np.unique(id1[R])))
    return rec


def run(arm, reps, jobs, out_dir):
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    path = out / f"p04c_{arm}.jsonl"
    done = set()
    if path.exists():
        raw = path.read_bytes()
        if raw and not raw.endswith(b"\n"):
            path.write_bytes(raw[: raw.rfind(b"\n") + 1])
        done = {json.loads(x)["rep"] for x in path.read_text().splitlines() if x.strip()}
    todo = [(arm, r) for r in range(reps) if r not in done]
    print(f"{arm}: {len(todo)} draws to run", flush=True)
    t0 = time.perf_counter()
    with ProcessPoolExecutor(jobs) as ex, path.open("a") as fh:
        for i, rec in enumerate(ex.map(one, todo, chunksize=1)):
            fh.write(json.dumps(m._compact(rec), separators=(",", ":")) + "\n")
            fh.flush()
            if (i + 1) % 100 == 0:
                print(f"{arm}: {i + 1}/{len(todo)} ({time.perf_counter() - t0:.0f} s)", flush=True)


if __name__ == "__main__":
    run(sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), sys.argv[5])
