# Law V of the plan probe: a full-history g-estimator whose node-2 blip reads phi_2 = (1, A1).
# Static contrasts then follow from the blips with no counterfactual covariate law.
import numpy as np
from sklearn.ensemble import HistGradientBoostingRegressor as HGB
from sklearn.model_selection import KFold
rng = np.random.default_rng(11); n = 200_000
ex = lambda x: 1/(1+np.exp(-x))
w = rng.normal(size=n); s1 = 0.5*w + rng.normal(size=n); a1 = rng.binomial(1, ex(0.4*s1))
s2 = 0.5*s1 + 0.8*a1 + rng.normal(size=n); a2 = rng.binomial(1, ex(0.4*s2 - 0.3*a1))
y = a1 + 0.5*a2 + 0.7*s2 + 0.3*w + 1.5*a1*a2 + rng.normal(size=n)
H1 = np.c_[w, s1]; H2 = np.c_[w, s1, a1, s2]
def xfit(Xm, target):
    out = np.empty(n)
    for tr, te in KFold(2, shuffle=True, random_state=0).split(Xm):
        out[te] = HGB(max_iter=300).fit(Xm[tr], target[tr]).predict(Xm[te])
    return out
# node 2: Z2 = (A2, A1*A2) residualized on H2 (A1 in H2, so E[A1 A2|H2] = A1 e2)
e22 = xfit(H2, a2); q2 = xfit(H2, y)
Z2 = np.c_[a2 - e22, a1*(a2 - e22)]
psi2 = np.linalg.lstsq(Z2, y - q2, rcond=None)[0]
# node 1: Y~ - psi2'(Z2 residualized on H1) regressed on A1 - e11
q1 = xfit(H1, y); e11 = xfit(H1, a1); e21 = xfit(H1, a2); e21x = xfit(H1, a1*a2)
Z21 = np.c_[a2 - e21, a1*a2 - e21x]
yadj = (y - q1) - Z21 @ psi2
t1 = a1 - e11
psi1 = (t1*yadj).sum()/(t1*t1).sum()
print("psi2 (truth 0.5, 1.5):", psi2.round(3), " psi1 (truth 1.56):", round(psi1, 3))
print("contrasts 10, 01, 11 (truth 1.56, 0.50, 3.56):", round(psi1,3), round(psi2[0],3), round(psi1+psi2.sum(),3))
# the baseline-only fit on the same law (the plan's scope)
Zb = (a2 - e22)[:, None]; pb2 = np.linalg.lstsq(Zb, y - q2, rcond=None)[0][0]
pb1 = (t1*((y - q1) - pb2*(a2 - e21))).sum()/(t1*t1).sum()
print("baseline-only fit: 10, 01, 11 =", round(pb1,3), round(pb2,3), round(pb1+pb2,3))
