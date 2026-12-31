import os,sys
for v in("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS"):os.environ[v]="1"
import warnings,pickle,time;warnings.simplefilter("ignore")
from joblib import Parallel,delayed
O="projection_log_ratio"
KEYS=[(l,J) for l,J in(("unequal_share",6),("unequal_share",7),("unequal_share",8),("unequal_share",9),("unequal_share",10),("unequal_share",15),("equal10_share",8),("equal10_share",6),("unequal_arms",8),("unequal_arms",6),("equal10",7),("equal10",15))]
def se(e):
    try:return float(e.std_error)
    except Exception:
        try:return float(e.plugin_std_error)
        except Exception:return float("nan")
def one(law,J,j):
    warnings.simplefilter("ignore")
    import tests.studies.few_cluster_point_estimands as few, tests.studies.few_cluster_floor as fl
    d=few.draw(law,J,O,few.draw_seed(law,O,J,j,"x392-diagnosis"));out=[]
    for f in("tmle_in_sample_known","tmle_stacked_known","tmle_in_sample_estimated","tmle_stacked_estimated"):
        try:
            r=few.fit_result(f,O,law,d,J)
            for k,e in r.estimates.items():
                out.append((f,law,J,j,k,float(e.psi),se(e),str(e.inference),bool(e.supplies_inference),e.ci if e.supplies_inference else None,getattr(e,"degrees_of_freedom",None) or getattr(e,"df",None),float(getattr(few,"x",0))))
        except Exception as x: out.append((f,law,J,j,"ERR",repr(x)[:200]))
    return out
if __name__=="__main__":
    n=int(sys.argv[1]);t=time.time()
    import cleverly;print(cleverly.__file__)
    r=[y for x in Parallel(4,batch_size=8)(delayed(one)(l,J,j) for j in range(n) for l,J in KEYS) for y in x]
    pickle.dump(r,open(f"dg_{sys.argv[2]}.pkl","wb"));print(len(r),sum(x[4]=="ERR" for x in r),time.time()-t);print(r[0])
