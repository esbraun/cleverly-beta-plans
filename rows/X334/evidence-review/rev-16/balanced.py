import numpy as np
from scipy.stats import t
def run(J,m,q,R,seed):
 rng=np.random.default_rng(seed)
 E=rng.binomial(m,q,(R,J));p=E/m
 n=m*J
 s,u,v=[(E*(1-p)**j+(m-E)*(-p)**j).sum(1) for j in (2,3,4)]
 z=(E.sum(1)-n*q)/np.sqrt(s)
 empty=((E==0)|(E==m)).sum(1)
 crit=t.ppf(.975,np.maximum(5,2/np.maximum(v/s**2-1/(n-m*empty),1e-12)))
 side=crit+np.maximum(0,-np.sign(z)*u/(6*s**1.5)*(2*1.959964**2+1))
 f=np.sqrt(1+empty*((1-.025**(1/m))*m/1.959964)**2/s)
 return f,z,side
if __name__=='__main__':
 from grid import report
 for J in [20,30,40,50,60]:
    for q in [.009,.01,.0105,.011,.0115]:
        x=run(J,100,q,10000,314)
        f,z,c=x;U=f<=1.3000000013
        if U.sum()>=500:print(J,q,end=' ');report(x)
