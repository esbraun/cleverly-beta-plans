"""Fix-18 Stages 1b, 2 and 3: the scale contrast on two nuisance swaps, LTMLE.

usage (from cleverly-tmle, PYTHONPATH=.):
    python run.py ARM LANE LANES R OUT.jsonl      ARM is stage1b or stage2
    python run.py check [ARM ...]                  one-draw pre-run checks and timing

stage3:  the stage2 fit at n = 8,000 (the rate check of plan.md Stage 3).

stage1b: the registered outcome learners (QuasiBinomialGLM, LinearRegression) with
         OracleLogOdds("scale at 2"), the correctly specified classifier, ratio="classifier".
stage2:  the default classifier stack (ratio=None, no treatment learner) with CorrectOutcome and
         RichPseudo, the correctly specified outcome regressions.
Both fit the plans {natural, scale at 2} with the registered folds, bounds and walk. Per draw the
line holds the estimate, SE, the fitted contrast curve's variance, and P_n D0 and the row variance
of the exact contrast EIF on the same frame. Resumes: replicates already in OUT are skipped."""
import json
import os
import sys
import time
import warnings

import numpy as np

from cleverly.longitudinal import LTMLE
from tests.studies.fractional_glm import QuasiBinomialGLM
from sklearn.linear_model import LinearRegression
from tests.studies import longitudinal_mtp_common as c
from tests.studies import mtp_density_tails_fits as f
from tests.studies import canonical_longitudinal_mtp as lstudy

N = 2_000
PLANS = ("natural", "scale at 2")
CONTRAST = "ate_regimen[scale at 2 vs natural]"
#: Fix-18's own seed root. Seeds come from SeedSequence([ROOT, arm code, replicate]), a stream
#: disjoint by construction from the registered studies' integer seeds and stream_seed hashes.
ROOT = 2026112618
ARMS = {"check": 0, "stage1b": 1, "stage2": 2, "stage3": 3}
#: Rows per draw by arm: Stage 3 is the Stage 2 fit at n = 8,000 (the rate check).
SIZES = {"stage1b": 2_000, "stage2": 2_000, "stage3": 8_000}


def seed(arm, rep):
    return int(np.random.SeedSequence([ROOT, ARMS[arm], rep]).generate_state(1)[0])


def regimens():
    every = c.continuous_regimens()
    return {k: every[k] for k in PLANS}


def estimator(arm):
    if arm == "stage1b":
        outcome, pseudo, treatment, ratio = QuasiBinomialGLM(), LinearRegression(), c.OracleLogOdds("scale at 2"), "classifier"
    elif arm in ("stage2", "stage3"):
        outcome, pseudo, treatment, ratio = c.CorrectOutcome(), c.RichPseudo(), None, None
    else:
        raise SystemExit(f"unknown arm {arm}")
    return LTMLE(
        regimens(), reference="natural", outcome_learner=outcome, pseudo_learner=pseudo,
        treatment_learner=treatment, n_folds=f.LONGITUDINAL_FOLDS,
        learner_folds=lstudy.LEARNER_FOLDS, g_bounds=lstudy.G_BOUNDS, ratio=ratio,
        simultaneous=False, random_state=0, max_iter=f.MAX_ITER, tol=f.TOL,
    )


def fit(arm, frame):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        result = estimator(arm).fit(frame, **f.LONGITUDINAL_COLUMNS)
    route = result.config.ratio_route
    if route is None or route.route != "classifier":
        raise RuntimeError(f"{arm}: ratio route resolved to {route!r}")
    return result


def record(arm, rep, frame, result, seconds):
    est = result[CONTRAST]
    curve = np.asarray(result.influence_curves[CONTRAST], dtype=float)
    d0 = c.continuous_eif("scale at 2", frame) - c.continuous_eif("natural", frame)
    return dict(arm=arm, replicate=rep, n=len(frame), estimate=float(est.psi),
                se=float(est.std_error), truth=float(c.continuous_truth("scale at 2") - c.continuous_truth("natural")),
                curve_var=float(curve.var(ddof=1)), pn_d0=float(d0.mean()), var_d0=float(d0.var(ddof=1)),
                seconds=seconds)


def check(arms=("stage1b", "stage2")):
    for arm in arms:
        n = SIZES[arm]
        frame = c.sample_continuous(n, seed("check", 0 if n == N else n))
        t = time.process_time(); w = time.time()
        result = fit(arm, frame)
        row = record(arm, -1, frame, result, time.time() - w)
        row["cpu_seconds"] = time.process_time() - t
        row["se2_over_curve_var_n"] = row["se"] ** 2 / (row["curve_var"] / n)
        print(json.dumps(row))


def main():
    if sys.argv[1] == "check":
        return check(tuple(sys.argv[2:]) or ("stage1b", "stage2"))
    arm, lane, lanes, R, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
    done = set()
    if os.path.exists(out):
        done = {json.loads(line)["replicate"] for line in open(out) if line.strip()}
    with open(out, "a") as fh:
        for rep in range(lane, R, lanes):
            if rep in done:
                continue
            frame = c.sample_continuous(SIZES[arm], seed(arm, rep))
            w = time.time()
            result = fit(arm, frame)
            fh.write(json.dumps(record(arm, rep, frame, result, time.time() - w)) + "\n")
            fh.flush()


if __name__ == "__main__":
    main()
