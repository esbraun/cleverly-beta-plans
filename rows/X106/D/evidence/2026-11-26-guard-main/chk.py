import json,glob,sys
from dataclasses import replace
from cleverly.longitudinal._memory_guard import FitCounts, predicted_bytes, draw_bytes, MARGIN
E="/home/user/cleverly-beta-plans/rows/X106/D/evidence/2026-11-26-guard-main/"
def fc(raw): return FitCounts(**dict(raw, horizons=tuple(raw["horizons"])))
print("MARGIN",MARGIN)
print("held-out traced")
for f in sorted(glob.glob(E+"heldout-case-*.jsonl")):
    for l in open(f):
        r=json.loads(l); 
        if "counts" not in r: print(f, list(r)); continue
        c=fc(r["counts"]); p=r["peak"]
        print(r["est"],r["n"],r["T"],r["folds"],c.bins, "with %.2f without %.2f"%(predicted_bytes(replace(c,adaptive_density=True))/p, predicted_bytes(replace(c,adaptive_density=False))/p))
print("rss")
for f in sorted(glob.glob(E+"rss-?.jsonl")):
    for l in open(f):
        r=json.loads(l); c=fc(r["counts"]); c=replace(c,adaptive_density=True)
        pr=predicted_bytes(c)
        print(r["case"]["est"],r["n"],"T",c.n_times,"F",c.folds,"bins",c.bins,"jobs",r["jobs"],"rise %.0fMiB pred %.0fMiB ratio %.2f"%(r["rise"]/2**20,pr/2**20,pr/r["rise"]))
