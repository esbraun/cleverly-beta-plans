# Oracle-q g-estimator at node 2 under law M: full-history e versus e on the period state only (mutation M2)
import numpy as np
from sklearn.linear_model import LogisticRegression
rng = np.random.default_rng(5); n = 400_000
ex = lambda x: 1/(1+np.exp(-x))
w = rng.normal(size=n); s1 = 0.5*w + rng.normal(size=n); a1 = rng.binomial(1, ex(0.4*s1))
s2 = 0.5*s1 + 0.8*a1 + rng.normal(size=n); e0 = ex(0.4*s2 - 0.3*a1 + 1.2*s1)
a2 = rng.binomial(1, e0); y = a1 + 0.5*a2 + 0.7*s2 + 0.3*w + 1.2*s1 + rng.normal(size=n)
q1 = a1 + 0.5*e0 + 0.7*s2 + 0.3*w + 1.2*s1           # oracle E[Y | H_2]
emut = LogisticRegression(C=1e6, max_iter=500).fit(np.c_[w, s2, a1], a2).predict_proba(np.c_[w, s2, a1])[:, 1]
for name, e in [("oracle e", e0), ("M2 e(W,S2,A1)", emut)]:
    yt, tt = y - q1, a2 - e
    print(name, "theta2 =", round((yt*tt).sum()/(tt*tt).sum(), 4), "(truth 0.5)")
# outcome-only mutation: q on period state, e oracle
from sklearn.linear_model import LinearRegression
qm = LinearRegression().fit(np.c_[w, s2, a1], y).predict(np.c_[w, s2, a1])
yt, tt = y - qm, a2 - e0
print("q(W,S2,A1), oracle e: theta2 =", round((yt*tt).sum()/(tt*tt).sum(), 4))
