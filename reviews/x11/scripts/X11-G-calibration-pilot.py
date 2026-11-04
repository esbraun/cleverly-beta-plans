"""Throwaway-seed calibration pilot of ``learned-rule-contrast`` (X11 PR G, part (c)).

4,000 draws of each law (``non_exceptional``, ``misspecified_limit``) and of the
``targeting_necessity`` pair, at n = 2,000, from ``SeedSequence([LABEL, cell, draw])
.generate_state(2)`` (sample seed, fold seed). LABEL is read by no declared stream.

A law draw fits the declared estimator beside ``Static(1)`` and ``Static(0)`` (RM30's learners,
10 folds, pooled targeting) under both reports on one fold seed, refits the fold rules once
(rule L4 on every row), and records, for each report and each of the five parameters
(``ey_learned_rule``, ``ey_known_regime`` of each arm, ``ate_learned_rule`` against each arm):
estimate, SE, truth, oracle SE and the untargeted plug-in; for each contrast also the
correlation-one SE ``|se_L - se_K|`` and the independent SE ``sqrt(se_L^2 + se_K^2)``.
A necessity draw fits the fold-evaluated report with RM30's ``drop_w1_learner`` and records the
same columns. Errors are recorded, not hidden.

Run from the cleverly worktree with PYTHONPATH=src:. and one thread per library:

    python X11-G-calibration-pilot.py <out dir> [jobs]

Then summarise the rows:

    python X11-G-calibration-pilot.py <out dir> summary
"""

import sys
import time
import warnings

import numpy as np
import pandas as pd
from joblib import Parallel, delayed
from scipy.stats import beta

from tests.studies import _learned_rule_contrast_law as law

base = law.base

OUT = sys.argv[1]
LABEL = 20267701  # no declared stream reads this label
DRAWS = 4_000
N = 2_000
CELLS = ("non_exceptional", "misspecified_limit", "targeting_necessity")
CRITICAL = base.CRITICAL


def one(cell: str, i: int) -> dict:
    k = CELLS.index(cell)
    s, f = np.random.SeedSequence([LABEL, k, i]).generate_state(2)
    scenario = "non_exceptional" if cell == "targeting_necessity" else cell
    frame = base.draw(scenario, N, int(s))
    row: dict = {"cell": cell, "i": i, "error": ""}
    learner = base.drop_w1_learner() if cell == "targeting_necessity" else base.outcome_learner()
    reports = ("fold_evaluated",) if cell == "targeting_necessity" else tuple(law.REPORTS)
    start = time.perf_counter()
    try:
        with warnings.catch_warnings(record=True) as other:
            warnings.simplefilter("always")
            fitted = law.measured(frame, scenario, learner, int(f), reports)
    except Exception as exc:  # recorded, not hidden
        row["error"] = repr(exc)
        return row
    row["seconds"] = time.perf_counter() - start
    row["solver"] = fitted.solver_warnings
    row["rows_checked"] = fitted.refit.rows_checked
    row["other_warnings"] = "|".join(sorted({w.category.__name__ for w in other}))
    for report, result in fitted.results.items():
        truths = law.truths(result, fitted.refit, scenario)
        for tag, name in law.TAGS.items():
            estimate = result.estimates[name]
            key = f"{report}_{tag}"
            row[f"{key}_estimate"] = float(estimate.psi)
            row[f"{key}_se"] = float(estimate.std_error)
            row[f"{key}_truth"], row[f"{key}_oracle"] = truths[tag]
            row[f"{key}_untargeted"] = law.untargeted(result, tag)
            if tag in law.CONTRAST_TAGS:
                row[f"{key}_corr1_se"] = law.correlation_one_se(result, tag)
                row[f"{key}_indep_se"] = law.independent_se(result, tag)
    return row


def _cp(hits: int, total: int, level: float = 0.99) -> tuple[float, float]:
    a = (1 - level) / 2
    low = 0.0 if hits == 0 else beta.ppf(a, hits, total - hits + 1)
    high = 1.0 if hits == total else beta.ppf(1 - a, hits + 1, total - hits)
    return float(low), float(high)


