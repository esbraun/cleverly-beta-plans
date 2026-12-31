"""Hazard alerts: the node the message names against the horizons of the record that failed."""
import sys; sys.argv=["x","haz","0"]
exec(open(__import__("pathlib").Path(__file__).with_name("own.py")).read().split("rows = []")[0])
from collections import Counter
C=Counter()
for s in (5,6,10,11,15,18,25,27):
    kw,nb,data=make("haz",s); x,refs,ws=fit(LTMLE(node_bounds=nb,**kw),data)
    for q in refs:
        w=witness(q)
        if w is None: continue
        f=next(f for f in q.fits.values() if not f.hazard.converged)
        h=f.hazard
        C[("named node",w[3],"failed record horizons",tuple(sorted({t[2] for t in h.targets})),h.failure)]+=1
for k,v in C.items(): print(v,k)
