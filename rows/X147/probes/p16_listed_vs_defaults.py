"""C4/C5: every method available_methods() lists, previewed at its defaults with planned_fits (no fit runs).
A listed method that refuses at every setting contradicts the listing; one that refuses only at defaults is reported for reading."""
import warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
import cleverly as cv
from cleverly import CausalStudy, PointTreatment, LongitudinalTreatment, TimeToEvent, RegimeContrast, RegimeMean
from cleverly.datasets import make_longitudinal, make_point_survival, make_binary_outcome, make_missing_outcome_binary, make_multi_arm, make_shift_dose
from cleverly.interventions import Incremental, Shift
from cleverly.dose_response import DoseResponse
from cleverly.msm import MSM
b, _ = make_binary_outcome(n=400, seed=1)
pt = CausalStudy(b, design=PointTreatment(outcome="Y", treatment="A", adjustment=("W1","W2","W3")))
mo, _ = make_missing_outcome_binary(n=400, seed=1)
print("missing-outcome columns", list(mo.columns))
lf, _ = make_longitudinal(n=400, seed=11)
lt = CausalStudy(lf, design=LongitudinalTreatment(outcome="Y", treatment=("A1", "A2"), baseline=("W1", "W2"), time_varying=((), ("L2",)), censoring=("C1", "C2")))
sf, _ = make_point_survival(n=400, seed=4, n_times=4)
tte = CausalStudy(sf, design=TimeToEvent(time="time", event="event", treatment="A", baseline=("W1", "W2"), grid=(1, 2, 3, 4)))
cases = [(pt, e) for e in [cv.ATE(), cv.ATT(), cv.ATC(), cv.CounterfactualMean(), cv.RiskRatio(), cv.OddsRatio(), cv.PopulationAttributableRisk(), cv.PopulationAttributableFraction(), cv.IncrementalMean([Incremental(2.0)]), cv.IncrementalEffect([Incremental(2.0), Incremental(0.5)]), cv.LearnedRuleValue(), cv.RegimeMean({"all": 1})]]
cases += [(lt, e) for e in [RegimeContrast({"always": 1, "never": 0}, reference="never"), RegimeMean({"always": 1}), cv.IncrementalMean([Incremental(2.0)])]]
cases += [(tte, e) for e in [RegimeContrast({"arm1": 1, "arm0": 0}, reference="arm0", horizons=(2, 4)), RegimeMean({"arm1": 1}, horizons=(4,))]]
for study, est in cases:
    try:
        eff = study.identify(est)
        av = eff.available_methods()
    except Exception as e:
        print(f"{type(study.design).__name__:22s} {type(est).__name__:24s} identify: {type(e).__name__}: {str(e)[:150]}"); continue
    for m in av:
        if not m.available:
            continue
        for cf in (True, False):
            try:
                eff.planned_fits(m.name, cross_fit=cf)
                res = "ok"
            except Exception as e:
                res = f"{type(e).__name__}: {str(e)[:170]}"
            print(f"{type(study.design).__name__:22s} {type(est).__name__:24s} {m.name:20s} {'cf' if cf else 'in'} {res}")
print("--- defaults, no cross_fit argument")
for study, est in cases:
    try:
        eff = study.identify(est); av = eff.available_methods()
    except Exception:
        continue
    for m in av:
        if m.available:
            try:
                eff.planned_fits(m.name); res = "ok"
            except Exception as e:
                res = f"{type(e).__name__}: {str(e)[:120]}"
            if res != "ok":
                print(f"DEFAULT {type(study.design).__name__:22s} {type(est).__name__:24s} {m.name:20s} {res}")
