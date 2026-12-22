"""The registered mtreat_both_4k draws past .02 at 18 columns, with main's labels."""
import sys,warnings; warnings.simplefilter("ignore"); sys.path.insert(0,"/home/user/cleverly-tmle")
import numpy as np
from tests.studies import projection_compositions as m, projection_compositions_properties as p
k="mtreat_both_4k"; g=m.GROUP_BY_LABEL[k]
for i in range(20400):
    fr=m.sample(g.law,g.n,np.random.default_rng(p.sample_seed(k,i)),slope=g.slope); A=fr.A.to_numpy(float); o=np.isfinite(fr.Y.to_numpy(float))&(fr.DeltaA.to_numpy(float)==1); s=min(int((o&(A==v)).sum()) for v in (0,1))
    if s<900: print(i,s,[(e.support.row,e.support.label) for e in m._fit(g,fr,p.fold_seed(k,i)).estimates.values()],flush=True)
