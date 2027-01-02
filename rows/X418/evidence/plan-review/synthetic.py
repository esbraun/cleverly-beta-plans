"""A synthetic study for gate.py merge: one target never shown, one sparse, one covering .80 at 20 clusters. No statistical draw."""
import sys,json; sys.path.insert(0,__file__.rsplit("/evidence/",1)[0]+"/probes")
from confirm import grid,S,M,L
out=sys.stdout
for c in grid:
    a,f,z,j,l=c; d=L.DESIGNS[a].name
    names=[e.name for e in S.estimands(d) if not e.composed] if l=="plain" else [e.name for e in M.estimands(d)]
    for i in range(1000):
        xs=[]
        for h,n in enumerate(names):
            x=dict(name=n,hit=1,eff=float(j),codes=[])
            if c[:2]==(0,"ltmle_in_sample") and h==0: x["hit"]=None                       # never shown
            if c[:2]==(0,"ltmle_in_sample") and h==1: x["codes"]=[] if i<50 else [["poor_overlap","a",9,12]]  # sparse
            if c[:2]==(5,"ltmle_in_sample") and h==0 and j==20: x["hit"]=int(i%5!=0)          # covers .80 at 20
            xs.append(x)
        out.write(json.dumps([c,i,xs])+"\n")
