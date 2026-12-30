"""The working-model and projection keys of few-cluster-point-estimands: main against the proposed rule."""
import sys,os; os.environ["OPENBLAS_NUM_THREADS"]="1"; os.environ["OMP_NUM_THREADS"]="1"; sys.path[:0]=[os.path.dirname(os.path.abspath(__file__)),'.']
import numpy as np, warnings
from joblib import Parallel, delayed
from tests.studies import few_cluster_point_estimands as S
def run(key,x):
    import cand,proto,warnings; warnings.simplefilter("ignore"); from tests.studies import few_cluster_point_estimands as S
    fit,option,name,J=key; cand.ACTIVE={"main":cand.MODES["main"],"P":(proto.transport,0)}; cand.OUT.clear()
    try: S.fit_result(fit,option,name,S.draw(name,J,option,S.draw_seed(name,option,J,x,"property")),J)
    except Exception as e:
        if not cand.OUT: return key,repr(e)[:80]
    return key,[(o["modes"]["main"]["se"],o["modes"]["P"]["se"],o["modes"]["main"]["lost"],o["modes"]["P"]["lost"],o["modes"]["main"]["df"]) for o in cand.OUT]
if __name__=="__main__":
    K=[k for k in S.grid() if k[1].startswith(("msm","projection")) and k[3]<=int(sys.argv[2])]; N=int(sys.argv[1]); print(len(K),K[:2],flush=True)
    out=Parallel(n_jobs=4)(delayed(run)(k,x) for k in K for x in range(N)); err=[v for _,v in out if isinstance(v,str)]; print("errors",len(err),err[:2])
    by={}
    for k,v in out:
        if not isinstance(v,str): by.setdefault(k[:2],[]).extend(v)
    for k,v in by.items():
        a,b,l0,l1,df=(np.concatenate([q[i] for q in v]) for i in range(5)); s=(df>=2)&(l0<=.01)&(a>0)
        r=b[s]/a[s]; print(k,"n",s.sum(),"ratio min/max",r.min().round(3),r.max().round(3),"moved >1%",np.mean(np.abs(r-1)>.01).round(4),"newly withheld",np.mean(l1[s]>.01).round(4))
