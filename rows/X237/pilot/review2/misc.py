import numpy as np
from scipy.stats import binom,norm
# eligibility when the column count is .02 x the expected units
print("cell12 24 cols, 60% of 2000 observed: P(m>=1200)",binom.sf(1199,2000,.6).round(3))
x=np.arange(2001); print("cell13 20 cols, p=.5, 2000 rows: P(min arm>=1000)",binom.pmf(1000,2000,.5).round(3)," 19 cols:",binom.pmf(x[(x>=950)&(x<=1050)],2000,.5).sum().round(3)," 18:",binom.pmf(x[(x>=900)&(x<=1100)],2000,.5).sum().round(5))
print("cell14 10% of 4000: P(arm>=50d) d=8,7,6",[binom.sf(50*d-1,4000,.1).round(4) for d in(8,7,6)])
z=2.5758;R=8000;s=lambda r:r/np.sqrt(2*R)
for r,t in((.90,.95),(.908,.95),(.955,.95),(.745,.93),(.852,.93),(.82,.95),(.949,.95),(.947,.95)): print("control SE/SD",r,"thr",t,"P",norm.cdf((t-z*s(r)-r)/s(r)).round(5))
for p in(.995,.992,.991): print("elig true share",p,"P(share>=.99)",binom.sf(7919,8000,p).round(4))
from sklearn.preprocessing import PolynomialFeatures
for c in(9,7): 
    q=PolynomialFeatures(2,include_bias=False).fit(np.zeros((2,c+1))); w=q.powers_[:,1:].sum(1)>0; h=PolynomialFeatures(2,include_bias=False).fit(np.zeros((2,c)))
    print(c,"covariates: design [A,W] columns",q.n_output_features_,"covariates only",h.n_output_features_)
# exact loss from the hat matrix
rng=np.random.default_rng(0)
for wt in(0,1):
  for d in(10,125):
    n=500;W=rng.normal(size=(n,d-1));A=np.arange(n)%2;w=np.ones(n) if not wt else rng.gamma(2,.5,n)
    X=np.c_[np.ones(n),A,W];B=np.linalg.solve(X.T@(w[:,None]*X),(X*w[:,None]).T);H=X@B;M=np.eye(n)-H
    p=(w*A).sum()/w.sum();h=A/p-(1-A)/(1-p);se2=(w**2*h**2*(M**2).sum(1)).sum()/w.sum()**2;true=(w**2*h**2).sum()/w.sum()**2
    v=(B[1]**2).sum();m=w.sum()**2/(w**2).sum();print("weights",wt,"d",d,"m",m.round(1),"ratio",(se2/v).round(4),"(1-d/m)^2",((1-d/m)**2).round(4),"control",(true/v).round(4))
