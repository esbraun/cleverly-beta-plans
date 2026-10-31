"""Throwaway-seed calibration pilot for X11 PR E2: ``learned-rule-strata``.

Each draw fits the declared learned-rule stratified fit (``_learned_rule_strata_law.measured``,
which runs the per-replicate truth harness with its rule-L4 check) and records, for each of the
four parameters (the learned-rule value in strata 0, 1, 2 and marginally), the estimate, the
reported SE, the per-replicate truth, the descriptive oracle SE, the untargeted fold plug-in,
and the SEs of the invalid-inference controls: the stratum curve without the fold-share
normalisation, and the marginal curve without its share term. It also records the fit's
treated share in each stratum and the share of the boundary stratum's rows on which the five
fold rules disagree.

Usage, from the cleverly-tmle worktree root with PYTHONPATH=.:src and one thread per library:

    python X11-E2-calibration-pilot.py OUT calibration DRAWS JOBS   # four settings, cells 0-3
    python X11-E2-calibration-pilot.py OUT necessity DRAWS JOBS     # drop_w1_learner, cell 4
    python X11-E2-calibration-pilot.py OUT binary DRAWS JOBS        # blip -0.6 + 1.5 W1, cells 5-6
    python X11-E2-calibration-pilot.py OUT binary3 DRAWS JOBS       # blip -1.2 + 3.0 W1, cells 7-8
    python X11-E2-calibration-pilot.py OUT necessity2 DRAWS JOBS    # label 20267401, cell 9

The calibration mode ran first with the four settings ``unweighted``, ``weighted``,
``binary_unweighted`` and ``binary_weighted`` of E1's law module (cells 0 to 3), the binary ones
at E1's blip 0.1 - 0.3 W1, through ``_fold_evaluated_strata_law.draw``; the bounded draws are
identical through ``_learned_rule_strata_law.draw``. Those binary settings under-covered, and
the ``binary`` mode's blip -0.6 + 1.5 W1 still under-covered the boundary stratum; the
declared binary settings are the ``binary3`` mode's blip -1.2 + 3.0 W1.

Sample and fold seeds are ``SeedSequence([LABEL, cell, draw]).generate_state(2)``; LABEL is read
by no declared stream.
"""

import sys
import time

import numpy as np
import pandas as pd
from joblib import Parallel, delayed

from cleverly.exceptions import DataError
from tests.studies import _fold_evaluated_strata_law as strata
from tests.studies import _learned_rule_strata_law as law

LABEL = 20266011  # no declared stream reads this label
N = 1000


#: The second necessity pilot's label (design review finding 3); no declared stream or earlier
#: pilot reads it.
NECESSITY_LABEL = 20267401


def seeds(cell: int, i: int) -> tuple[int, int]:
    label = NECESSITY_LABEL if cell == 9 else LABEL
    s, f = np.random.SeedSequence([label, cell, i]).generate_state(2)
    return int(s), int(f)


def one(setting: str, cell: int, i: int, necessity: bool) -> list[dict]:
    sample, fold = seeds(cell, i)
    frame = law.draw(setting, N, sample)
    start = time.perf_counter()
    learner = strata.drop_w1_learner() if necessity else None
    try:
        m = law.measured(frame, setting, fold, learner=learner)
    except DataError as exc:
        return [{"setting": setting, "i": i, "error": "DataError: " + str(exc)[:200]}]
    except Exception as exc:  # recorded, not hidden
        return [{"setting": setting, "i": i, "error": repr(exc)[:300]}]
    seconds = time.perf_counter() - start
    result = m.result
    boundary = law.boundary_stratum(setting)
    rules = np.asarray(result.nuisance.regimes.fold_rules, dtype=bool)
    rows_in = strata.stratum_values(result) == boundary
    split = rules[rows_in]
    disagree = float(np.mean(split.any(axis=1) & ~split.all(axis=1)))
    out = []
    for label in law.PARAMETER_LABELS:
        name = law.parameter(label)
        e = result.estimates[name]
        code = law.STRATUM_KEYS[label]
        out.append(
            {
                "setting": setting,
                "i": i,
                "label": label,
                "truth": m.truth.truths[name],
                "estimate": float(e.psi),
                "se": float(e.std_error),
                "oracle_se": m.truth.oracle_ses[name],
                "untargeted": law.untargeted(result, label),
                "unnormalised_se": np.nan if code is None else law.unnormalised_se(result, label),
                "share_dropped_se": law.share_dropped_se(result) if code is None else np.nan,
                "treated_share": np.nan if code is None else law.treated_share(result, code),
                "boundary_disagreement": disagree,
                "rows_checked": m.truth.rows_checked,
                "warnings": m.warnings,
                "seconds": seconds,
                "error": "",
            }
        )
    return out


def main() -> None:
    out, mode, draws, jobs = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
    if mode == "calibration":
        groups = {
            setting: [(setting, cell, i, False) for i in range(draws)]
            for cell, setting in enumerate(law.SETTINGS)
        }
    elif mode in ("binary", "binary3"):
        # The steeper binary blip (cells 5 and 6 at -0.6 + 1.5 W1, mode "binary", run while
        # the law module declared that blip; cells 7 and 8 at the declared -1.2 + 3.0 W1, mode
        # "binary3"), after the calibration mode's first binary settings (E1's blip
        # 0.1 - 0.3 W1, cells 2 and 3) under-covered.
        first = 5 if mode == "binary" else 7
        groups = {
            setting: [(setting, first + k, i, False) for i in range(draws)]
            for k, setting in enumerate(("binary_steep", "binary_steep_weighted"))
        }
    elif mode == "necessity":
        groups = {"necessity": [("unweighted", 4, i, True) for i in range(draws)]}
    elif mode == "necessity2":
        # Design review finding 3: more necessity draws under NECESSITY_LABEL, cell 9.
        groups = {"necessity2": [("unweighted", 9, i, True) for i in range(draws)]}
    else:
        raise SystemExit(f"unknown mode {mode}")
    for name, tasks in groups.items():
        start = time.perf_counter()
        rows = Parallel(n_jobs=jobs, batch_size=8)(delayed(one)(*task) for task in tasks)
        frame = pd.DataFrame([row for chunk in rows for row in chunk])
        frame.to_parquet(f"{out}/e2_{name}_{draws}.parquet")
        print(f"{name}: {len(tasks)} draws, {time.perf_counter() - start:.0f} s", flush=True)


if __name__ == "__main__":
    main()
