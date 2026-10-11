import numpy as np
from scipy.special import expit, logit
from sklearn.linear_model import LogisticRegression
import tests.unit.test_stratified_alternating_design as d
from tests.studies import stratified_alternating_law as law
A,W,V,Y,PROBS,G,Q1,Q0 = d.A,d.W,d.V,d.Y,d.PROBS,d.G,d.Q1,d.Q0
# 1. mechanism wrong, frozen (untargeted) mechanism
cells = PROBS.reshape(3,3,2,2); by_v = cells[:,:,1,:].sum(axis=(1,2))/cells.sum(axis=(1,2,3)); gv = by_v[V.astype(int)]
for s in range(3):
    m = lambda delta: d._stratum_mean(d._tilt(delta,gv)[0]*Q1+(1-d._tilt(delta,gv)[0])*Q0, s)
    name=f"ate_ipsi[odds x2 vs natural course][V={s}]"
    print("mech frozen", s, (m(2.0)-m(1.0)-law.TRUTH_IPSI[name])/d._sd(name))
# 2. untargeted projection of Q omitting V
p1,p0 = d._projection_without_v()
for s in (0,2):
    b = d._projection(p1,p0,d._cell_mass(s))[1]; name=f"msm[a][V={s}]"
    print("untargeted", s, (b-law.TRUTH_MSM['logit'][name])/d._sd(name,'logit'))
# 3. both wrong variants: fit models on subsets
def fitlog(X):
    m=LogisticRegression(C=1e12,max_iter=10000,tol=1e-12).fit(X, Y, sample_weight=PROBS); return m
def fitg(X):
    m=LogisticRegression(C=1e12,max_iter=10000,tol=1e-12).fit(X, A, sample_weight=PROBS); return m.predict_proba(X)[:,1]
def bw(p1,p0,g,s):
    inside=(V==s).astype(float); beta=d._projection(p1,p0,d._cell_mass(s))
    for _ in range(200):
        slope=lambda arm:(lambda m:m*(1-m))(expit(beta[0]+beta[1]*arm+beta[2]*W))
        phi=lambda arm: np.column_stack([np.ones_like(W),np.full_like(W,arm),W])
        ga=lambda arm: g if arm==1.0 else 1-g
        h=lambda arm: phi(arm)*(slope(arm)/ga(arm)*inside)[:,None]
        cov=np.where((A==1.0)[:,None],h(1.0),h(0.0)); init=np.where(A==1.0,p1,p0)
        eps=d._fluctuate(init,cov,inside)
        s1=expit(logit(p1)+h(1.0)@eps); s0=expit(logit(p0)+h(0.0)@eps)
        nb=d._projection(s1,s0,d._cell_mass(s))
        if np.max(np.abs(nb-beta))<1e-12: beta=nb; break
        beta=nb
    return beta[1]
qa = fitlog(A[:,None]); qp1=qa.predict_proba(np.ones((len(W),1)))[:,1]; qp0=qa.predict_proba(np.zeros((len(W),1)))[:,1]
for gname, g in (("const", np.full_like(W, np.sum(PROBS*A))), ("V only", fitg(V[:,None]))):
  for s in range(3):
    name=f"msm[a][V={s}]"
    print("both wrong Q~A", gname, s, (bw(qp1,qp0,g,s)-law.TRUTH_MSM['logit'][name])/d._sd(name,'logit'))
