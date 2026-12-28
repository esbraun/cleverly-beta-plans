"""X356: the declared-mechanism projection cells of the registered few_cluster_point_estimands study, fewest clusters. Canonical against the study's own coding.
PYTHONPATH=/home/user/cleverly-tmle python few.py [draws]"""
import sys,warnings,numpy as np
from multiprocessing import Pool
import canon as C
from tests.studies import few_cluster_point_estimands as P
def go(t):
    fit,opt,name,J,s=t;f=P.draw(name,J,opt,P.draw_seed(name,opt,J,900000+s,"x356"));o={}
    for b in("raw","canon"):
        C.CFG.update(BASIS=b,B=np.eye(2),DIGITS=10)
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            try: z=P.fit_result(fit,opt,name,f,J)
            except Exception as e: return t[:4],type(e).__name__+": "+str(e)[:200]
        z=z.single() if hasattr(z,"single") else z;T=C.LAST["T"];E=[e for k,e in z.estimates.items() if "projection" in str(k)] or list(z.estimates.values())
        o[b]=(T@[e.psi for e in E],np.array([e.plugin_std_error for e in E]),next(iter(z.fluctuations.values())).reduction.exit_reason)
    return t[:4],(abs(o["raw"][0]-o["canon"][0])/o["raw"][1],o["raw"][2],o["canon"][2])
if __name__=="__main__":
    m=int(sys.argv[1]);G=sorted({g for g in P.grid() if g[0].startswith("drtmle_known") and g[1]=="projection_difference"},key=str);low={}
    for g in G: low.setdefault(g[2],[]).append(g)
    G=[g for v in low.values() for g in sorted(v,key=lambda g:g[3])[:1]];R={}
    with Pool(4) as p:
        for k,o in p.imap(go,[(*g,s) for g in G for s in range(m)],1): R.setdefault(k,[]).append(o)
    for k,v in R.items():
        if isinstance(v[0],str): print(k,v[0]);continue
        d=np.array([o[0] for o in v]);print(*k,f"draws {len(d)} | move, SE: median",np.median(d,0).round(7),"max",d.max(0).round(4),"| fits above 0.01:",int((d.max(1)>.01).sum()),flush=True)
