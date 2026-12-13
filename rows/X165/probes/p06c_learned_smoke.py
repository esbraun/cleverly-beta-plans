"""X165 p06c: LearnedRegimen MC smoke on the registered two-node law, with the study's own measured()
(declared learners, ten folds) and its data-dependent truth. n = 2,000, own seeds (not the study's)."""
import sys, warnings
from concurrent.futures import ProcessPoolExecutor
import numpy as np
sys.path.insert(0, ".")
warnings.simplefilter("ignore")
from tests.studies import _learned_regimen_law as law

def one(i):
    frame = law.draw(2000, 777_000 + i)
    f = law.measured(frame, "declared", 888_000 + i)
    lo, hi = f.estimate.ci
    return float(f.estimate.psi), float(f.estimate.std_error), float(f.truth.truth), lo, hi

if __name__ == "__main__":
    reps = int(sys.argv[1]) if len(sys.argv) > 1 else 200
    with ProcessPoolExecutor(4) as ex:
        out = np.array(list(ex.map(one, range(reps))))
    est, se, tr, lo, hi = out.T
    err = est - tr; mcse = err.std(ddof=1) / np.sqrt(reps)
    cov = np.mean((lo <= tr) & (tr <= hi))
    alarm = cov < 0.90 or (abs(err.mean()) > 4 * mcse and abs(err.mean()) > 0.1 * est.std())
    print(f"learned two-node n=2000 reps={reps}: bias={err.mean():+.4f} ({err.mean()/mcse:+.1f} MCSE) sd(err)={err.std(ddof=1):.4f} meanSE={se.mean():.4f} cov={cov:.3f} {'ALARM' if alarm else 'no alarm'}")
