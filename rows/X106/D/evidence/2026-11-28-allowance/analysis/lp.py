import json,glob,sys
from dataclasses import replace
import numpy as np
from scipy.optimize import linprog
from cleverly.longitudinal import _memory_guard as g
assert g.LEARNER_FIXED==0 and g.LEARNER_ALLOWANCE==0
E="/home/user/cleverly-beta-plans/rows/X106/D/evidence/"
G=E+"2026-11-26-guard-main/"; A=E+"2026-11-28-allowance/out/"
def fc(raw): return replace(g.FitCounts(**dict(raw, horizons=tuple(raw["horizons"]))),adaptive_density=True)
def X(c): return g.training_rows(c)*c.bins*(c.bins+c.width+1)
def fitting(c):
    j=max(1,c.jobs); f=0
    if j>1 and c.folds>1: f=min(j,c.folds)
    if j>1 and c.bootstrap: f=max(f,min(j,c.bootstrap))
    return 1+f
def key(c): return (c.estimator,c.n,c.n_times,c.folds,c.bins,c.width,c.plans,c.repeats,c.bootstrap,c.jobs)
traced={}; rss={}
def add(d,c,v,src):
    k=key(c); 
    if k not in d or v>d[k][1]: d[k]=(c,v,src)
# base: old gap cells (traced), 11-27 T2 F3 held (traced), 11-26 rss T2 F3 jobs1, new b*
for l in open("/home/user/cleverly-tmle/tests/diagnostics/x106_j2d_memory/part_d/gap.jsonl"):
    r=json.loads(l); add(traced,fc(r["counts"]),r["peak"],"gap")
for f in glob.glob(G+"heldout-case-*.jsonl"):
    for l in open(f):
        r=json.loads(l); c=fc(r["counts"])
        if c.n_times==2 and c.folds==3: add(traced,c,r["peak"],"h1127")
for f in glob.glob(G+"rss-?.jsonl"):
    for l in open(f):
        r=json.loads(l); c=fc(r["counts"])
        if c.n_times==2 and c.folds==3 and c.jobs==1: add(rss,c,r["rise"],"rss1126")
for f in glob.glob(A+"b*.json"):
    r=json.load(open(f)); c=fc(r["counts"])
    if r["mode"]=="traced": add(traced,c,r["peak"],r["id"])
    else: add(rss,c,r["rise"],r["id"])
MARGIN=g.MARGIN; FLOOR=g.LEARNER_RESIDENT_FLOOR
rows=[]
for c,v,s in traced.values(): rows.append(("traced",c,v,s,MARGIN))
for c,v,s in rss.values(): rows.append(("rss",c,v,s,FLOOR))
Aub=[];bub=[];obj=np.zeros(2)
for kind,c,v,s,fl in rows:
    bare=g.predicted_bytes(c); m=MARGIN*fitting(c)
    x=np.array([m,m*X(c)]); Aub.append(-x); bub.append(bare-fl*v); obj+=x/v
res=linprog(obj,A_ub=Aub,b_ub=bub,bounds=[(0,None)]*2)
K,a=res.x; print("cells traced",len(traced),"rss",len(rss),"K=%.4g a=%.4f"%(K,a))
for kind,c,v,s,fl in sorted(rows,key=lambda r:(r[0],r[1].estimator,r[1].n)):
    pred=g.predicted_bytes(c)+MARGIN*fitting(c)*(K+a*X(c))
    print("  %-6s %-5s n%-6d b%-3d %-26s %.3f %s"%(kind,c.estimator,c.n,c.bins,s,pred/v,"BIND" if pred/v<fl*1.001 else ""))
json.dump(dict(K=K,a=a),open("/home/user/cleverly-beta-plans/rows/X106/D/evidence/2026-11-28-allowance/analysis/lp.json","w"))
