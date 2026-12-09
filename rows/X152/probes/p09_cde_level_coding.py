"""X152-F2 repro: an intermediate coded other than 0/1 is recoded to 0/1 by sorted level and
the level is discarded (data/causal_data.py encode_binary call), so
ControlledDirectEffect(intermediate=1.0) holds Z at its upper level, not at the value 1.
With missing outcomes the in-sample fit reads `supported` (the default cross-fitted fit refuses that composition). Oracle nuisances make the hand target exact."""
import warnings, numpy as np
from sklearn.linear_model import LogisticRegression
from cleverly import CausalStudy, PointTreatment, ControlledDirectEffect
from _law import *
warnings.simplefilter("ignore")
LR = LogisticRegression(max_iter=500)
n = 4000
z = draw(n, 31, intermediate=True)
rng = np.random.default_rng(5); z["D"] = rng.binomial(1, 0.85, n); z.loc[z.D == 0, "Y"] = np.nan
W = z[list(COV)].to_numpy()
truth = {v: (Q_bin(np.ones(n), W, np.full(n, v)) - Q_bin(np.zeros(n), W, np.full(n, v))).mean() for v in (0, 1)}
print("sample truth CDE(z=0)=%.4f CDE(z=1)=%.4f" % (truth[0], truth[1]))
for tag, frame in (("Z coded 0/1", z), ("Z coded 1/2 (1 = original 0)", z.assign(Z=z.Z + 1)),
                   ("Z coded 'a'/'b' ('a' = original 0)", z.assign(Z=np.where(z.Z == 1, "b", "a")))):
    for zz in (0.0, 1.0):
        try:
            r = CausalStudy(frame, design=PointTreatment(outcome="Y", treatment="A", adjustment=COV, intermediate="Z", missingness="D")
                            ).identify(ControlledDirectEffect(intermediate=zz)).estimate(
                outcome_learner=LR, treatment_learner=LR, intermediate_learner=LR, missingness_learner=LR, random_state=1, cross_fit=False)
            f = r.to_frame().iloc[0]
            print(f"{tag:38s} intermediate={zz}: psi={f.psi:.4f} [{f.ci_lower:.4f}, {f.ci_upper:.4f}] {f.support}  intermediate_value={getattr(r, 'intermediate_value', None)}")
        except Exception as e:
            print(f"{tag:38s} intermediate={zz}: RAISE {type(e).__name__}: {str(e)[:120]}")
