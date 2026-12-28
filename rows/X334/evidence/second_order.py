"""Is the logit interval of one binomial mean second-order right? One-sided misses averaged over m to smooth the lattice."""
import numpy as np
from scipy import stats
z=1.959963984540054;K=2*z*z+1
for m,p in((400,.1),(1600,.1),(6400,.1)):
    o={k:[0,0] for k in("wald","logit","cf")};M=range(m,m+60)
    for n in M:
        x=np.arange(1,n);w=stats.binom.pmf(x,n,p);h=x/n;s=np.sqrt(h*(1-h)/n)
        c=np.log(h/(1-h));q=z*s/(h*(1-h));a=(1-2*h)/np.sqrt(h*(1-h)*n)/6
        for k,l,u in(("wald",h-z*s,h+z*s),("logit",1/(1+np.exp(-(c-q))),1/(1+np.exp(-(c+q)))),("cf",h-s*(z-a*K),h+s*(z+a*K))):
            o[k][0]+=w[l>p].sum()/len(M);o[k][1]+=w[u<p].sum()/len(M)
    print(m,p,{k:[round(v,5) for v in x]+["sqrt(m)*(hi-lo)=%.3f"%(np.sqrt(m)*(x[1]-x[0]))] for k,x in o.items()})
