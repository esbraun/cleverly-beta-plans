"""Throwaway-seed calibration pilot for X11 PR E1 (X28): ``fold-evaluated-strata``.

Each draw fits the declared fold-evaluated stratified fit (``_fold_evaluated_strata_law.measured``)
and records, for every one of the 12 parameters (ate, ey[0], ey[1], each in strata 0, 1, 2 and
marginal), the estimate, the reported SE, the untargeted fold plug-in, and the SE of the two
invalid-inference controls: the stratum curve without the fold share normalisation, and the
marginal curve without its share term.

Usage, from the cleverly-tmle root with PYTHONPATH=.:src and one thread per numerical library:

    python X11-E1-calibration-pilot.py OUT calibration DRAWS     # both settings, cells 0 and 1
    python X11-E1-calibration-pilot.py OUT necessity DRAWS       # drop_w1_learner, cell 2
    python X11-E1-calibration-pilot.py OUT stacked DRAWS         # cv_evaluation=False gap, cell 3
    python X11-E1-calibration-pilot.py OUT empty DRAWS           # empty-cell rate, no fit, cells 10+
    python X11-E1-calibration-pilot.py OUT binary DRAWS          # both binary settings, BINARY_LABEL
    python X11-E1-calibration-pilot.py OUT paired DRAWS          # binary_weighted, stacked beside, cell 2

Sample and fold seeds are ``SeedSequence([LABEL, cell, draw]).generate_state(2)``; LABEL is read
by no declared stream. The ``binary`` mode (added after the study design review, finding 2) fits
the declared binary settings ``binary_unweighted`` (cell 0) and ``binary_weighted`` (cell 1)
under the separate throwaway label BINARY_LABEL, which no declared stream and no earlier pilot
reads, and writes the same columns as the calibration mode plus the smallest stratum-arm count
of the rarer outcome value.
"""

import sys
import time
import warnings

import numpy as np
import pandas as pd
from joblib import Parallel, delayed

from cleverly.estimators import TMLE
from cleverly.exceptions import DataError
from cleverly.learners.crossfit import make_folds
from tests.studies import _fold_evaluated_strata_law as law
from tests.studies import _learned_rule_law as base

LABEL = 20264099  # no declared stream reads this label
# The binary pilot's label; no declared stream or earlier pilot reads it. The first binary pilot
# (label 20264907) ran the binary settings at the bounded law's blip 0.1 + 1.5 W1; after the
# coordinator's revision the binary settings use the blip 0.1 - 0.3 W1, piloted under 20265013.
BINARY_LABEL = 20265013
N = 1000
OUT, MODE, DRAWS = sys.argv[1], sys.argv[2], int(sys.argv[3])


def seeds(cell: int, i: int, label: int = LABEL) -> tuple[int, int]:
    s, f = np.random.SeedSequence([label, cell, i]).generate_state(2)
    return int(s), int(f)


BINARY = ("binary_unweighted", "binary_weighted")


def calibration(setting: str, i: int) -> list[dict]:
    if setting in BINARY:
        sample, fold = seeds(BINARY.index(setting), i, BINARY_LABEL)
    else:
        sample, fold = seeds(law.SETTINGS.index(setting), i)
    frame = law.draw(setting, N, sample)
    start = time.perf_counter()
    try:
        m = law.measured(frame, setting, fold)
    except DataError as exc:
        return [{"setting": setting, "i": i, "error": "DataError: " + str(exc)[:200]}]
    except Exception as exc:  # recorded, not hidden
        return [{"setting": setting, "i": i, "error": repr(exc)[:300]}]
    seconds = time.perf_counter() - start
    truth = law.truths(setting)
    rows = []
    for label in law.PARAMETER_LABELS:
        name = law.parameter(label)
        e = m.result.estimates[name]
        marginal = label.endswith("_all")
        rows.append(
            {
                "setting": setting, "i": i, "label": label, "truth": truth[name],
                "estimate": float(e.psi), "se": float(e.std_error),
                "untargeted": law.untargeted(m.result, label),
                "unnormalised_se": np.nan if marginal else law.unnormalised_se(m.result, label),
                "share_dropped_se": law.share_dropped_se(m.result, label) if marginal else np.nan,
                "events": law.stratum_arm_events(frame, label) if setting in BINARY else np.nan,
                "warn": m.warnings, "seconds": seconds, "error": "",
            }
        )
    return rows


def necessity(i: int) -> list[dict]:
    sample, fold = seeds(2, i)
    frame = law.draw("unweighted", N, sample)
    try:
        m = law.measured(frame, "unweighted", fold, learner=law.drop_w1_learner())
    except Exception as exc:  # recorded, not hidden
        return [{"i": i, "error": repr(exc)[:300]}]
    truth = law.truths("unweighted")
    return [
        {
            "i": i, "label": label, "truth": truth[law.parameter(label)],
            "estimate": float(m.result.estimates[law.parameter(label)].psi),
            "se": float(m.result.estimates[law.parameter(label)].std_error),
            "untargeted": law.untargeted(m.result, label), "warn": m.warnings, "error": "",
        }
        for label in law.PARAMETER_LABELS
    ]


