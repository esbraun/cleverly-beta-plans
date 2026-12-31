import os,sys,itertools; sys.path[:0]=[os.path.dirname(os.path.abspath(__file__)),*os.environ.get('REPLAY','').split(':')]
import numpy as np, worst as W
rng=np.random.default_rng(7)
bad=dict(U=0,L=0,vmin=0,vmax=0,rup=0,rdown=0); gap=[]
T=400
for t in range(T):
    n=int(rng.integers(7,13)); k=int(rng.integers(1,4))
    e=rng.standard_t(3,n) if t%2 else rng.integers(-3,4,n)+rng.normal(0,1e-3,n); se=np.exp(rng.normal(0,.4,n))
    allk=[np.array(c) for c in itertools.combinations(range(n),n-k)]
    c=3.0; f=lambda i,s:s*e[i].mean()+c*e[i].std(ddof=1)/np.sqrt(len(i))
    K=lambda r:np.setdiff1d(np.arange(n),r)
    bad['U']+=f(K(W.blocks(e,k,c,1)),1)<max(f(i,1) for i in allk)-1e-9
    bad['L']+=f(K(W.blocks(e,k,c,-1)),-1)<max(f(i,-1) for i in allk)-1e-9
    sd=[e[i].std(ddof=1) for i in allk]
    bad['vmin']+=e[K(W.var_window(e,k))].std(ddof=1)>min(sd)+1e-9
    bad['vmax']+=e[K(W.blocks(e,k,1e6,1))].std(ddof=1)<max(sd)-1e-5
    g=lambda i:se[i].mean()/e[i].std(ddof=1); v=[g(i) for i in allk]
    fd=W.ratio(e,se,k,-1)[1];a=g(K(W.ratio(e,se,k,1)[0]));b=g(K(W.ratio(e,se,k,-1)[0]))
    bad['rup']+=a<max(v)-1e-9; bad['rdown']+=b>min(v)+1e-9; bad['rdown at a fixed point']=bad.get('rdown at a fixed point',0)+(fd and b>min(v)+1e-9); bad['fixed']=bad.get('fixed',0)+fd; gap+= [max(v)/a-1,b/min(v)-1]
    h=lambda i:np.sqrt((se[i]**2).mean())/e[i].std(ddof=1); w=[h(i) for i in allk]
    r1,_=W.ratio(e,se,k,1,rms=True); r2,f2=W.ratio(e,se,k,-1,rms=True)
    bad['rms up']=bad.get('rms up',0)+(h(K(r1))<max(w)-1e-9); bad['rms down at a fixed point']=bad.get('rms down at a fixed point',0)+(f2 and h(K(r2))>min(w)+1e-9)
print('of',T,{a:int(b) for a,b in bad.items()},'largest ratio shortfall',max(gap))
