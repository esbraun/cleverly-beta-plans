"""Case-control prevalence_se: the added variance sigma^2 a0^2 against a numerical derivative
d psi / d q of the fitted estimate (refit at q +- h, same seed, in sample). Also stratum means of
the stored curve."""
import warnings; warnings.simplefilter("ignore")
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
from cleverly import ATE, CausalStudy, PointTreatment, CaseControl
from cleverly.datasets import make_binary_outcome
LR = lambda: LogisticRegression(max_iter=1000)
pop, _ = make_binary_outcome(n=6000, seed=6); prev = float(pop.Y.mean())
cc = pd.concat([pop[pop.Y == 1].sample(frac=0.3, random_state=6), pop[pop.Y == 0].sample(frac=0.3, random_state=6)], ignore_index=True)
def fit(q, se=0.0, est=None):
    return CausalStudy(cc, design=PointTreatment(outcome="Y", treatment="A", adjustment=("W1", "W2", "W3"), case_control=CaseControl(prevalence=q, prevalence_se=se))).estimate(
        ATE(estimands="all") if est else ATE(), outcome_learner=LR(), treatment_learner=LR(), cross_fit=False, random_state=0)
print("prevalence", prev)
r0 = fit(prev); h = 0.005
for k in ("ate",):
    d = (fit(prev + h)[k].psi - fit(prev - h)[k].psi) / (2 * h)
    sig = 0.01; r1 = fit(prev, sig)
    print(f"{k}: dpsi/dq {d:+.4f}; expected added var (sig*d)^2 {(sig*d)**2:.3e}; reported added {r1[k].std_error**2 - r0[k].std_error**2:.3e}")
    ic = np.asarray(r0.influence_curves[k], float); y = cc.Y.to_numpy()
    print("   stored curve mean among cases", ic[y == 1].mean(), "controls", ic[y == 0].mean())