def stacked(i: int) -> list[dict]:
    """The stacked stratified report (cv_evaluation=False) beside the fold-evaluated one."""
    sample, fold = seeds(3, i)
    frame = law.draw("unweighted", N, sample)
    folded = law.fit(frame, "unweighted", fold)
    est = TMLE(outcome_learner=law.outcome_learner(), treatment_learner=base.treatment_learner(),
               cross_fit=True, n_folds=law.N_FOLDS, cv_evaluation=False, g_bounds="auto",
               q_bounds=law.OUTCOME_BOUNDS,
               estimands=("ate", "ey"), simultaneous=False, random_state=fold)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        stack = est.fit(frame, outcome="Y", treatment="A", covariates=list(law.COVARIATES),
                        strata=["S"]).single()
    return [
        {"i": i, "label": label, "fold_evaluated": float(folded.estimates[law.parameter(label)].psi),
         "stacked": float(stack.estimates[law.parameter(label)].psi),
         "fold_se": float(folded.estimates[law.parameter(label)].std_error),
         "stacked_se": float(stack.estimates[law.parameter(label)].std_error)}
        for label in law.PARAMETER_LABELS
    ]


def binary_paired(i: int) -> list[dict]:
    """``binary_weighted``: the declared fit and the stacked fit on the same sample and folds."""
    sample, fold = seeds(2, i, BINARY_LABEL)
    frame = law.draw("binary_weighted", N, sample)
    try:
        fitted = law.paired(frame, "binary_weighted", fold)
    except Exception as exc:  # recorded, not hidden
        return [{"i": i, "error": repr(exc)[:300]}]
    truth = law.truths("binary_weighted")
    return [
        {
            "i": i, "label": label, "truth": truth[law.parameter(label)],
            "estimate": float(fitted.declared.result.estimates[law.parameter(label)].psi),
            "se": float(fitted.declared.result.estimates[law.parameter(label)].std_error),
            "stacked": float(fitted.stacked.result.estimates[law.parameter(label)].psi),
            "stacked_se": float(fitted.stacked.result.estimates[law.parameter(label)].std_error),
            "events": law.stratum_arm_events(frame, label), "error": "",
        }
        for label in law.PARAMETER_LABELS
    ]


def empty(n: int, folds: int, setting: str, start: int, stop: int) -> tuple[int, int]:
    cell = 10 + 4 * [500, 1000, 2000].index(n) + 2 * [5, 10].index(folds) + law.SETTINGS.index(setting)
    hits = 0
    for i in range(start, stop):
        sample, fold = seeds(cell, i)
        frame = law.draw(setting, n, sample)
        hits += law.empty_cell(frame, setting, make_folds(n, folds, random_state=fold))
    return hits, stop - start


if MODE in ("calibration", "binary"):
    for setting in (BINARY if MODE == "binary" else ("unweighted", "weighted")):
        t = time.time()
        rows = Parallel(n_jobs=4, batch_size=8)(delayed(calibration)(setting, i) for i in range(DRAWS))
        pd.DataFrame([r for rs in rows for r in rs]).to_parquet(f"{OUT}/{setting}.parquet")
        print(setting, DRAWS, "draws", round(time.time() - t), "s", flush=True)
elif MODE == "paired":
    rows = Parallel(n_jobs=4, batch_size=8)(delayed(binary_paired)(i) for i in range(DRAWS))
    pd.DataFrame([r for rs in rows for r in rs]).to_parquet(f"{OUT}/binary_weighted_paired.parquet")
elif MODE == "necessity":
    rows = Parallel(n_jobs=4, batch_size=8)(delayed(necessity)(i) for i in range(DRAWS))
    pd.DataFrame([r for rs in rows for r in rs]).to_parquet(f"{OUT}/necessity.parquet")
elif MODE == "stacked":
    rows = Parallel(n_jobs=4, batch_size=8)(delayed(stacked)(i) for i in range(DRAWS))
    pd.DataFrame([r for rs in rows for r in rs]).to_parquet(f"{OUT}/stacked.parquet")
elif MODE == "empty":
    out = []
    for n in (500, 1000, 2000):
        for folds in (5, 10):
            for setting in ("unweighted", "weighted"):
                chunks = np.linspace(0, DRAWS, 41).astype(int)
                parts = Parallel(n_jobs=4)(
                    delayed(empty)(n, folds, setting, a, b) for a, b in zip(chunks[:-1], chunks[1:])
                )
                hits = sum(h for h, _ in parts)
                out.append({"n": n, "V": folds, "setting": setting, "draws": DRAWS, "empty": hits})
                print(out[-1], flush=True)
    pd.DataFrame(out).to_csv(f"{OUT}/empty.csv", index=False)
