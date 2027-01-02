import sys,os,warnings,json,time; os.environ["OMP_NUM_THREADS"]="1"; warnings.simplefilter("ignore")
sys.path[:0]=["src","."]
from joblib import Parallel,delayed
import numpy as np
from tests.studies import policy_difference_interval as s
def one(i,j,law):
    warnings.simplefilter("ignore")
    rng=np.random.default_rng([39638402,i,j,law]); out=[]
    try:
        f=s.fresh(rng,j,law)
        for key,e in f.estimates.items():
            if key not in s.names(j,law): continue
            t=0.0 if j<2 else ((-0.0114,-0.011,0.002) if j==2 else (s._truth(),0.0014,0.000126))[law]
            sh=bool(e.supplies_inference)
            out.append(dict(i=i,j=j,law=law,key=key,shown=sh,hit=bool(e.ci[0]<=t<=e.ci[1]) if sh else None,se=e.std_error if sh else None,psi=e.psi,codes=[[c.code,c.where,c.count,c.line] for c in e.cautions]))
    except Exception as x: out.append(dict(i=i,j=j,law=law,error=repr(x)[:300]))
    return out
if __name__=="__main__":
    a,b=int(sys.argv[1]),int(sys.argv[2]); L=[int(x) for x in sys.argv[3].split(",")]; J=[int(x) for x in sys.argv[4].split(",")]
    for j in J:
        for law in L:
            t=time.time(); rows=Parallel(4,batch_size=4)(delayed(one)(i,j,law) for i in range(a,b))
            with open(f"x396-{j}-{law}.jsonl","a") as h:
                for r in rows:
                    for x in r: h.write(json.dumps(x)+"\n")
            print(j,law,b-a,round(time.time()-t,1),flush=True)
