"""Design pilot of the rule labels of parametric-gformula (rule_g2, rule_g5).

Samples on the study's ``design_pilot`` stream keyed by fit set and replicate; the estimator's
random_state on the ``design_pilot_simulation`` stream.  No published cell reads either.
Run from the repo root:  PYTHONPATH=src:. python rule_pilot.py [replicates]
"""
import json, sys, time, warnings
import numpy as np
from joblib import Parallel, delayed

R = int(sys.argv[1]) if len(sys.argv) > 1 else 1200


def one(fit_set, law, r):
    warnings.simplefilter("ignore")
    from tests.studies import canonical_parametric_gformula as s
    from tests.studies.evidence.seeds import stream_seed
    frame = s.law_of(law).sample(s.CALIBRATION_N, stream_seed(s.STUDY, "design_pilot", fit_set, r))
    seed = s.simulation_seed(stream_seed(s.STUDY, "design_pilot_simulation", fit_set, r))
    res = s.fit("nice", law, frame, seed=seed, rule_fit=True)
    e = res["ey_regimen[rule]"]
    return float(e.psi), float(e.std_error)


out = {}
from tests.studies import canonical_parametric_gformula as s
LAWS = [x for x in (("rule_g2", "G2"), ("rule_g5", "G5")) if len(sys.argv) < 3 or x[0] == sys.argv[2]]
for fit_set, law in LAWS:
    truth = s.truths(law)["ey_regimen[rule]"]
    t0 = time.time()
    rows = np.array(Parallel(n_jobs=4)(delayed(one)(fit_set, law, r) for r in range(R)))
    wall = time.time() - t0
    psi, se = rows[:, 0], rows[:, 1]
    sd = psi.std(ddof=1)
    out[fit_set] = dict(
        replicates=R, truth=truth, se_ratio=se.mean() / sd, se_rel_sd=se.std(ddof=1) / se.mean(),
        root_n_sd=sd * np.sqrt(s.CALIBRATION_N), bias_over_sd=(psi.mean() - truth) / sd,
        coverage=float(np.mean(np.abs(psi - truth) <= 1.959963984540054 * se)),
        wall_seconds=wall, seconds_per_replicate_4_workers=wall / R,
    )
    print(fit_set, json.dumps(out[fit_set]), flush=True)
json.dump(out, open("rule_pilot.json", "w"), indent=1)
