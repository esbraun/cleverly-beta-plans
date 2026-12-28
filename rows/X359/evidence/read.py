"""X359: tables from the rows of measure.py. python read.py file..."""
import sys,os,json,collections,numpy as np
F=os.environ.get("FIT","dr")   # which guard to read
R=collections.defaultdict(list)
for p in sys.argv[1:]:
    for l in open(p): o=json.loads(l);R[o["law"],o["out"],o["learner"],o["n"]].append(o["fits"])
f=lambda v:" ".join(f"{x:.3f}" for x in v) if len(v) else "-"
for k,v in sorted(R.items()):
    d=[x[F] for x in v if "cover" in x[F]];t=[x["tmle"] for x in v if "cover" in x["tmle"]];e=[x[F].get("error",x[F].get("ci_error")) for x in v if "cover" not in x[F]]
    if not d: print(*k,len(v),e[:2]);continue
    C=np.array([x["cover"] for x in d]);P=np.array([x["pass"] for x in d]);S=np.array(["supported" in x["support"][0] for x in d]);W=np.array([bool(x["warn"]) for x in d])
    psi=np.array([x["psi"] for x in d]);se=np.array([x["se"] for x in d])
    print(*k,f"| draws {len(v)} no interval {len(e)} | score_check fails {1-P.mean():.2f} | reads supported {S.mean():.2f} | warns {W.mean():.2f} | exits",dict(collections.Counter(x["exit"] for x in d)),"failure",sum(x["failure"] is not None for x in d))
    print("    cover all",f(C.mean(0)),"| passes",f(C[P].mean(0)) if P.any() else "-","| fails",f(C[~P].mean(0)) if (~P).any() else "-","| supported",f(C[S].mean(0)) if S.any() else "-",S.sum(),"| tmle",f(np.mean([x["cover"] for x in t],0)))
    b=np.array([x["psi"] for x in t]).mean(0) if "TRUTH" not in os.environ else 0
    ts=np.std([x["psi"] for x in t],0);print("    spread/tmle spread",f(psi.std(0)/ts),"| (mean - tmle mean)/spread",f((psi.mean(0)-b)/psi.std(0)),"| mean SE/spread",f(se.mean(0)/psi.std(0)),"| median SE/spread",f(np.median(se,0)/psi.std(0)),"| sec",np.mean([x["sec"] for x in d]).round(2))
