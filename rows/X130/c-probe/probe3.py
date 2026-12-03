"""Part C plan probe 3: timing of LTMLE with Part B's small Super Learner as outcome and
pseudo learner, n = 1000, law E (T = 2), and an in-sample random forest. Not study code."""
import sys, time, warnings
sys.path.insert(0, "/home/user/ctmle-main/src"); sys.path.insert(0, "/home/user/ctmle-main")
from sklearn.ensemble import RandomForestRegressor
from tests.studies._learner_assessment_dose_laws import super_learner
from tests.studies.refuter_calibration_longitudinal import COLUMNS, draw_end_of_study
from cleverly.longitudinal import LTMLE, SDR
from cleverly.learners import GLM
f = draw_end_of_study(1000, 3)
for name, make in {
    "ltmle_smallsl": lambda: LTMLE({"always": 1, "never": 0}, reference="never",
        outcome_learner=super_learner(1), pseudo_learner=super_learner(1), treatment_learner=GLM(),
        n_folds=5, q_bounds=(-12.0, 12.0), simultaneous=False, random_state=1),
    "sdr_smallsl": lambda: SDR({"always": 1, "never": 0}, reference="never",
        outcome_learner=super_learner(1), pseudo_learner=super_learner(1), treatment_learner=GLM(),
        n_folds=5, q_bounds=(-12.0, 12.0), simultaneous=False, random_state=1),
    "ltmle_insample_rf": lambda: LTMLE({"always": 1, "never": 0}, reference="never",
        outcome_learner=RandomForestRegressor(50, random_state=1),
        pseudo_learner=RandomForestRegressor(50, random_state=1), treatment_learner=GLM(),
        n_folds=1, q_bounds=(-12.0, 12.0), simultaneous=False, random_state=1),
}.items():
    t0 = time.perf_counter()
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        r = make().fit(f, **COLUMNS["end_of_study"])
    print(name, round(time.perf_counter() - t0, 2), "s", r)
