"""Own inputs: settings no screen has fitted (F's LIMITS), a clustered small-J one, and altered frames. argv: part of 3."""
import sys,warnings,time,collections
import numpy as np
from tests.studies import learned_rule_fold_covariance_properties as f
p=int(sys.argv[1]); st=collections.Counter(); cur=[]; o=f.law.reading
def rd(e,*a):
    if not np.isfinite(e.plugin_interval).all(): cur.append(str(e.inference)); return None
    return o(e,*a)
f.law.reading=rd; warnings.simplefilter("ignore"); T=time.time()
S=[s for s,x in f.study.FAMILY_OF.items() if x==f.study.LIMITS]
if p<2:
    ks=[k for k in f.payloads(settings=tuple(S)) if k[1]<60]; ks.sort(key=lambda k:k[1]); n=collections.Counter()
    for k in ks[p::2]:
        if time.time()-T>65: break
        cur.clear(); c=f.law.CELLS[k[0]]
        try: f.law.measured(c,f.law.draw(c,k[3]),k[4])
        except Exception as e: cur.append(type(e).__name__+str(e)[:60])
        n[k[0]]+=1
        for q in set(cur): st[k[0],q]+=1
    print(dict(n),dict(st))
else:
    def go(name,cell,frame):
        cur.clear()
        try: m=f.law.measured(cell,frame,405); print(name,{t:v is None for t,v in (m.readings|{"call_"+a:b for a,b in m.calls.items()}).items()},cur[:2],flush=True)
        except Exception as e: print(name,type(e).__name__,str(e)[:110],flush=True)
    C=f.law.CELLS
    c=C["weights"]; x=f.law.draw(c,1); x.loc[:900,"w"]=0; go("901 zero weights",c,x)
    c=C["no_effect"]; x=f.law.draw(c,2); x["Y"]=(np.arange(len(x))%400==0).astype(x["Y"].dtype); go("0.25% events",c,x)
    x=f.law.draw(c,3); x.loc[x["A"]==1,"Y"]=1; go("treated arm all 1",c,x)
    c=C["strata"]; x=f.law.draw(c,4); x.loc[(x["W2"]==1)&(x["A"]==1),"Y"]=0; go("stratum arm all 0",c,x)
    c=C["clusters_30"]; go("30 clusters",c,f.law.draw(c,5))
