import os,sys,runpy; os.chdir(os.environ["TMLE"]); sys.path[:0]=[os.environ["PROBES"]]
import alt; from real import run, np
from unittest.mock import patch
for c in (1e-9,1e-6,1e-5):
  f=alt.make(c)
  for m in ("raw","std","std32","prec8","prec7","prec6","prec5","prec4"):
    h=[]
    for s in range(6):
      with patch("cleverly._model_scope._row_support",f): e,_,_=run(m,seed=s)
      h.append(sum(not x.supplies_inference for x in e.values()))
    print(c,m,"terms withheld per seed",h,flush=True)
