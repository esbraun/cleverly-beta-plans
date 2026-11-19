"""Refit the largest K2c-2 replay REVISE keys under both arms and print their changes (run from the cleverly-tmle root, PYTHONPATH=., threads 1)."""
import json, runpy, sys
H="/home/user/cleverly-beta-plans/rows/X106/K2/evidence/k2c-replay"
V=json.load(open(H+"/run/replay-verdict.json"))["verdicts"]
R=runpy.run_path(H+"/replay.py", run_name="drill")
slug="ctmle-derivative"
R["_JOBS"][slug]=R["_capture"](slug)
R["install"]()
index={}
for j,job in enumerate(R["_JOBS"][slug]):
    for pos,key in enumerate(job.keys):
        index.setdefault((str(job.cell_of(key)),int(job.replicate_of(key))),[]).append((j,pos))
rev=[v for v in V if v["study"]==slug and v["outcome"]=="REVISE"]
ag=[v for v in V if v["study"]==slug and v["outcome"]=="agree"]
pick=sorted(rev,key=lambda v:-v["estimate_change"])[:5]+sorted(rev,key=lambda v:-v["std_error_change"])[:3]+ag[:3]
for v in pick:
    for j,pos in index.get((v["cell"],v["replicate"]),[])[:1]:
        a=R["_fit_task"]((slug,j,pos,"builtin")); b=R["_fit_task"]((slug,j,pos,"glmstar"))
        est=max(abs(x["estimate"]-y["estimate"]) for x,y in zip(a["rows"],b["rows"]) if x.get("estimate") is not None)
        se=max(abs(x["std_error"]-y["std_error"]) for x,y in zip(a["rows"],b["rows"]) if x.get("std_error") is not None)
        pg=max((p.get("prob_gap",0) for p in b["paths"]),default=0)
        pens=[r.get("penalties") for r in a["records"]]
        print(json.dumps({"outcome":v["outcome"],"cell":v["cell"],"rep":v["replicate"],"verdict_est":v["estimate_change"],"est":est,"se":se,"prob_gap":pg,
          "n":[p["n"] for p in b["paths"]][:2],"penalties":pens,"label":a["label"],
          "psi":[r.get("psi") for r in a["records"]][:2],"psi_g":[r.get("psi") for r in b["records"]][:2], "fallbacks":[p.get("fallbacks") for p in b["paths"]][:3]}),flush=True)
