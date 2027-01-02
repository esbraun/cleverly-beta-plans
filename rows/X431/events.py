"""Event curves of thin-node-supplement on fresh draws: the follower limit on every level
that X353 does not pay. The ordinary interval holds X353's supplement."""
import sys; sys.path[:0]=["/tmp/rev","/home/user/x385"]
from own import *
from tests.studies import thin_node_supplement as E
from cleverly.longitudinal import sequential as Q
import collections, warnings; warnings.filterwarnings("ignore")
NAMES=("light","rare","rare_mid","rare_high")
def go(t):
    k,i=t; cell=E.CELLS[NAMES[k]]
    try: r=E.fit(cell,E.draw(cell,np.random.default_rng([3873,k,i])))
    except Exception as x: return [(k,0,"failed",0,0,0,0)]
    out=[]
    for h in E.HORIZONS:
        e=r.estimates[E.level_name(h)] if hasattr(E,"level_name") else [v for n,v in r.estimates.items() if f"t={h}" in n and n.startswith("risk")][0]
        fit_=[f for n,f in r.fits.items() if n.endswith(f"t={h}")][0]
        a=e._before_level
        if a is None or e.supplies_inference or not a.supplies_inference: continue
        c=Q.boundary_coefficient(fit_,h); w=r.data.weights
        levels=[(v,rows) for _,_,v,rows in Q._level_rows(r.data,fit_)]
        d={}
        for v in (0.,1.):
            m=np.zeros(r.data.n,bool)
            for x,rows in levels:
                if x==v: m|=rows
            d[v]=worst((c*w/w.sum())[m],a.alpha) if m.any() else 0
        d=max(d.values()) if min(d.values())==0 else sum(d.values())
        li=replace(a,variance=(a.std_error+d/norm.isf(a.alpha/2))**2,**({"node":None} if a.node is not None else {}))
        T=E.truth(cell,h)
        out.append((k,h,"hidden",int(a.ci[0]<=T<=a.ci[1]),np.ptp(a.ci),int(li.ci[0]<=T<=li.ci[1]),np.ptp(li.ci)))
    return out
if __name__=="__main__":
    with Pool(4) as p: got=[x for o in p.imap_unordered(go,[(k,i) for k in range(4) for i in range(int(sys.argv[1]))],5) for x in o]
    t=collections.defaultdict(list)
    for x in got: t[x[:3]].append(x[3:])
    print("cell visit | n | before cover width | with limit cover width")
    for k in sorted(t): print(NAMES[k[0]],*k[1:],len(t[k]),np.mean(t[k],0).round(3))
