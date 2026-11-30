"""Check that onestep.py's study arm reproduces the calibration pilot's own fits on its seeds."""
import json, warnings
import numpy as np
from tests.studies import _mediation_static_law as law, mediation_static as study, mediation_static_pilot as pilot
from cleverly.estimators.mediation import MediationTMLE
warnings.simplefilter("ignore")
SP = "/tmp/claude-0/-home-user/4a7edf3f-3d3c-5cc4-85ed-186e0aa72b03/scratchpad"
cal = {r["replicate"]: r for r in map(json.loads, open(f"{SP}/x5cal/raw0/calpilot_0_of_1.jsonl")) if r.get("mode") == "calpilot" and r["law"] == "S"}
m = law.LAWS["S"]
for rep in sorted(cal)[:4]:
    sample, fit = pilot.seeds(study.STREAMS["calibration_pilot"], "S", "truth", rep)
    data = law.mediation_data(m, m.draw(law.N, sample))
    res = MediationTMLE(functional="interventional", n_folds=law.N_FOLDS, g_bounds=law.BOUND, q_bounds=None,
                        random_state=fit, **law.learners(m, "truth")).fit(data)
    mine = pilot._readings(res, "S", "truth")["iie"]; theirs = cal[rep]["fits"]["truth"]["readings"]["iie"]
    print(rep, np.round(mine, 8), np.round(theirs, 8))
