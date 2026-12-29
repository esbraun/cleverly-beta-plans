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
    crit=t.ppf(.975,np.maximum(5,2/np.maximum(v/s**2-1/((N*((E>0)&(E<N)&(d!=0))).sum(1)[ok]),1e-12)))
    side=crit+np.maximum(0,-np.sign(z)*u/(6*s**1.5)*(2*1.959964**2+1))
    return f,z,side
from trial import show
from flag_cells import LAWS
for i,(n,g,a,b,q) in enumerate([
 (2000,[.05,.02],[.9,.15],[.3,.15],[.2,.2,.15,.5]),
 (1000,[.1,.03],[.9,.18],[.3,.18],[.2,.2,.15,.5]),
 (2000,[.05,.03],[.9,.18],[.3,.18],[.2,.2,.15,.5]),
 (2000,[.05,.03],[.9,.18],[.3,.18],[.8,.8,.85,.5]),
 (2000,[.5,.5],[.9,.18],[.3,.18],[.2,.2,.15,.5]),
 (3000,*LAWS['half_a']),(3000,*LAWS['none_a']),
 (4000,[.5]*4,[.8,.7,.6,.5],[.2,.3,.4,.5],[.2,.4]*8)]):
    print(i,end=' ')
    show(*run(n,g,a,b,q,30000,81541+i))
