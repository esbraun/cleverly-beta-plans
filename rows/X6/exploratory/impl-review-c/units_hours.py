"""Engine fit in years vs the same data in days (and seconds): risks must not move, RMTL scales."""
import warnings

import numpy as np

from cleverly.survival import ContinuousSurvivalTMLE
from tests.unit.test_continuous_survival import _sample

frame = _sample()
out = {}
for unit in (1.0, 24.0 * 365, 1440.0 * 365):
    f = frame.assign(time=frame["time"] * unit)
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        fit = ContinuousSurvivalTMLE(
            [0.5 * unit, 1.0 * unit],
            restricted_horizons=(1.5 * unit,),
            cross_fit=False,
            random_state=0,
            causes={1: "relapse", 2: "death"},
            arms={"control": 0, "treated": 1},
            reference="control",
        ).fit(f, time="time", event="event", treatment="Z", baseline=["X3"])
    conv = [str(w.message)[:90] for w in caught if "walk" in str(w.message)]
    risks = np.array([e.psi for k, e in fit.items() if k.startswith("cif_regimen")])
    rmtl = fit.rmtl("treated", 1.5 * unit, "death").psi / unit
    out[unit] = (risks, rmtl)
    print(f"unit {unit:g}: steps {fit.record.steps} converged {fit.record.converged} "
          f"max std score/cutoff {max(fit.record.standardized_score) / fit.record.cutoff:.3g} {conv}")
base = out[1.0]
for unit, (r, m) in out.items():
    print(f"unit {unit:g}: max |risk - risk(years)| {np.max(np.abs(r - base[0])):.2e}, "
          f"|rmtl/unit - rmtl(years)| {abs(m - base[1]):.2e}")
