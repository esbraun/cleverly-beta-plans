"""vectorised _unit_level numeric equivalence + timing"""
import numpy as np,time
from types import SimpleNamespace as S
from cleverly.longitudinal import panel as P
def new(panel,values,name,*,role,first_row,order):
    v=np.asarray(values)[order]; pres=P._present(v); code=panel.unit_code[order]; idx=np.flatnonzero(pres)
    c=code[idx]; x=v[idx]; start=np.flatnonzero(np.r_[True,c[1:]!=c[:-1]]) if len(c) else np.zeros(0,int)
    out=np.full(panel.n,np.nan); out[c[start]]=x[start]
    first=np.repeat(x[start],np.diff(np.r_[start,len(c)])); clash=np.zeros(panel.n,bool); clash[c[first!=x]]=True
    return out,clash
r=np.random.default_rng(0); n,T=100000,5
code=np.repeat(np.arange(n),T); node=np.tile(np.arange(T),n); sh=r.permutation(n*T); code,node=code[sh],node[sh]
fr=np.empty(n,int); s=np.flatnonzero(node==0); fr[code[s]]=s
class Pn(S): pass
p=Pn(n=n,unit_code=code,node=node,first_row=fr)
base=r.normal(size=n); base[:3]=[0.,-0.,5]; v=base[code].copy(); miss=(r.random(n*T)<.2)&(node>0); v[miss]=np.nan
order=np.lexsort((node,code))
t=time.perf_counter(); a=P._unit_level(p,v,"W",role="baseline",first_row=True); t1=time.perf_counter()-t
t=time.perf_counter(); b,cl=new(p,v,"W",role="baseline",first_row=True,order=order); t2=time.perf_counter()-t
print("loop",round(t1,3),"vec",round(t2,3),"identical",a.tobytes()==b.tobytes(),cl.sum())
