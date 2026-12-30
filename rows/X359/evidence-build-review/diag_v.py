"""Diagnosis of the V arm: the SE ratio of the three arms at other sizes, on fresh draws."""
import sys, dataclasses, numpy as np, pandas as pd
from tests.studies import projection_methods as s
n,R,out=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]
g=dataclasses.replace(s.GROUP_BY_LABEL[s.THREE],n=n); rows=[]
for i in range(R):
    seed=int(np.random.SeedSequence([359,n,i]).generate_state(1)[0])
    f,t=s.draw_from_seed(g.label,n,seed); r=s.fit(g,f,seed%(2**31))
    for k in g.terms:
        e=r.estimates[g.name(k)]; rows.append((i,k,e.psi-t[g.name(k)],e.plugin_std_error))
    if i%250==249 or i==R-1: pd.DataFrame(rows,columns=["i","term","err","se"]).to_csv(out,index=False)
print("DONE",n)
