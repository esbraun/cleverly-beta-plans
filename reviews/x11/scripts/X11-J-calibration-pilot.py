"""Throwaway-seed calibration pilot of ``learned-rule-intermediate`` (X11 PR J, part (j)).

4,000 draws of each of three cells at n = 2,000 on the study's one law, from
``SeedSequence([LABEL, cell, draw]).generate_state(2)`` (sample seed, fold seed). The script
refuses a LABEL whose sample seeds meet a declared sample seed, before any draw.

Each draw fits the declared estimator (``TMLE(learned_rule=LearnedRule(), n_folds=10,
cv_evaluation=True, targeting_scheme="pooled", g_bounds="auto")`` with ``intermediate="Z"``, or
the known rule ``1{W1 > 0}`` through the same path) and runs the harness of
``tests/studies/_learned_rule_intermediate_law.py`` (rule L4 at each level, the longhand
variance check, the curve without ``1{Z = z}/q``). Cells:

``learned``  the declared learner, learned rule (primary, ``interval_calibration``, the
             ``term_dropped_control``);
``known``    the declared learner, known rule ``1{W1 > 0}`` (``interval_calibration``);
``drop_w1``  the learner without ``W1``, learned rule (``targeting_necessity``).

Errors are recorded, not hidden. Run from the cleverly worktree with PYTHONPATH=src:. and one
thread per library:

    python X11-J-calibration-pilot.py <out dir> [jobs]
    python X11-J-calibration-pilot.py <out dir> summary

The probe of the learned cell (label 20270823, 4,000 draws) runs as

    python X11-J-calibration-pilot.py <probe dir> 4 20270823 learned
"""

import sys
import time
import warnings

import numpy as np
import pandas as pd
from joblib import Parallel, delayed
from scipy.stats import beta

from tests.studies import _learned_rule_intermediate_law as law

OUT = sys.argv[1]
LABEL = int(sys.argv[3]) if len(sys.argv) > 3 and sys.argv[2] != "summary" else 20270811
DRAWS = 4_000
N = 2_000
CELLS = {"learned": ("declared", False), "known": ("declared", True), "drop_w1": ("drop_w1", False)}
CRITICAL = law.CRITICAL


def seeds(k: int, i: int) -> tuple[int, int]:
    s, f = np.random.SeedSequence([LABEL, k, i]).generate_state(2)
    return int(s), int(f)


def one(cell: str, i: int) -> list[dict]:
    k = list(CELLS).index(cell)
    s, f = seeds(k, i)
    frame = law.draw(N, s)
    learner, known = CELLS[cell]
    start = time.perf_counter()
    try:
        with warnings.catch_warnings(record=True) as other:
            warnings.simplefilter("always")
            fitted = law.measured(frame, learner, f, known=known)
    except Exception as exc:  # recorded, not hidden
        return [{"cell": cell, "i": i, "z": z, "error": repr(exc)} for z in law.LEVELS]
    seconds = time.perf_counter() - start
    rows = []
    for z in law.LEVELS:
        estimate = fitted.estimate(z)
        truth = fitted.truths[z]
        rows.append(
            {
                "cell": cell,
                "i": i,
                "z": z,
                "error": "",
                "seconds": seconds,
                "estimate": float(estimate.psi),
                "se": float(estimate.std_error),
                "truth": truth.truth,
                "oracle": truth.oracle_se,
                "dropped_se": truth.dropped_std_error,
                "untargeted": law.untargeted_estimate(fitted.results[z]),
                "rows_checked": truth.rows_checked,
                "solver": fitted.solver_warnings,
                "other_warnings": "|".join(sorted({w.category.__name__ for w in other})),
            }
        )
    return rows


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
    }


def summary() -> None:
    for cell in CELLS:
        rows = pd.read_parquet(f"{OUT}/{cell}.parquet")
        bad = rows["error"].astype(bool)
        print(
            f"\n== {cell}: {rows['i'].nunique()} draws, {int(bad.sum()) // 2} errors, "
            f"solver warnings {int(rows.loc[~bad, 'solver'].sum()) // 2}, "
            f"rows checked all {bool((rows.loc[~bad, 'rows_checked'] == N).all())}, "
            f"mean seconds {rows.loc[~bad, 'seconds'].mean():.3f}, "
            f"other warnings {sorted(set(rows.loc[~bad, 'other_warnings']) - {''})}"
        )
        if bad.any():
            print(rows.loc[bad, "error"].value_counts().head())
        rows = rows.loc[~bad]
        for z in law.LEVELS:
            at = rows.loc[rows["z"] == z]
            error = (at["estimate"] - at["truth"]).to_numpy(float)
            se = at["se"].to_numpy(float)
            sd = float(np.std(error, ddof=1))
            r = _read(error, se)
            print(
                f" z={z:g} ratio {r['se_ratio']:.4f} cov {r['coverage']:.4f} "
                f"[{r['coverage_ci'][0]:.4f}, {r['coverage_ci'][1]:.4f}] "
                f"std bias {r['std_bias']:+.4f} sd {sd:.5f} oracle/sd {at['oracle'].mean() / sd:.4f} "
                f"truth mean {at['truth'].mean():.5f} sd {at['truth'].std():.5f}"
            )
            c = _read(error, 0.8 * se)
            print(f"   shrunken x0.8: ratio {c['se_ratio']:.4f} cov {c['coverage']:.4f}")
            bound = law.level_limit(z)["known_bound" if cell == "known" else "bound"]
            noise = np.random.default_rng(1).standard_normal(error.size) * bound / np.sqrt(N)
            c = _read(error + noise, se)
            print(f"   noise ({bound:.6f}): ratio {c['se_ratio']:.4f} cov {c['coverage']:.4f}")
            c = _read(error, at["dropped_se"].to_numpy(float))
            print(
                f"   term dropped: ratio {c['se_ratio']:.4f} cov {c['coverage']:.4f} "
                f"[{c['coverage_ci'][0]:.4f}, {c['coverage_ci'][1]:.4f}]"
            )
            untargeted = (at["untargeted"] - at["truth"]).to_numpy(float)
            u_sd = float(np.std(untargeted, ddof=1))
            print(
                f"   untargeted: std bias (own sd) {np.mean(untargeted) / u_sd:+.4f}, "
                f"displacement {np.mean(untargeted - error) / sd:+.4f}"
            )


if __name__ == "__main__" and len(sys.argv) > 2 and sys.argv[2] == "summary":
    summary()
elif __name__ == "__main__":
    from tests.canonical.learned_rule_run import declared_sample_seeds

    declared = declared_sample_seeds()
    jobs = int(sys.argv[2]) if len(sys.argv) > 2 else 2
    chosen = sys.argv[4].split(",") if len(sys.argv) > 4 else list(CELLS)
    drawn = {seeds(list(CELLS).index(cell), i)[0] for cell in chosen for i in range(DRAWS)}
    if drawn & declared:
        raise SystemExit(f"refused: label {LABEL} draws {len(drawn & declared)} declared seeds")
    for cell in chosen:
        start = time.time()
        rows = Parallel(n_jobs=jobs, batch_size=16)(delayed(one)(cell, i) for i in range(DRAWS))
        pd.DataFrame([row for draw in rows for row in draw]).to_parquet(f"{OUT}/{cell}.parquet")
        print(cell, "done", round(time.time() - start), "s", flush=True)
