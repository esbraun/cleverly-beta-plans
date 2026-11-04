"""Throwaway-seed calibration pilot of ``learned-rule-arms`` (X11 PR H, part (d)).

4,000 draws of each of three cells at n = 2,000 on the study's one law (``three_arms``), from
``SeedSequence([LABEL, cell, draw]).generate_state(2)`` (sample seed, fold seed). LABEL is read
by no declared stream.

Each draw fits the declared estimator (``TMLE(learned_rule=LearnedRule(), n_folds=10,
cv_evaluation=True, targeting_scheme="pooled", g_bounds="auto")`` with the multinomial
``LogisticRegression(C=inf)`` treatment learner) with one outcome learner of
``tests/studies/_learned_rule_arms_law.py``, runs the harness (rule L4 on every row and on the
stored (n, V) fold rules), and records the estimate, SE, truth, oracle SE, untargeted plug-in,
the margin diagnostic columns and the solver warnings:

``declared``           the correct outcome learner (``interval_calibration`` and the primary);
``missing_quadratic``  the learner without ``A2 W1^2`` (``conservative_coverage``);
``drop_w1``            the learner without ``W1`` (``targeting_necessity``).

Errors are recorded, not hidden. Run from the cleverly worktree with PYTHONPATH=src:. and one
thread per library:

    python X11-H-calibration-pilot.py <out dir> [jobs]

Then summarise the rows:

    python X11-H-calibration-pilot.py <out dir> summary
"""

import sys
import time
import warnings

import numpy as np
import pandas as pd
from joblib import Parallel, delayed
from scipy.stats import beta

from tests.studies import _learned_rule_arms_law as law

OUT = sys.argv[1]
LABEL = 20268801  # no declared stream reads this label
DRAWS = 4_000
N = 2_000
CELLS = ("declared", "missing_quadratic", "drop_w1")
CRITICAL = law.CRITICAL


def one(cell: str, i: int) -> dict:
    k = CELLS.index(cell)
    s, f = np.random.SeedSequence([LABEL, k, i]).generate_state(2)
    frame = law.draw(N, int(s))
    row: dict = {"cell": cell, "i": i, "error": ""}
    start = time.perf_counter()
    try:
        with warnings.catch_warnings(record=True) as other:
            warnings.simplefilter("always")
            fitted = law.measured(frame, law.outcome_learner(cell), int(f))
    except Exception as exc:  # recorded, not hidden
        row["error"] = repr(exc)
        return row
    row["seconds"] = time.perf_counter() - start
    result = fitted.result
    estimate = result.estimates[law.ESTIMAND]
    row.update(
        estimate=float(estimate.psi),
        se=float(estimate.std_error),
        truth=fitted.truth.truth,
        oracle=fitted.truth.oracle_se,
        untargeted=law.untargeted_estimate(result),
        rows_checked=fitted.truth.rows_checked,
        solver=fitted.solver_warnings,
        other_warnings="|".join(sorted({w.category.__name__ for w in other})),
        **law.margin_columns(result, cell),
    )
    return row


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


def summary(bound: float) -> None:
    for cell in CELLS:
        rows = pd.read_parquet(f"{OUT}/{cell}.parquet")
        bad = rows["error"].astype(bool)
        print(
            f"\n== {cell}: {len(rows)} draws, {int(bad.sum())} errors, "
            f"solver warnings {int(rows['solver'].sum())} in "
            f"{int((rows['solver'] > 0).sum())} draws, "
            f"rows checked all {bool((rows['rows_checked'] == N).all())}, "
            f"mean seconds {rows['seconds'].mean():.3f}, "
            f"other warnings {sorted(set(rows['other_warnings']) - {''})}"
        )
        if bad.any():
            print(rows.loc[bad, "error"].value_counts().head())
        rows = rows.loc[~bad]
        error = (rows["estimate"] - rows["truth"]).to_numpy(float)
        se = rows["se"].to_numpy(float)
        r = _read(error, se)
        print(
            f"targeted   ratio {r['se_ratio']:.4f} cov {r['coverage']:.4f} "
            f"[{r['coverage_ci'][0]:.4f}, {r['coverage_ci'][1]:.4f}] "
            f"std bias {r['std_bias']:+.4f} oracle/sd {rows['oracle'].mean() / np.std(error, ddof=1):.4f} "
            f"truth mean {rows['truth'].mean():.5f} sd {rows['truth'].std():.5f}"
        )
        for factor in (0.8, 0.6):
            c = _read(error, factor * se)
            print(f"  shrunken x{factor}: ratio {c['se_ratio']:.4f} cov {c['coverage']:.4f} "
                  f"[{c['coverage_ci'][0]:.4f}, {c['coverage_ci'][1]:.4f}]")
        noise = np.random.default_rng(1).standard_normal(error.size) * bound / np.sqrt(N)
        c = _read(error + noise, se)
        print(f"  noise (one bound unit {bound:.6f}): ratio {c['se_ratio']:.4f} "
              f"cov {c['coverage']:.4f} bias {c['std_bias']:+.4f}")
        untargeted = (rows["untargeted"] - rows["truth"]).to_numpy(float)
        u = _read(untargeted, se)
        displacement = np.mean(untargeted - error) / np.std(error, ddof=1)
        print(f"untargeted std bias (own sd) {u['std_bias']:+.4f}, in targeted SDs "
              f"{np.mean(untargeted) / np.std(error, ddof=1):+.4f}; displacement {displacement:+.4f}")
        for column in ("limit_disagreement", "near_tie_share", "min_arm_share"):
            values = rows[column].to_numpy(float)
            print(f"  {column}: mean {values.mean():.4f} q05 {np.quantile(values, 0.05):.4f} "
                  f"q95 {np.quantile(values, 0.95):.4f} min {values.min():.4f}")
        lost = (rows["min_arm_share"] == 0).mean()
        print(f"  draws whose realized rule assigns some arm to no row: {lost:.4f}")
        if cell == "drop_w1":
            print("  truth values (rules):", rows["truth"].round(5).value_counts().head(6).to_dict())


if __name__ == "__main__" and len(sys.argv) > 2 and sys.argv[2] == "summary":
    summary(float(sys.argv[3]))
elif __name__ == "__main__":
    jobs = int(sys.argv[2]) if len(sys.argv) > 2 else 2
    for cell in CELLS:
        start = time.time()
        rows = Parallel(n_jobs=jobs, batch_size=16)(delayed(one)(cell, i) for i in range(DRAWS))
        pd.DataFrame(rows).to_parquet(f"{OUT}/{cell}.parquet")
        print(cell, "done", round(time.time() - start), "s", flush=True)
