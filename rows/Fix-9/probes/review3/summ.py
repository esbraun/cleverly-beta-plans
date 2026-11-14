import json, numpy as np, collections, sys
P="/home/user/cleverly-beta-plans/rows/Fix-9/probes/rev3/"
def load(f): return [json.loads(l) for l in open(P+f)]
d=collections.defaultdict(list)
for r in load("clf_T2k.jsonl"): d[r["variant"]].append((r["draw"],r["ratio"],r["icgap"]))
for k,v in d.items():
    v=sorted(v); print("T2k",k,len(v),"median ratio %.4f icgap %.4f"%(np.median([x[1] for x in v]),np.median([x[2] for x in v])), "draws",[x[0] for x in v][:12])
    if k in("logit","logitind"):print("  seeds0-4 median ratio %.4f"%np.median([x[1] for x in v if x[0]<5]))
d=collections.defaultdict(list)
for r in load("clf_T20k.jsonl"): d[r["variant"]].append(r["ratio"])
for k,v in d.items(): print("T20k",k,len(v),np.round(v,4),"median %.4f"%np.median(v))
d=collections.defaultdict(list)
for r in load("clf_other2k.jsonl"): d[(r["law"],r["variant"])].append(r["ratio"])
for k,v in sorted(d.items()): print("other",k,len(v),"median %.4f"%np.median(v))
