"""Throwaway-seed calibration pilot of ``learned-regimen-ltmle`` (X11 PR K, part (b)).

4,000 draws of each of three cells at n = 2,000 on the study's one law, from
``SeedSequence([LABEL, k, draw]).generate_state(2)`` (sample seed, fold seed). The
``validation_rows`` cell reuses the ``declared`` cell's seeds (``k = 0``), so the two arms of
``fold_locality`` are paired on one sample and one partition, as the declared run pairs them. The
script refuses a LABEL whose sample seeds meet a declared sample seed, before any draw.

Each draw fits ``LTMLE(LearnedRegimen(), n_folds=10)`` with the study's learners and runs the
harness of ``tests/studies/_learned_regimen_law.py`` (rule L4 in every fold, the quadrature
truth, the variance rebuilt from the node steps). Cells:

``declared``         the declared learners (primary, ``interval_calibration``, the positive arm
                     of ``fold_locality``);
``validation_rows``  the declared learners, each fold's rules learned on its validation rows
                     (the control arm of ``fold_locality``);
``misspecified``     the node-1 learner without ``W1`` (``drop_w1``; ``targeting_necessity``);
``squared_w1``       the node-1 learner on ``(W1^2, W2)`` (``conservative_coverage``), drawn
                     only by the redesign pilot, label 20271437.

The probe of the ``declared`` cell is label 20271413 and the redesign pilot label 20271437,
each with its own output directory.

Errors are recorded, not hidden. Run from the cleverly worktree with PYTHONPATH=src:. and one
thread per library:

    python X11-K-calibration-pilot.py <out dir> [jobs] [label] [cells]
    python X11-K-calibration-pilot.py <out dir> summary
"""

import os
import sys
import time
import warnings

import numpy as np
import pandas as pd
from joblib import Parallel, delayed
from scipy.stats import beta

from tests.studies import _learned_regimen_law as law

OUT = sys.argv[1]
LABEL = int(sys.argv[3]) if len(sys.argv) > 3 and sys.argv[2] != "summary" else 20271401
DRAWS = 4_000
N = 2_000
#: cell -> (seed index, node-1 learner, mutation)
CELLS = {
    "declared": (0, "declared", False),
    "validation_rows": (0, "declared", True),
    # The first pilot's ``misspecified`` cell: the learner ``drop_w1`` (named ``misspecified``
    # when the first pilot ran; the law module renamed it after that pilot, unchanged).
    "misspecified": (2, "drop_w1", False),
    # The redesign pilot of ``conservative_coverage`` (label 20271437, index 0).
    "squared_w1": (0, "squared_w1", False),
}
CRITICAL = law.CRITICAL


def seeds(k: int, i: int) -> tuple[int, int]:
    s, f = np.random.SeedSequence([LABEL, k, i]).generate_state(2)
    return int(s), int(f)


def one(cell: str, i: int) -> dict:
    k, node1, mutation = CELLS[cell]
    s, f = seeds(k, i)
    frame = law.draw(N, s)
    start = time.perf_counter()
    try:
        with warnings.catch_warnings(record=True) as other:
            warnings.simplefilter("always")
            fitted = law.measured(frame, node1, f, mutation=mutation)
    except Exception as exc:  # recorded, not hidden
        return {"cell": cell, "i": i, "error": repr(exc)[:300]}
    estimate = fitted.estimate
    return {
        "cell": cell,
        "i": i,
        "error": "",
        "seconds": time.perf_counter() - start,
        "estimate": float(estimate.psi),
        "se": float(estimate.std_error),
        "truth": fitted.truth.truth,
        "oracle": fitted.truth.oracle_se,
        "untargeted": law.untargeted_estimate(fitted.result),
        "rows_checked": fitted.truth.rows_checked,
        "solver": fitted.solver_warnings,
        "other_warnings": "|".join(sorted({w.category.__name__ for w in other})),
    }


def _cp(hits: int, total: int, level: float = 0.99) -> tuple[float, float]:
    a = (1 - level) / 2
    low = 0.0 if hits == 0 else beta.ppf(a, hits, total - hits + 1)
    high = 1.0 if hits == total else beta.ppf(1 - a, hits + 1, total - hits)
    return float(low), float(high)


