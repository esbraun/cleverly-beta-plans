"""Outputs of sweep.py, today's version first and then the new one in pairs: failures, `supported` gained and lost, and
the moves of the pairs a constant apart, by the rank in the two versions.  argv: old.json new.json [old new ...]"""
import json,sys,numpy as np
from collections import Counter,defaultdict
NAMES=["risk S","intercept S","slope S","risk Z","intercept Z","slope Z","pair"]
T=Counter(); G=defaultdict(list); full=Counter(); lost=Counter(); rows=[]
for f,g in zip(sys.argv[1::2],sys.argv[2::2],strict=True):
    A,B=(json.load(open(x)) for x in (f,g)); assert A.keys()==B.keys()
    for k in A:
        for q,x in A[k].items(): rows.append((k,q.split("|")[0],x,B[k][q.replace("old","new")]))
family=lambda name:"shift" if name.startswith("shift") else name
for k,name,x,y in rows: full[family(name)]=max(full[family(name)],x[1],y[1])
for k,name,x,y in rows:
    T["fits"]+=1; T["fails today"]+=x[0]=="failed"; T["fails new"]+=y[0]=="failed"; T["fails new, settles today"]+=y[0]=="failed"!=x[0]
    T["gains supported"]+=y[0]=="supported"!=x[0]; T["loses supported"]+=x[0]=="supported"!=y[0]
    if name in ("binary","binary .3","three","three affine"): T["redundant pairs, rank differs"]+=x[1]!=y[1]
    if x[0]=="supported"!=y[0]!="failed": print("loses",k,name,x[:3],y[:3])
    if y[0]=="failed"!=x[0]: lost[name,x[0]+" today"]+=1
    if name.startswith("shift") and "failed" not in (x[0],y[0]):
        p,s=np.array(x[3]).T; r,e=np.array(y[3]).T
        kind="full in both" if x[1]==y[1]==full["shift"] else "same lower rank" if x[1]==y[1] else f"rank {x[1]:.0f} to {y[1]:.0f}"
        G[kind].append((abs(p-r)/e,abs(s-e)/e,k,name))
print(dict(T)); print("refused now",dict(lost))
for kind,v in G.items():
    m=np.array([a[0] for a in v]); s=np.array([a[1] for a in v])
    for what,at in (("rows of a score",slice(0,6)),("paired row",slice(6,7))):
        x=m[:,at]; i=x.max(1).argmax(); j=at.start+x[i].argmax()
        print(f"{kind}, {len(v)} fits, {what}: estimates over 1e-6 SE {(x>1e-6).any(1).sum()}, largest {x.max():.2g} ({NAMES[j]}, {v[i][3]}, draw {v[i][2]}); errors over 1e-6 {(s[:,at]>1e-6).any(1).sum()}, largest {s[:,at].max():.1g}")
