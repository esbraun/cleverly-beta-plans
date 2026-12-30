import sys,os; os.environ["OPENBLAS_NUM_THREADS"]="1"; os.environ["OMP_NUM_THREADS"]="1"
sys.path[:0]=[__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'.']
import cand, trans, one, numpy as np, math, pickle
from joblib import Parallel, delayed
from tests.studies import clustered_panel_laws as law, few_cluster_longitudinal_msm as msm
KEEP=["main","none","lev.01","floor1","T0","T0.01","T0.04","T0.1","T0.04f","T0.1f"]
def run(t):
    import trans
    cand.ACTIVE={k:cand.MODES[k] for k in KEEP}
    cfg,name,sizes,J,x=t; d=law.DESIGNS_BY_NAME[name]
    try: r,o=one.fit(*t)
    except Exception as e: return x,repr(e)[:80]
    m=o[0]["modes"]; ests=[r.estimates[e.name] for e in msm.estimands(name)]
    def g(e,a):
        try: return float(getattr(e,a))
        except Exception: return math.nan
    return (x,np.array([g(e,"psi") for e in ests]),
        np.array([g(e,"reference_df") for e in ests]),{k:v["se"] for k,v in m.items()},m["main"]["df"],{k:v["lost"] for k,v in m.items()},
        np.array([[s["norm"],s["eig"],s["h"]] for s in o[0]["stats"]]),np.array([g(e,"plugin_std_error") for e in ests]))
if __name__=="__main__":
    cfg,name,sizes,J,a,b=sys.argv[1:7]; J,a,b=int(J),int(a),int(b)
    out=Parallel(n_jobs=4,batch_size=8)(delayed(run)((cfg,name,sizes,J,x)) for x in range(a,b))
    pickle.dump(out,open(f"/tmp/x380/sw_{cfg}_{name}_{sizes}_{J}_{a}.pkl","wb"))
