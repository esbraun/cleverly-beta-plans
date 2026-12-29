import sys
sys.path.append('plans/rows/X334/evidence')
import flag_search as fs
import numpy as np
from scipy.stats import t
def run(n,g,a,b,q,R,seed):
    K,P,pr,prod=fs.ns.setup(g,a,b)
    G=prod(g,0,K);w=prod(a,0,K)-prod(b,0,K);d=w/G
    rng=np.random.default_rng(seed)
    N=rng.multinomial(n,G,R);N=N[(N>0).all(1)]
    E=rng.binomial(N,q);m=E/N
    s,u,v=[((E*(1-m)**j+(N-E)*(-m)**j)*d**j).sum(1) for j in (2,3,4)]
    ok=s>1e-14
    T=fs.ns.parts(n,g,a,b,N*1.,E*1.)[2][ok]
    s,u,v=s[ok],u[ok],v[ok]
    f=np.sqrt(1+n*n*T/s)
    z=((m[ok]-q)*w).sum(1)*n/np.sqrt(s)
    crit=t.ppf(.975,np.maximum(5,2/np.maximum(v/s**2-1/n,1e-12)))
    side=crit+np.maximum(0,-np.sign(z)*u/(6*s**1.5)*(2*1.959964**2+1))
    return f,z,side
def report(x):
    f,z,c=x;U=f<=1.3000000013;r=abs(z)/c
    hit=lambda m:r<=m
    y=hit(1)[U];p=y.mean()
    A=np.where(U,1,f);smooth=1+(f-1)*np.clip((f-1.1)/.4,0,1)
    print(len(f),U.sum(),*(round(float(i),5) for i in [1-U.mean(),p,np.sqrt(p*(1-p)/len(y)),(z[U]>c[U]).mean(),(z[U]<-c[U]).mean(),hit(A).mean(),hit(f).mean(),(abs(z)<=1.959964).mean(),hit(1).mean(),hit(smooth).mean(),hit(smooth)[U].mean(),A.mean(),f.mean(),smooth.mean()]))
if __name__=='__main__':
    for g in [.02,.03,.04,.05,.06,.08,.1]:
        for risk in [.15,.35,.5,.8]:
            print(g,risk,end=' ');report(run(1000,[g,.1],[1,.9],[1,.1],[.2,.2,.01,risk],10000,99443))
