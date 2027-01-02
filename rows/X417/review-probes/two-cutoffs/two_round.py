import os,sys; os.chdir(os.environ["TMLE"]); sys.path[:0]=[os.environ["PROBES"]]
from real import run
for m in ("raw","std","std32","prec8","prec6","prec5","prec4"):
    print(m,[" ".join(k for k,x in run(m,seed=s)[0].items() if not x.supplies_inference) for s in range(6)],flush=True)
