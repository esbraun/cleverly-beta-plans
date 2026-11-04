"""Throwaway-seed calibration pilot of ``learned-rule-optimal-value`` (X11 PR I, part (f)).

Draws from ``SeedSequence([LABEL, cell, draw]).generate_state(2)`` (sample seed, fold seed).
LABEL 20269193 is no registered record or resampling seed, and the run refuses a sample seed that
a declared run of any X11 study draws.

Each draw fits the declared estimator of ``ey_optimal_rule`` (``TMLE(learned_rule=LearnedRule(),
estimands=["ey_optimal_rule"], n_folds=10, cv_evaluation=True, targeting_scheme="pooled",
g_bounds="auto")``) with the cell's outcome learner, runs the harness of
``tests/studies/_learned_rule_optimal_law.py`` (rule L4 on every validation row, the fold rules'
values by quadrature), and records the estimate, SE, the fixed truth Psi_d0, the data-adaptive
rule value, the regret, the oracle SE, the fold-rule disagreement, the realized treated share and
the solver warnings:

``known``        non_exceptional, known g, n = 2,000 (primary and interval_calibration), 4,000
``wrong_limit``  wrong_limit (c = 3), known g, n = 2,500 (the must-fail target control), 4,000
``estimated``    non_exceptional, estimated g, n = 2,000 (reporting), 1,000
``partial``      partially_exceptional, known g, hinge learner, n = 2,000 (reporting), 1,000

Errors are recorded, not hidden. Run from the cleverly worktree with PYTHONPATH=src:. and one
thread per library:

    python X11-I-calibration-pilot.py <out dir> [jobs [label [cell,cell,...]]]

Then summarise the rows:

    python X11-I-calibration-pilot.py <out dir> summary

The second pilot (the probe of the ``known`` cell, label 20269211, declared before it ran: the
declared count is the larger of the declared rule's counts on the first pilot and on the pooled
8,000 draws) ran as ``python X11-I-calibration-pilot.py <probe dir> 4 20269211 known``. A label
other than the default keeps the cell's index ``k`` in the seed sequence.
"""

import sys
import time
import warnings

import numpy as np
import pandas as pd
from joblib import Parallel, delayed
from scipy.stats import beta

from tests.studies import _learned_rule_optimal_law as law

OUT = sys.argv[1]
LABEL = 20269193  # no registered record or resampling seed, and no declared stream reads it
if len(sys.argv) > 3 and sys.argv[2] != "summary":
    LABEL = int(sys.argv[3])
CRITICAL = law.base.CRITICAL
#: cell -> (law, known g, n, draws)
CELLS = {
    "known": ("non_exceptional", True, 2_000, 4_000),
    "wrong_limit": ("wrong_limit", True, 2_500, 4_000),
    "estimated": ("non_exceptional", False, 2_000, 1_000),
    "partial": ("partially_exceptional", True, 2_000, 1_000),
}
BOUND = float(np.sqrt(law.law_limit("non_exceptional")["variance"]))


_ORDER = tuple(CELLS)


def seeds(cell: str, i: int) -> tuple[int, int]:
    k = _ORDER.index(cell)
    s, f = np.random.SeedSequence([LABEL, k, i]).generate_state(2)
    return int(s), int(f)


