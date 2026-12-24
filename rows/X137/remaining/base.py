import sys,time,cProfile,pstats,warnings,tracemalloc
warnings.simplefilter("ignore"); sys.path.insert(0,"/home/user/cleverly-beta-plans/external-review/library-audit-2026-12-06")
import cleverly, numpy as np
from harness.data import make
m,n,p,mode=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
frame,truth=make("longitudinal",n=n,p=p,seed=0,n_truth=1000,categorical="codes"); d=dict(truth.design)
study=cleverly.CausalStudy(frame,design=cleverly.LongitudinalTreatment(**d)); est=cleverly.RegimeContrast({"always":1,"never":0},reference="never")
if m=="parametric_gformula": m=cleverly.ParametricGFormulaMethod(covariate_types={c:"normal" for b in d["time_varying"] for c in b},n_draws=10)
import pandas as pd
H=pd.get_dummies(frame[list(d["baseline"])],drop_first=True).shape[1]+sum(len(b) for b in d["time_varying"])+5
sys.path.insert(0,"/tmp/x137")
if "new" in sys.argv:
    import glmpatch; glmpatch.install()
pr=cProfile.Profile()
if mode=="mem": tracemalloc.start()
t=time.perf_counter()
if mode=="prof": pr.enable()
r=study.estimate(est,method=m,random_state=0)
if mode=="prof": pr.disable()
print(np.array2string(r.to_frame().select_dtypes("number").to_numpy().ravel()[:4],precision=17));print(sys.argv[1:],"H",H,"wall",round(time.perf_counter()-t,1))
if mode=="mem": print("peak designs",round(tracemalloc.get_traced_memory()[1]/(8*n*H),2))
if mode=="prof": pstats.Stats(pr).sort_stats("tottime").print_stats(14)
