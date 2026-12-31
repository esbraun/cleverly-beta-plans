import numpy as np
from scipy.stats import binom as B,t,beta
from scipy.special import logit
n=20050
w=np.array([50,12000,8000])/n
g=np.array([.04,.09,.1])
k=np.arange(1500,2301)[:,None]
j=np.arange(300,2000)
h=j/k
v=np.maximum(h*(1-h),1e-12)
z=t.ppf(.975,k-1)*np.sqrt(k*(k+1)/(k-1)/(.01*n*(n-1)*v))
def cov(m):
 p=w@g
 u=w@m
 b=(w*g)@m/p
 ok=(h<.95)&(np.abs(logit(np.clip(h,1e-10,1-1e-10))-logit(u))<=z)
 a=np.argmax(ok,axis=1)[:,None]+300
 c=1999-np.argmax(ok[:,::-1],axis=1)[:,None]
 assert np.all((a>300)&(c<np.minimum(k,1999))) and np.all(ok.sum(1)[:,None]==c-a+1)
 return ((B.cdf(c,k,b)-B.cdf(a-1,k,b))*B.pmf(k,n,p)).sum()
print("truth, coverage", w@[.5,.8,.095], cov([.5,.8,.095]))
q=931/1882
for l,s,i in [(2,1,1),(1882,931,3),(1082,855,2)]:
 L,U=beta.ppf(.025,s,l-s+1),beta.ppf(.975,s+1,l-s)
 print(i,round(w[:i].sum()*max(q-L,U-q)/np.sqrt(1+l*q),7),
       [round(float(cov(np.where(np.arange(3)<i,r,q))),5)
        for r in [L,(L+q)/2,q,(U+q)/2,U]])
print(B.cdf(1499,n,w@g)+B.sf(2300,n,w@g))
print(B.cdf(11377,n,12000/n),B.cdf(512,n,50/n),B.sf(150,n,50/n))
print(t.ppf(.975,1881)*np.sqrt(1882*1883/1881/(.01*n*(n-1)*q*(1-q)))+logit(q),logit(.5159113787158595))