def _read(rows: pd.DataFrame, key: str, se_column: str = "se", estimate: str = "estimate"):
    est = rows[f"{key}_{estimate}"].to_numpy(float)
    se = rows[f"{key}_{se_column}"].to_numpy(float)
    truth = rows[f"{key}_truth"].to_numpy(float)
    error = est - truth
    covered = np.abs(error) <= CRITICAL * se
    sd = float(np.std(error, ddof=1))
    return {
        "se_ratio": float(np.mean(se) / sd),
        "coverage": float(np.mean(covered)),
        "coverage_ci": _cp(int(covered.sum()), covered.size),
        "std_bias": float(np.mean(error) / sd),
        "oracle_over_sd": float(np.mean(rows[f"{key}_oracle"]) / sd),
        "truth_sd": float(np.std(truth, ddof=1)),
    }


def summary() -> None:
    for cell in CELLS:
        rows = pd.read_parquet(f"{OUT}/{cell}.parquet")
        bad = rows["error"].astype(bool)
        print(f"\n== {cell}: {len(rows)} draws, {int(bad.sum())} errors, "
              f"solver warnings {int(rows['solver'].sum())}, "
              f"rows checked all {bool((rows['rows_checked'] == N).all())}, "
              f"mean seconds {rows['seconds'].mean():.3f}, "
              f"other warnings {sorted(set(rows['other_warnings']) - {''})}")
        rows = rows.loc[~bad]
        reports = ("fold_evaluated",) if cell == "targeting_necessity" else tuple(law.REPORTS)
        for report in reports:
            for tag in law.TAGS:
                key = f"{report}_{tag}"
                r = _read(rows, key)
                u = _read(rows, key, estimate="untargeted")
                print(f"{key:28s} ratio {r['se_ratio']:.4f} cov {r['coverage']:.4f} "
                      f"[{r['coverage_ci'][0]:.4f}, {r['coverage_ci'][1]:.4f}] "
                      f"bias {r['std_bias']:+.4f} oracle/sd {r['oracle_over_sd']:.3f} "
                      f"truth sd {r['truth_sd']:.5f} | untargeted bias(own sd) "
                      f"{u['std_bias']:+.3f}")
                if tag in law.CONTRAST_TAGS:
                    for kind in ("corr1_se", "indep_se"):
                        c = _read(rows, key, se_column=kind)
                        print(f"   {kind:9s} ratio {c['se_ratio']:.4f} cov {c['coverage']:.4f} "
                              f"[{c['coverage_ci'][0]:.4f}, {c['coverage_ci'][1]:.4f}]")
                for factor in (0.8, 0.6):
                    est = rows[f"{key}_estimate"].to_numpy(float)
                    se = rows[f"{key}_se"].to_numpy(float) * factor
                    truth = rows[f"{key}_truth"].to_numpy(float)
                    covered = np.abs(est - truth) <= CRITICAL * se
                    print(f"   shrunken x{factor}: cov {covered.mean():.4f} "
                          f"ratio {np.mean(se) / np.std(est - truth, ddof=1):.4f}")
        if cell == "targeting_necessity":
            key = "fold_evaluated_contrast_0"
            targeted = (rows[f"{key}_estimate"] - rows[f"{key}_truth"]).to_numpy(float)
            untargeted = (rows[f"{key}_untargeted"] - rows[f"{key}_truth"]).to_numpy(float)
            print(f"displacement contrast_0 {np.mean(untargeted - targeted) / np.std(targeted, ddof=1):.4f}")
            c1 = rows["fold_evaluated_contrast_1_estimate"].to_numpy(float)
            print(f"contrast_1 exactly 0 in {np.mean(np.abs(c1) < 1e-12):.4f} of draws; "
                  f"truth 0 in {np.mean(np.abs(rows['fold_evaluated_contrast_1_truth']) < 1e-12):.4f}")
        else:
            gap = (rows["fold_evaluated_contrast_1_estimate"]
                   - rows["stacked_contrast_1_estimate"]).abs().max()
            print(f"max |FE - stacked| contrast_1 point {gap:.2e}")


if __name__ == "__main__" and sys.argv[2:] == ["summary"]:
    summary()
elif __name__ == "__main__":
    jobs = int(sys.argv[2]) if len(sys.argv) > 2 else 2
    for cell in CELLS:
        start = time.time()
        rows = Parallel(n_jobs=jobs, batch_size=16)(delayed(one)(cell, i) for i in range(DRAWS))
        pd.DataFrame(rows).to_parquet(f"{OUT}/{cell}.parquet")
        print(cell, "done", round(time.time() - start), "s", flush=True)
