"""X29 step 7: the law-level design numbers of ctmle-oat-per-arm-strata-missing.

Conditions a, b, d, e, f and g are computed from the laws only (no estimator fit): 10^6 Monte
Carlo draws of W and S, and the Gauss-Hermite projections of
tests/studies/oat_per_arm_extension_laws.py.  Condition r is the noncentral-t pass probability
of the shipped bias rule at d = 0.10.  Condition s needs the outcome-wrong control's population
bias and standard deviation: two cross-fitted control fits (five folds, strata=S, X17's outcome
model without W1) at n = 200,000, read against the quadrature truth, as X17's
_x17_control_bias.py did.  No positive cell is fitted here.

Run from the cleverly-tmle root:
    PYTHONPATH=. .venv/bin/python ../cleverly-beta-plans/_x29_law_design.py \
        > ../cleverly-beta-plans/_x29_law_design.log
"""

from __future__ import annotations

import sys
import time
import warnings
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path.cwd()))

from tests.studies import oat_per_arm_extension_laws as laws  # noqa: E402
from tests.studies.canonical_ctmle_oat_per_arm_strata_missing import (  # noqa: E402
    PRIMARY_N,
    estimator,
    roles,
)
from tests.studies.ctmle_oat_per_arm_strata_missing_properties import (  # noqa: E402
    CONFIGURATION_BY_NAME,
    PROPERTY_REPLICATES,
)

DRAWS = 1_000_000
DRAW_SEED = 20261029
CONTROL_N = 200_000
CONTROL_SEEDS = (1, 2)


def conditions() -> None:
    start = time.time()
    for law in laws.DESIGN_LAWS:
        sample = laws.draw(law, DRAWS, DRAW_SEED)
        print(law.name, flush=True)
        if law.stratified:
            print("  a strata design gap per arm", laws.strata_design_gap(law, sample))
        if law.missing_outcome:
            print("  b missing design gap per arm", laws.missing_design_gap(law, sample))
            print("  b natural-course design gap", laws.natural_course_design_gap(law, sample))
        if law.missing_treatment:
            print("  b recording design gap per arm", laws.recording_design_gap(law, sample))
        ranges = laws.factor_ranges(law, sample)
        print("  d factor ranges", ranges, "inside", laws.factors_inside_bounds(ranges))
        distances = laws.learner_distances(law, sample)
        print("  e max learner distance", max(distances.values()))
        print("  f arm means inside", laws.arm_means_inside(law), laws.ARM_MEAN_RANGE)
        if law.stratified:
            print("  f stratum ate spacing", laws.stratum_ate_spacing(law))
        print("  truth", {k: round(v, 6) for k, v in law.truth().items()})
        print(f"  elapsed {time.time() - start:.0f} s", flush=True)
    share = min(laws.STRATA_COMPLETE.strata)
    print("g P(smallest stratum >= 400 at n = 2,250)",
          laws.smallest_stratum_probability(PRIMARY_N, share))
    for replicates in (500, 800):
        print(f"r pass probability at d = 0.10, R = {replicates}",
              laws.equivalence_pass_probability(replicates, laws.DESIGN_BIAS))


def control() -> None:
    configuration = CONFIGURATION_BY_NAME["strata_missing_outcome_wrong"]
    law = configuration.law
    truth = law.truth()["ate"]
    biases, sds = [], []
    for seed in CONTROL_SEEDS:
        frame, _ = law.sample(CONTROL_N, seed)
        start = time.time()
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            fit = (
                estimator(law, ("ate",), cross_fit=True, outcome="wrong")
                .fit(frame, **roles(law))
                .single()
            )
        estimate = fit["ate"]
        curve_sd = float(estimate.plugin_std_error) * np.sqrt(CONTROL_N)
        bias = float(estimate.psi) - truth
        biases.append(bias)
        sds.append(curve_sd / np.sqrt(configuration.n))
        print(f"s control seed {seed}: bias {bias:.5f}, curve sd {curve_sd:.4f}, "
              f"sd at n = {configuration.n}: {sds[-1]:.5f}, {time.time() - start:.0f} s",
              flush=True)
    bias = float(np.mean(biases))
    sd = float(np.mean(sds))
    d = abs(bias) / sd
    print(f"s CONTROL_BIAS {bias:.4f}, CONTROL_SD {sd:.4f}, standardized {d:.3f}")
    print(f"s discrimination pass probability at R = {PROPERTY_REPLICATES}",
          laws.discrimination_pass_probability(PROPERTY_REPLICATES, d))


if __name__ == "__main__":
    conditions()
    control()
