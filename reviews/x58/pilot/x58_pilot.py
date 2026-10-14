"""X58 calibration pilot: per-cell draws of the corrected per-arm OAT interval.

Run from the cleverly-tmle checkout on branch claude/project-thread-qm2csl:

    PYTHONPATH=<cleverly-tmle> python x58_pilot.py --reps 1000 --jobs 4

Each cell's draws go to parts/<cell>.csv; a finished part is skipped, so the run resumes after
a container restart. Seeds are pilot-only (9_100_000 + 10_000 * cell index + replicate) and
are not the study's seeds.
"""

from __future__ import annotations

import argparse
import os
import time
import warnings
from multiprocessing import Pool
from typing import Any

import numpy as np
import pandas as pd

from cleverly.estimators import CTMLE
from cleverly.estimators._oat_stack import corrected_curves, fitted_stack
from cleverly.exceptions import DataError
from cleverly.learners import ParametricMechanism, ParametricOutcome
from tests.studies import oat_parametric_quadrature as quad
from tests.studies import oat_per_arm_laws as laws

HERE = os.path.dirname(os.path.abspath(__file__))
PARTS = os.path.join(HERE, os.environ.get("X58_PILOT_PARTS", "parts"))


def _binary(law: laws.OatLaw):
    return lambda n, seed: law.sample(n, seed)[0]


CELLS: dict[str, dict[str, Any]] = {
    "binary_active__n1500": dict(sample=_binary(laws.BINARY_ACTIVE), n=1500),
    "ladder__n500": dict(sample=_binary(laws.BINARY_ACTIVE), n=500),
    "ladder__n2000": dict(sample=_binary(laws.BINARY_ACTIVE), n=2000),
    "ladder__n8000": dict(sample=_binary(laws.BINARY_ACTIVE), n=8000),
    "shared_prognosis__n1500": dict(
        sample=lambda n, s: quad.sample(quad.SHARED_PROGNOSIS, n, s), n=1500
    ),
    "kappa_cubic__n1500": dict(sample=lambda n, s: quad.sample(quad.U_SHAPED, n, s), n=1500),
    "kappa_linear__n1500": dict(
        sample=lambda n, s: quad.sample(quad.U_SHAPED, n, s), n=1500, degree=1
    ),
    "bounds_active__n1500": dict(
        sample=lambda n, s: quad.sample(quad.STEEP, n, s), n=1500, g_bounds=(0.05, 0.95)
    ),
    "auto_bounds__n1500": dict(sample=_binary(laws.BINARY_ACTIVE), n=1500, g_bounds="auto"),
    "bounded_outcome__n1500": dict(
        sample=lambda n, s: quad.sample(quad.BINARY_ACTIVE, n, s, bounded=(2.0, 10.0)),
        n=1500,
        q_bounds=(2.0, 10.0),
    ),
    "pseudo_true__n1500": dict(
        sample=_binary(laws.BINARY_ACTIVE), n=1500, covariates=("W2", "W3")
    ),
    "sharp_null__n1000": dict(sample=_binary(laws.BINARY_NULL), n=1000),
    "power__n700": dict(sample=_binary(laws.BINARY_ACTIVE), n=700),
}


def fit(frame: pd.DataFrame, spec: dict[str, Any]) -> Any:
    options: dict[str, Any] = {}
    if spec.get("q_bounds") is not None:
        options["q_bounds"] = spec["q_bounds"]
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return (
            CTMLE(
                strategy="oat",
                outcome_learner=ParametricOutcome(),
                treatment_learner=ParametricMechanism(degree=spec.get("degree", 3)),
                cross_fit=False,
                simultaneous=False,
                estimands=("ey0", "ey1", "ate"),
                g_bounds=spec.get("g_bounds", laws.G_BOUNDS),
                max_iter=100,
                tol=1e-10,
                random_state=0,
                **options,
            )
            .fit(
                frame,
                outcome="Y",
                treatment="A",
                covariates=list(spec.get("covariates", ("W1", "W2", "W3"))),
            )
            .single()
        )


def one(payload: tuple[str, int, int]) -> dict[str, Any]:
    name, index, replicate = payload
    spec = CELLS[name]
    seed = 9_100_000 + 10_000 * index + replicate
    frame = spec["sample"](spec["n"], seed)
    row: dict[str, Any] = {"replicate": replicate, "seed": seed}
    start = time.perf_counter()
    try:
        result = fit(frame, spec)
    except DataError as exc:
        row["refused"] = str(exc)[:80]
        return row
    stack = fitted_stack(result)
    out = corrected_curves(stack.problem, stack.theta)
    n = result.n
    c = out.curves * stack.scale
    psi = np.array([result["ey0"].psi, result["ey1"].psi])
    row.update(
        refused="",
        seconds=time.perf_counter() - start,
        min_rcond=min(out.reciprocal_conditions.values()),
        outer=sum(out.outer_binding),
        mismatch=stack.targeted_mismatch,
        converged=bool(result.fluctuations["mean"].converged),
        clipped0=out.clipped_share["g_bounds"][0],
        clipped1=out.clipped_share["g_bounds"][1],
        cov01=float(np.cov(c[:, 0], c[:, 1])[0, 1] / n),
    )
    curves = {"ey0": c[:, 0], "ey1": c[:, 1], "ate": c[:, 1] - c[:, 0]}
    values = {"ey0": psi[0], "ey1": psi[1], "ate": psi[1] - psi[0]}
    if spec.get("q_bounds") is None:
        values["logrr"] = float(np.log(psi[1] / psi[0]))
        curves["logrr"] = c[:, 1] / psi[1] - c[:, 0] / psi[0]
        values["logor"] = float(np.log(psi[1] / (1 - psi[1])) - np.log(psi[0] / (1 - psi[0])))
        curves["logor"] = c[:, 1] / (psi[1] * (1 - psi[1])) - c[:, 0] / (psi[0] * (1 - psi[0]))
    for key, curve in curves.items():
        row[f"psi_{key}"] = values[key]
        row[f"se_{key}"] = float(np.std(curve, ddof=1) / np.sqrt(n))
    for key in ("ey0", "ey1", "ate"):
        row[f"shipped_{key}"] = float(result[key].plugin_std_error)
    row["se_ate_nocross"] = float(np.sqrt(row["se_ey0"] ** 2 + row["se_ey1"] ** 2))
    return row


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--reps", type=int, default=1000)
    parser.add_argument("--jobs", type=int, default=4)
    parser.add_argument("--cells", nargs="*", default=list(CELLS))
    args = parser.parse_args()
    os.makedirs(PARTS, exist_ok=True)
    names = list(CELLS)
    with Pool(args.jobs) as pool:
        for name in args.cells:
            path = os.path.join(PARTS, f"{name}.csv")
            if os.path.exists(path):
                print(f"{name}: done", flush=True)
                continue
            start = time.time()
            payloads = [(name, names.index(name), r) for r in range(args.reps)]
            rows = pool.map(one, payloads, chunksize=10)
            pd.DataFrame(rows).to_csv(path + ".tmp", index=False)
            os.replace(path + ".tmp", path)
            print(f"{name}: {args.reps} draws in {time.time() - start:.0f}s", flush=True)


if __name__ == "__main__":
    main()
