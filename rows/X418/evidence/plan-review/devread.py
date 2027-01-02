"""Reads dev.py's rows: coverage where nothing but the clusters would be marked, at a line of 20, and the gate's reading scaled to 2,000 draws."""
import sys,json,os,collections as C; sys.path.insert(0,os.environ["PROBES"])
from gate import silent
P=C.defaultdict(C.Counter); T=C.defaultdict(C.Counter)
for l in sys.stdin:
    (a,f,z,j,_),i,xs=json.loads(l)
    for x in xs:
        for d in (P[a,f,j],T[a,f,j,x["name"]]):
            d["req"]+=1
            if x.get("hit") is None: continue
            d["shown"]+=1
            if silent(x,20): d["n"]+=1; d["hit"]+=x["hit"]
for k,d in sorted(P.items()): print(k,"rows unmarked %d of %d cover %.3f"%(d["n"],d["shown"],d["hit"]/max(1,d["n"])))
w=sorted((d["hit"]/d["n"],d["n"],d["req"],k) for k,d in T.items() if d["n"]>=100)
print("targets",len(w),"lowest:"); [print("%.3f of %d unmarked, %d draws, unmarked misses %.3f of draws"%(c,n,r,(1-c)*n/r),k) for c,n,r,k in w[:14]]
