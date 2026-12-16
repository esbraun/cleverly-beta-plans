"""X143 part 1: calibration tables of the longitudinal, survival-panel and continuous-time
replays, written as JSON, for a byte comparison between the baseline 4e57880a and the candidate.

Usage (from a cleverly-tmle checkout at either commit): python calibration_compare.py OUT.json
Each fit uses the fixtures of the commit's own tests, which are unchanged between the two.
"""
import json, sys, warnings

import numpy as np
import pandas as pd

sys.path.insert(0, ".")
from cleverly.sensitivity import ConfounderStrengthGrid, simulated_confounding  # noqa: E402

GRID = ConfounderStrengthGrid((0.0,), (0.0,))


def rows(surface):
    return [[r.covariate, r.role, r.component, r.family,
             None if np.isnan(r.strength) else repr(float(r.strength)), r.method]
            for r in surface.calibrations]


out = {}
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    from tests.unit import test_simulated_confounding_longitudinal as lg

    fitted = lg._ltmle().fit(lg._panel(), **lg.COLUMNS)
    out["longitudinal"] = rows(simulated_confounding(
        fitted, lg.CONTRAST, grid=GRID, benchmark_covariates=("W1", "W2"), random_state=1))

    from tests.unit import test_simulated_confounding_survival as sv

    frame, columns = sv._panel(800, 4)
    result = sv._hazard_ltmle().fit(frame, **columns)
    out["survival_panel"] = rows(simulated_confounding(
        result, "risk_regimen[a1 @ t=3]", grid=GRID, benchmark_covariates=("W1", "W2")))

    from tests.unit import test_simulated_confounding_continuous as ct

    law = ct._constant_law(2000, 21, censored=True)
    noise = np.random.default_rng(31).normal(size=law["time"].size)
    data = pd.DataFrame({"time": law["time"], "event": law["cause_index"] + 1, "A": law["a"],
                         "W": law["w"], "N": noise})
    fit = ct.ContinuousSurvivalTMLE([1.0], cross_fit=False,
                                    hazard_library=[ct.CoxHazard("main")],
                                    censoring_library=[ct.CoxHazard("main")], random_state=0,
                                    ).fit(data, time="time", event="event", treatment="A",
                                          baseline=["W", "N"])
    name = next(iter(fit.estimates))
    out["continuous_time"] = rows(simulated_confounding(
        fit, name, grid=GRID, benchmark_covariates=("W", "N"), random_state=0))

json.dump(out, open(sys.argv[1], "w"), indent=1)
print({k: len(v) for k, v in out.items()})
