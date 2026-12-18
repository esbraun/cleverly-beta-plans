"""X165 p02: SNMM exact-law identity (saturated GLM at population weights) and a MC smoke.

Run from the cleverly-tmle clone root: python <path>/p02_snmm_truth.py [reps]
"""
import sys, warnings
from concurrent.futures import ProcessPoolExecutor
import numpy as np, pandas as pd
sys.path.insert(0, ".")
warnings.simplefilter("ignore")
from tests.studies import structural_nested_mean_laws as laws
from tests.studies import structural_nested_mean_properties as props
from cleverly.learners import GLM
from cleverly.longitudinal import StructuralNestedMean

def exact():
    for name in ["S2", "S3", "H", "K", "C"]:
        try:
            lim = props.population_limit(name)
        except Exception as e:  # noqa
            print(name, "exact: error", type(e).__name__, e); continue
        tr = laws.truths(name)
        diffs = {k: abs(lim[k] - tr[k]) for k in tr if k in lim}
        print(f"{name} exact max|limit-truth| = {max(diffs.values()):.2e} over {len(diffs)} estimands")

def one(args):
    name, n, seed = args
    s = laws.setup(name)
    frame = laws.sample(name, n, seed)
    law = s.law
    r = StructuralNestedMean(s.regimens, reference=s.reference, blip_features=s.features,
        outcome_learner=GLM(family="gaussian"), treatment_learner=GLM(), n_folds=5, random_state=seed,
        simultaneous=False).fit(frame, outcome="Y", treatment=law.treatments, baseline=law.baseline,
        time_varying=law.time_varying, family="gaussian", continuous_treatment=list(law.doses))
    return {k: (float(r[k].psi), float(r[k].std_error)) for k in s.estimands}

def smoke(name, n, reps):
    tr = laws.truths(name)
    with ProcessPoolExecutor(4) as ex:
        out = list(ex.map(one, [(name, n, 9000 + i) for i in range(reps)]))
    for k in out[0]:
        est = np.array([o[k][0] for o in out]); se = np.array([o[k][1] for o in out])
        bias = est.mean() - tr[k]; mcse = est.std(ddof=1) / np.sqrt(reps)
        cov = np.mean(np.abs(est - tr[k]) <= 1.96 * se)
        alarm = cov < 0.90 or (abs(bias) > 4 * mcse and abs(bias) > 0.1 * est.std())
        print(f"{name} n={n} {k:32s} bias={bias:+.4f} ({bias/mcse:+.1f} MCSE) sd={est.std(ddof=1):.4f} meanSE={se.mean():.4f} cov={cov:.3f} {'ALARM' if alarm else ''}")

if __name__ == "__main__":
    reps = int(sys.argv[1]) if len(sys.argv) > 1 else 200
    exact() if "noexact" not in sys.argv else None
    for name in ["S2", "H"]:
        smoke(name, 2000, reps)
