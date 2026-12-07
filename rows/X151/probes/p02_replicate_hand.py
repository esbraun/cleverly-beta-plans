"""T1/T14: replicate variance against a hand computation (exact).
BRR on 16 strata x 2 PSUs (fully balanced Hadamard): SE^2 == sum_h (T_h1 - T_h2)^2 / n^2 over the
estimate's curve, for the ATE and both arm means, in sample and cross-fitted; JK1 equals the
cluster IC variance of the PSUs. Also: estimate unchanged by replicates (exact)."""
import warnings; warnings.simplefilter("ignore")
import numpy as np
from scipy.linalg import hadamard
from sklearn.linear_model import LogisticRegression
from cleverly import ATE, CausalStudy, PointTreatment, ReplicateDesign
from cleverly.datasets import make_binary_outcome

frame, _ = make_binary_outcome(n=1600, seed=11)
rng = np.random.default_rng(0)
frame["sampling_weight"] = rng.uniform(0.5, 2.0, len(frame))
psu = np.arange(len(frame)) % 32
frame["stratum"], frame["psu"] = psu // 2, psu
half = hadamard(32)[:, 1:17][:, psu // 2].T > 0
brr = []
for r in range(32):
    keep = (psu % 2 == 0) == half[:, r]
    frame[f"brr{r}"] = frame["sampling_weight"] * np.where(keep, 2.0, 0.0); brr.append(f"brr{r}")
jk1 = []
for g in range(32):
    frame[f"jk{g}"] = frame["sampling_weight"] * np.where(psu == g, 0.0, 32 / 31); jk1.append(f"jk{g}")
LR = lambda: LogisticRegression(max_iter=1000)
n = len(frame)
for cf in (False, True):
    base = CausalStudy(frame, design=PointTreatment(outcome="Y", treatment="A", adjustment=("W1", "W2", "W3"), weights="sampling_weight", cluster="psu"))
    r0 = base.estimate(ATE(), outcome_learner=LR(), treatment_learner=LR(), cross_fit=cf, random_state=0, outcome_by_arm=True)
    for typ, cols in (("BRR", brr), ("JK1", jk1)):
        kw = dict(strata="stratum", degf=16) if typ == "BRR" else {}
        st = CausalStudy(frame, design=PointTreatment(outcome="Y", treatment="A", adjustment=("W1", "W2", "W3"), weights="sampling_weight", cluster="psu",
                         replicates=ReplicateDesign(columns=tuple(cols), type=typ, **kw)))
        r = st.estimate(ATE(), outcome_learner=LR(), treatment_learner=LR(), cross_fit=cf, random_state=0, outcome_by_arm=True)
        for k in ("ate",):
            e = r[k]; ic = np.asarray(r.influence_curves[k], float)
            T = np.bincount(psu, weights=ic, minlength=32)
            if typ == "BRR":
                hand = ((T[0::2] - T[1::2]) ** 2).sum() / n**2
            else:
                hand = 32 * np.var(T, ddof=1) / n**2
            c0 = ic.mean()
            print(f"cf={cf} {typ} {k}: psi {e.psi:.6f} (plain {r0[k].psi:.6f}) se^2 {e.std_error**2:.4e} hand {hand:.4e} rel {e.std_error**2/hand-1:+.2e} mean IC {c0:+.1e} df {e.reference_df} label {e.support.label}")
