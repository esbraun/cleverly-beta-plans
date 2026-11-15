import numpy as np
from scipy.special import expit
from scipy import integrate
from tests.studies import clustered_nonlinear_law as L
from tests.studies import few_cluster_adaptive_learners as S
t=L.truth(); t2=L.truth(L.CHECK_RESOLUTION); t3=L.truth((60,1001))
print('L2', t, 'check diff', abs(t['ate']-t2['ate']), 'coarse diff', abs(t['ate']-t3['ate']))
# independent: scipy quad inner on GH outer 80
x,w=np.polynomial.hermite_e.hermegauss(80); w=w/np.sqrt(2*np.pi)
def inner(c,s): return integrate.quad(lambda z: expit(c+s*z)*np.exp(-z*z/2)/np.sqrt(2*np.pi),-np.inf,np.inf,epsabs=1e-13,epsrel=1e-12,limit=400)[0]
# vectorised check on a subset: compare trapezoid inner vs quad at random centers
rng=np.random.default_rng(1); cs=rng.normal(0,1.5,20)
for s in (0.6,8.6):
  tr=L.logistic_normal(cs,s,4001); q=np.array([inner(c,s) for c in cs]); print('inner max err s=',s,np.abs(tr-q).max())
# MC
rng=np.random.default_rng(7); est=[]
for _ in range(10):
  n=4_000_000; w1=rng.normal(size=n); w2=rng.normal(size=n); u=rng.normal(size=n)
  d=expit(L.outcome_logit(w1,w2,1)+L.latent_scale(1)*u)-expit(L.outcome_logit(w1,w2,0)+L.latent_scale(0)*u)
  est.append(d.mean())
print('L2 MC ate', np.mean(est), '+-', np.std(est)/np.sqrt(10))
# L1
tl1=S.law_truth('equal10'); est=[]
for _ in range(10):
  n=4_000_000; w1=rng.normal(size=n); w2=rng.normal(size=n); u=rng.normal(size=n)
  m=lambda a: expit(-0.4+0.8*a+0.5*w1+0.3*w2+(0.6+8*a)*u)
  est.append((m(1)-m(0)).mean())
print('L1 truth',tl1,'MC',np.mean(est),'+-',np.std(est)/np.sqrt(10))
print('L3 truth', S.law_truth('equal40'))
