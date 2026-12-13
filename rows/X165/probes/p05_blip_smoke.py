"""X165 p05: BlipProjection Monte Carlo smoke on the study's finite law P (cross-fitted, saturated learners).

Run from the cleverly-tmle root: python <path>/p05_blip_smoke.py [reps] [n]
"""
import sys, warnings
from concurrent.futures import ProcessPoolExecutor
import numpy as np
sys.path.insert(0, ".")
warnings.simplefilter("ignore")
from tests.studies import blip_projection as study, blip_projection_laws as laws

def one(args):
    law, n, seed = args
    frame = laws.draw(law, n, 50_000 + seed)
    r = study.run_fit(study.FITS[f"{law.lower()}_cf"], law, frame, seed)
    return {k: (float(r[k].psi), float(r[k].std_error)) for k in r}

if __name__ == "__main__":
    reps = int(sys.argv[1]) if len(sys.argv) > 1 else 200
    n = int(sys.argv[2]) if len(sys.argv) > 2 else 2000
    for law in ["P", "K"]:
        with ProcessPoolExecutor(4) as ex:
            out = list(ex.map(one, [(law, n, i) for i in range(reps)]))
        feats = study._features(law)
        tr = {}
        for node in sorted(feats):
            tr |= laws.truths(law, (node,))
        for k in out[0]:
            est = np.array([o[k][0] for o in out]); se = np.array([o[k][1] for o in out])
            t = tr.get(k)
            if t is None:
                print(law, k, "no truth"); continue
            bias = est.mean() - t; mcse = est.std(ddof=1) / np.sqrt(reps); cov = np.mean(np.abs(est - t) <= 1.96 * se)
            alarm = cov < 0.90 or (abs(bias) > 4 * mcse and abs(bias) > 0.1 * est.std())
            print(f"{law} n={n} {k:42s} bias={bias:+.4f} ({bias/mcse:+.1f} MCSE) sd={est.std(ddof=1):.4f} SE={se.mean():.4f} cov={cov:.3f} {'ALARM' if alarm else ''}")
