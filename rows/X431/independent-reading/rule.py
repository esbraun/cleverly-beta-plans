"""X431: the count allowance that X387 ships (plan mass times 1-(alpha/2)^(1/m)) on event curves where
everyone treated and at risk at the last visit had the event. The stopped plan tried only the score part."""
import os,sys
for k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS"): os.environ[k]="1"
X=os.environ.get("LIB","/home/user/x387"); sys.path[:0]=[X,X+"/src"]
import numpy as np,warnings,collections; warnings.filterwarnings("ignore")
from dataclasses import replace
from multiprocessing import Pool
from scipy.stats import norm
from cleverly.inference._hidden import _level_shift
from cleverly.longitudinal import sequential as q
from tests.studies import thin_node_supplement as E
NAMES=("light","rare","rare_mid","rare_high"); z=norm.isf(.025)
def go(t):
    k,i=t; cell=E.CELLS[NAMES[k]]; f=E.draw(cell,np.random.default_rng([431387,k,i])); rows=f.A1.to_numpy()==1; take=[]
    for h in E.HORIZONS:
        rows=rows&(f[f"A{h}"].to_numpy()==1); y=f[f"Y{h}"].to_numpy()[rows]
        if np.isfinite(y).any() and np.nanmin(y)==1: take.append((h,int(np.isfinite(y).sum())))
    if not take: return []
    try: r=E.fit(cell,f)
    except Exception as x: return [(k,0,"failed",1)+(0,)*12]
    out=[]
    for h,m in take:
        e=r.estimates[E.level_name(h)]; a=e._before_level
        if a is None or e.supplies_inference or not a.supplies_inference: continue
        g,=[v for n,v in r.fits.items() if n.endswith(f"t={h}") and "stay" in n]
        msk=np.logical_or.reduce([s for _,_,_,s in q._level_rows(r.data,g)])
        B=_level_shift(q.boundary_coefficient(g,h)[msk]/len(f),0,a.alpha)[0]
        P=np.mean(cell.share); H=1-.025**(1/m); D=max(B,P*H); T=E.truth(cell,h)
        # variance without the last visit's own payment
        N=a.node.loadings; L=N.loadings[:,N.levels.index(a.name),:]/len(f); j=N.times.index(h)
        vr=max(a.variance-np.sum(L[:,j]**2),0)
        def c(se,d=0.):
            b=replace(a,variance=(se+d/z)**2,node=None).ci; return [b[0]<=T<=b[1],b[1]-b[0]]
        out.append((k,h,"hidden",m,*c(a.std_error),*c(a.std_error,B),*c(a.std_error,P*H),*c(a.std_error,D),*c(np.sqrt(vr),D),a.psi-T,P*H))
    return out
if __name__=="__main__":
    n=int(sys.argv[1])
    with Pool(4) as p: got=[x for o in p.imap_unordered(go,[(k,i) for k in range(4) for i in range(n)],20) for x in o]
    t=collections.defaultdict(list)
    for x in got: t[x[:3]].append(x[3:])
    print("law visit | samples | followers | cover,width: ordinary | +score | +P*h | +max | max, last payment removed | error | P*h")
    for k in sorted(t): print(NAMES[k[0]],*k[1:],len(t[k]),np.mean(np.array(t[k],float),0).round(3))
