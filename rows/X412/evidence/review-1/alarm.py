import numpy as np
from scipy.stats import binom as B,t,beta
from scipy.special import logit
n=20000
w=np.array([800,19200])/n
g=np.array([.00125,.1])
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
for u in [0,.25,.5,.75,1]:
 print(u,round(cov([u,.5]),6))
print(B.cdf(1,n,1/n), B.cdf(0,n,1/n),B.cdf(1499,n,w@g)+B.sf(2300,n,w@g))
from scipy.stats import norm
print(B.cdf(699,n,.04)+B.sf(900,n,.04))
print(B.cdf(1699,n,1921/n)+B.sf(2100,n,1921/n))
print(B.cdf(1699,n,.1-.09875*.045)+B.sf(2100,n,.1-.09875*.035))
print(2*np.exp(-2*.04**2*1700),2*np.exp(-2*.059**2*1700))
print(norm.sf((.023-.015)*np.sqrt(2100/.248))-.56*.51/np.sqrt(1700*.248))
print(B.cdf(359,400,.80))
