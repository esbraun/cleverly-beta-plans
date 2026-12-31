import numpy as np
from sklearn.linear_model import LogisticRegression
from scipy.stats import binom
for p in [.9,.92,.95]: print(p,binom.sf(924,1000,p))
for n,b in [(200,.5),(1000,.5),(1000,1),(1000,1.5),(1000,2)]:
 counts=[]
 for i in range(400):
  r=np.random.default_rng([411,7,i]); x=r.normal(size=n); a=r.binomial(1,1/(1+np.exp(-b*x)))
  h=LogisticRegression(C=1e6).fit(x[:,None],a).predict_proba(x[:,None])[:,1]
  z=np.sort(np.maximum(h,5/(np.sqrt(n)*np.log(n)))); v=(1/z).cumsum()
  counts.append(z[:v.searchsorted(v[-1]/2)+1].sum())
 print(n,b,np.median(counts),sum(np.array(counts)<10),sum(np.array(counts)<20))