def _read(error: np.ndarray, se: np.ndarray) -> dict:
    covered = np.abs(error) <= CRITICAL * se
    sd = float(np.std(error, ddof=1))
    return {
        "se_ratio": float(np.mean(se) / sd),
        "coverage": float(np.mean(covered)),
        "coverage_ci": _cp(int(covered.sum()), covered.size),
        "std_bias": float(np.mean(error) / sd),
        "sd": sd,
    }


def _line(name: str, r: dict) -> str:
    return (
        f"{name}: ratio {r['se_ratio']:.4f} cov {r['coverage']:.4f} "
        f"[{r['coverage_ci'][0]:.4f}, {r['coverage_ci'][1]:.4f}] std bias {r['std_bias']:+.4f} "
        f"sd {r['sd']:.5f}"
    )


def summary() -> None:
    frames = {}
    for cell in CELLS:
        if not os.path.exists(f"{OUT}/{cell}.parquet"):
            continue
        rows = pd.read_parquet(f"{OUT}/{cell}.parquet")
        bad = rows["error"].astype(bool)
        print(
            f"\n== {cell}: {rows['i'].nunique()} draws, {int(bad.sum())} errors, "
            f"solver warnings {int(rows.loc[~bad, 'solver'].sum())}, "
            f"rows checked all {bool((rows.loc[~bad, 'rows_checked'] == N).all())}, "
            f"mean seconds {rows.loc[~bad, 'seconds'].mean():.3f}, "
            f"other warnings {sorted(set(rows.loc[~bad, 'other_warnings']) - {''})}"
        )
        if bad.any():
            print(rows.loc[bad, "error"].value_counts().head())
        rows = rows.loc[~bad].set_index("i")
        frames[cell] = rows
        error = (rows["estimate"] - rows["truth"]).to_numpy(float)
        se = rows["se"].to_numpy(float)
        r = _read(error, se)
        print(" " + _line("positive", r))
        print(
            f"  oracle/sd {rows['oracle'].mean() / r['sd']:.4f} truth mean "
            f"{rows['truth'].mean():.5f} sd {rows['truth'].std():.5f}"
        )
        print("  " + _line("shrunken x0.8", _read(error, 0.8 * se)))
        bound = law.law_limit()["bound"]
        noise = np.random.default_rng(1).standard_normal(error.size) * bound / np.sqrt(N)
        print("  " + _line(f"noise ({bound:.6f})", _read(error + noise, se)))
        untargeted = (rows["untargeted"] - rows["truth"]).to_numpy(float)
        u_sd = float(np.std(untargeted, ddof=1))
        print(
            f"  untargeted: std bias (own sd) {np.mean(untargeted) / u_sd:+.4f}, "
            f"displacement {np.mean(untargeted - error) / r['sd']:+.4f}"
        )
    if not {"declared", "validation_rows"} <= set(frames):
        return
    positive, control = frames["declared"], frames["validation_rows"]
    shared = positive.index.intersection(control.index)
    error = (positive.loc[shared, "estimate"] - positive.loc[shared, "truth"]).to_numpy(float)
    mutated = (control.loc[shared, "estimate"] - control.loc[shared, "truth"]).to_numpy(float)
    sd, m_sd = float(np.std(error, ddof=1)), float(np.std(mutated, ddof=1))
    print(
        f"\n== fold_locality on {shared.size} paired draws: positive std bias "
        f"{np.mean(error) / sd:+.4f}, control std bias (own sd) {np.mean(mutated) / m_sd:+.4f}, "
        f"displacement {np.mean(mutated - error) / sd:+.4f}"
    )


if __name__ == "__main__" and len(sys.argv) > 2 and sys.argv[2] == "summary":
    summary()
elif __name__ == "__main__":
    from tests.canonical.learned_rule_run import declared_sample_seeds

    declared = declared_sample_seeds()
    jobs = int(sys.argv[2]) if len(sys.argv) > 2 else 2
    chosen = sys.argv[4].split(",") if len(sys.argv) > 4 else list(CELLS)
    drawn = {seeds(CELLS[cell][0], i)[0] for cell in chosen for i in range(DRAWS)}
    if drawn & declared:
        raise SystemExit(f"refused: label {LABEL} draws {len(drawn & declared)} declared seeds")
    for cell in chosen:
        start = time.time()
        rows = Parallel(n_jobs=jobs, batch_size=8)(delayed(one)(cell, i) for i in range(DRAWS))
        pd.DataFrame(rows).to_parquet(f"{OUT}/{cell}.parquet")
        print(cell, "done", round(time.time() - start), "s", flush=True)
