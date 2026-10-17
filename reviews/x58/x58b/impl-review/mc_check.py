"""Monte Carlo sanity check of the cross-fitted stacked SE (X58b1 implementation review).

binary_active, n = 1500, V = 5, ParametricOutcome() + ParametricMechanism(), 200 replicates.
Reports mean stacked SE / empirical SD of the ATE, the shipped-curve ratio, and coverage.
Also repeats=3 (median with split-adjusted variance).
"""
import sys, warnings
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from cleverly.estimators import CTMLE
from cleverly.learners import ParametricMechanism, ParametricOutcome
from tests.studies import oat_per_arm_laws as laws

R = int(sys.argv[1]) if len(sys.argv) > 1 else 200
REPEATS = int(sys.argv[2]) if len(sys.argv) > 2 else 1

def one(rep):
    frame, truth = laws.BINARY_ACTIVE.sample(1500, 50_000 + rep)
    est = CTMLE(strategy="oat", outcome_learner=ParametricOutcome(), treatment_learner=ParametricMechanism(),
                cross_fit=True, n_folds=5, repeats=REPEATS, simultaneous=False, estimands=("ey0", "ey1", "ate"),
                g_bounds=laws.G_BOUNDS, random_state=rep)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        r = est.fit(frame, outcome="Y", treatment="A", covariates=["W1", "W2", "W3"]).single()
    a = r["ate"]
    shipped = [rf.inference["ate"].shipped_se for rf in r.repeats]
    return (a.psi, a.std_error, float(np.median(shipped)), a.inference, truth)

if __name__ == "__main__":
    with ProcessPoolExecutor(4) as ex:
        out = list(ex.map(one, range(R)))
    psi = np.array([o[0] for o in out]); se = np.array([o[1] for o in out]); sh = np.array([o[2] for o in out])
    status = {s for *_, s, _ in out}
    truth = out[0][4]
    print("truth keys", truth)
    t = truth.get("ate", None)
    sd = psi.std(ddof=1)
    print(f"R={R} repeats={REPEATS} statuses={status}")
    print(f"mean psi {psi.mean():.5f}  empirical SD {sd:.5f}")
    print(f"mean stacked SE {se.mean():.5f}  ratio {se.mean()/sd:.3f}  (rms SE ratio {np.sqrt((se**2).mean())/sd:.3f})")
    print(f"mean shipped SE {sh.mean():.5f}  ratio {sh.mean()/sd:.3f}")
    # MC uncertainty of SD ratio ~ 1/sqrt(2(R-1))
    print(f"MC s.e. of SD ratio ~ {1/np.sqrt(2*(R-1)):.3f}")
    if t is not None:
        cov = np.mean(np.abs(psi - t) <= 1.959964 * se)
        covs = np.mean(np.abs(psi - t) <= 1.959964 * sh)
        print(f"truth ate {t:.5f}  bias {psi.mean()-t:.5f}  coverage stacked {cov:.3f}  shipped {covs:.3f}")