def one(cell: str, i: int) -> dict:
    name, known_g, n, _ = CELLS[cell]
    s, f = seeds(cell, i)
    frame = law.draw(name, n, s)
    row: dict = {"cell": cell, "i": i, "error": ""}
    start = time.perf_counter()
    try:
        with warnings.catch_warnings(record=True) as other:
            warnings.simplefilter("always")
            fitted = law.measured(frame, name, law.LEARNERS[name](), f, known_g=known_g)
    except Exception as exc:  # recorded, not hidden
        row["error"] = repr(exc)
        return row
    row["seconds"] = time.perf_counter() - start
    estimate = fitted.result.estimates[law.ESTIMAND]
    row.update(
        estimate=float(estimate.psi),
        se=float(estimate.std_error),
        truth=law.law_limit(name)["truth"],
        treated=float(np.mean(law.base.rule_of(fitted.result))),
        other_warnings="|".join(sorted({w.category.__name__ for w in other})),
        **law.harness_columns(fitted, name),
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


def _line(label: str, r: dict) -> str:
    return (
        f"{label}: ratio {r['se_ratio']:.4f} cov {r['coverage']:.4f} "
        f"[{r['coverage_ci'][0]:.4f}, {r['coverage_ci'][1]:.4f}] std bias {r['std_bias']:+.4f}"
    )


def summary() -> None:
    import os

    for cell, (name, _, n, _) in CELLS.items():
        if not os.path.exists(f"{OUT}/{cell}.parquet"):
            continue
        rows = pd.read_parquet(f"{OUT}/{cell}.parquet")
        bad = rows["error"].astype(bool)
        print(
            f"\n== {cell} ({name}, n = {n}): {len(rows)} draws, {int(bad.sum())} errors, "
            f"solver warnings {int(rows['solver_warnings'].sum())} in "
            f"{int((rows['solver_warnings'] > 0).sum())} draws, "
            f"rows checked all {bool((rows['rule_rows_checked'] == n).all())}, "
            f"mean seconds {rows['seconds'].mean():.3f}, "
            f"other warnings {sorted(set(rows['other_warnings']) - {''})}"
        )
        if bad.any():
            print(rows.loc[bad, "error"].value_counts().head())
        rows = rows.loc[~bad]
        se = rows["se"].to_numpy(float)
        fixed = (rows["estimate"] - rows["truth"]).to_numpy(float)
        adaptive = (rows["estimate"] - rows["rule_value"]).to_numpy(float)
        print(_line("against Psi_d0      ", _read(fixed, se)))
        print(_line("against psi~0n      ", _read(adaptive, se)))
        for factor in (0.8,):
            print(_line(f"  shrunken x{factor}     ", _read(fixed, factor * se)))
        noise = np.random.default_rng(1).standard_normal(fixed.size) * BOUND / np.sqrt(n)
        print(_line(f"  noise ({BOUND:.6f})", _read(fixed + noise, se)))
        regret = rows["regret"].to_numpy(float)
        sd = float(np.std(rows["estimate"], ddof=1))
        print(
            f"  regret mean {regret.mean():.6f} (in estimate SDs {regret.mean() / sd:.4f}) "
            f"q95 {np.quantile(regret, 0.95):.6f} max {regret.max():.6f} min {regret.min():.2e}"
        )
        print(
            f"  oracle/sd {rows['oracle_se'].mean() / np.std(fixed, ddof=1):.4f}, "
            f"truth {rows['truth'].iloc[0]:.6f}, rule value mean {rows['rule_value'].mean():.6f}"
        )
        d = rows["rule_disagreement"].to_numpy(float)
        print(
            f"  rule_disagreement mean {d.mean():.4f} min {d.min():.4f} q05 "
            f"{np.quantile(d, 0.05):.4f} q95 {np.quantile(d, 0.95):.4f} max {d.max():.4f}; "
            f"treated mean {rows['treated'].mean():.4f} max {rows['treated'].max():.4f}"
        )


if __name__ == "__main__" and len(sys.argv) > 2 and sys.argv[2] == "summary":
    summary()
elif __name__ == "__main__":
    from tests.canonical.learned_rule_run import declared_sample_seeds

    if len(sys.argv) > 4:
        CELLS = {cell: CELLS[cell] for cell in sys.argv[4].split(",")}
    declared = declared_sample_seeds()
    drawn = {seeds(cell, i)[0] for cell, spec in CELLS.items() for i in range(spec[3])}
    if drawn & declared:
        raise SystemExit(f"refused: the pilot draws declared sample seeds {sorted(drawn & declared)}")
    jobs = int(sys.argv[2]) if len(sys.argv) > 2 else 2
    for cell, spec in CELLS.items():
        start = time.time()
        rows = Parallel(n_jobs=jobs, batch_size=16)(delayed(one)(cell, i) for i in range(spec[3]))
        pd.DataFrame(rows).to_parquet(f"{OUT}/{cell}.parquet")
        print(cell, "done", round(time.time() - start), "s", flush=True)
