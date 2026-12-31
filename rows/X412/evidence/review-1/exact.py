import numpy as np
from scipy.stats import binom as B,t,beta
from scipy.special import logit
def coverage(n,w,g,m):
 k=np.arange(1500,2301)[:,None]
 h=np.arange(300,2000)/k
 v=np.maximum(h*(1-h),1e-12)
 z=t.ppf(.975,k-1)*np.sqrt(k*(k+1)/(k-1)/(.01*n*(n-1)*v))
 p=w@g
 b=(w*g)@m/p
 ok=(h<.95)&(abs(logit(h.clip(.01,.99))-logit(w@m))<=z)
 lo=300+ok.argmax(1)[:,None]
 hi=1999-ok[:,::-1].argmax(1)[:,None]
 assert np.all(ok.sum(1)[:,None]==hi-lo+1)
 return round(float(((B.cdf(hi,k,b)-B.cdf(lo-1,k,b))*B.pmf(k,n,p)).sum()),6)
w=np.array([50,12000,8000])/20050
g=np.array([.04,.09,.1])
print(coverage(20050,w,g,[.5,.8,.095]))
q=931/1882
for k,j,i in [(2,1,1),(1882,931,3),(1082,855,2)]:
 l,u=beta.ppf(.025,j,k-j+1),beta.ppf(.975,j+1,k-j)
 print([coverage(20050,w,g,np.where(np.arange(3)<i,r,q))
        for r in [l,(l+q)/2,q,(u+q)/2,u]])
print([coverage(20000,np.array([.04,.96]),np.array([.00125,.1]),[r,.5])
       for r in [0,.25,.5,.75,1]])
