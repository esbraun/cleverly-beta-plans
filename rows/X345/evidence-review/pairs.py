import numpy as np
rng=np.random.default_rng(3457)
N=400
m=10
B=45000
a=rng.binomial(m,.15,B)
b=rng.binomial(m,.85,B)
idx=((a==0)|(a==m))&((b==0)|(b==m))
x=rng.binomial(N,.2,sum(idx))/N
print(sum(idx))
for left,right in [([.96,.04,0],[.96,0,.04]),([.96,.04,0],[.98,.02,0]),([.96,.04,0],[.96,.04,0])]:
 # Common control and two separate rare arms. Saturated, same rows for both policies.
 l,r=np.array(left),np.array(right)
 v=x*(1-x)
 def share(p):
  hidden=v*np.sum(p[1:]**2)/m
  measured=v*p[0]**2/N
  return np.divide(hidden,hidden+measured,out=np.zeros_like(v),where=hidden+measured>0)
 d=l-r
 print(round(share(l).mean(),5),round(share(r).mean(),5),round(share(d).mean(),5))
