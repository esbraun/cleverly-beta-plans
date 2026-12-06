"""Replicate columns built by one type and declared as another: refused, or a wrong SE?
Continuous outcome (T59's in-sample rows are continuous), correctly specified GLMs, outcome_by_arm."""
import warnings; warnings.simplefilter("ignore")
import numpy as np, pandas as pd
from scipy.linalg import hadamard
from sklearn.linear_model import LogisticRegression, LinearRegression
from cleverly import ATE, CausalStudy, PointTreatment, ReplicateDesign
rng = np.random.default_rng(4); n = 1600
W = rng.normal(size=(n, 3)); A = rng.binomial(1, 1 / (1 + np.exp(-0.5 * W[:, 0])))
Y = 1 + A + W @ np.array([1.0, -0.5, 0.3]) + rng.normal(size=n)
f = pd.DataFrame(W, columns=["W1", "W2", "W3"]); f["A"] = A; f["Y"] = Y; f["w"] = rng.uniform(0.5, 2.0, n)
psu = np.arange(n) % 32; f["psu"] = psu; f["st"] = psu // 2
half = hadamard(32)[:, 1:17][:, psu // 2].T > 0
brr = {f"b{r}": f["w"].to_numpy() * np.where((psu % 2 == 0) == half[:, r], 2.0, 0.0) for r in range(32)}
jk1 = {f"j{g}": f["w"].to_numpy() * np.where(psu == g, 0.0, 32 / 31) for g in range(32)}
f = pd.concat([f, pd.DataFrame(brr), pd.DataFrame(jk1)], axis=1)
def fit(cols, **kw):
    try:
        st = CausalStudy(f, design=PointTreatment(outcome="Y", treatment="A", adjustment=("W1", "W2", "W3"), weights="w", cluster="psu", replicates=ReplicateDesign(columns=tuple(cols), **kw)))
        r = st.estimate(ATE(), outcome_learner=LinearRegression(), treatment_learner=LogisticRegression(max_iter=1000), cross_fit=False, random_state=0, outcome_by_arm=True)
        e = r["ate"]; return f"se {e.std_error:.4f} df {e.reference_df} {e.support.label} ({e.support.row})"
    except Exception as ex:
        return f"{type(ex).__name__}: {str(ex)[:160]}"
print("BRR as BRR    ", fit(brr, type="BRR", strata="st"))
print("JK1 as JK1    ", fit(jk1, type="JK1"))
print("BRR as JK1    ", fit(brr, type="JK1"))
print("JK1 as BRR    ", fit(jk1, type="BRR", strata="st"))
print("JK1 as BRR, no strata", fit(jk1, type="BRR"))
print("BRR as JKn    ", fit(brr, type="JKn", strata="st"))
print("JK1 as Fay 0.5", fit(jk1, type="Fay", rho=0.5, strata="st"))
st = CausalStudy(f, design=PointTreatment(outcome="Y", treatment="A", adjustment=("W1", "W2", "W3"), weights="w", cluster="psu", replicates=ReplicateDesign(columns=tuple(jk1), type="BRR", strata="st")))
for cf in (False, True):
    r = st.estimate(ATE(), outcome_learner=LinearRegression(), treatment_learner=LogisticRegression(max_iter=1000), cross_fit=cf, random_state=0, outcome_by_arm=True, q_bounds=(float(f.Y.min()) - 1, float(f.Y.max()) + 1))
    print("JK1 as BRR cf", cf, r["ate"].std_error, r["ate"].support.label, r["ate"].support.reason[:250])
