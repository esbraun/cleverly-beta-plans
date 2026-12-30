import numpy as np
from scipy.special import logit
from cleverly.inference.node_variance import hazard_bound
for a in [.1,.05,.01,.0625]:
 print(a,next(m for m in range(1,30) if hazard_bound(m,a)<=.5))
rng=np.random.default_rng(861)
# Saturated stochastic intervention. Counts, risk, density ratio relative to background.
for N,p,cells in [(3000,.01,[(4,.5,10),(6,.1,3)]),(400,.5,[(6,.5,30)]),(1000,.1,[(6,.3,35)]*3)]:
 B=1000000
 z=np.array([rng.binomial(m,r,B) for m,r,H in cells])
 flat=np.all([(x==0)|(x==m) for x,(m,r,H) in zip(z,cells)],axis=0)
 if flat.sum()<1000:
  print("skip")
  continue
 x=rng.binomial(N,p,flat.sum())
 n=N+sum(m for m,r,H in cells)
 D=N+sum(m*H for m,r,H in cells)
 true=(N*p+sum(m*r*H for m,r,H in cells))/D
 est=(x+sum(t[flat]*H for t,(m,r,H) in zip(z,cells)))/D
 v=x/N*(1-x/N)
 V=N*v*n/(n-1)
 add=left=full=0
 for m,r,H in cells:
  h=hazard_bound(m,.05)
  full+=m*H**2*np.minimum(3/m,v)
  if h<=.5:add+=m*H**2*h*(1-h)
  else:left+=m*H**2*np.minimum(3/m,v)
 s1=full/(full+V)
 s2=left/(left+V+add)
 def coverage(var):
  return abs(logit(est)-logit(true))*est*(1-est)*D<=1.959964*np.sqrt(var)
 print(N,len(x),np.round([np.median(s1),np.median(s2)],5),sum(s2<=.1),sum(left/(left+V)<=.1))
 for hit in [coverage(V),coverage(V+add)]:
  print(round(hit.mean(),5),round(hit.std()/np.sqrt(len(x)),5))
