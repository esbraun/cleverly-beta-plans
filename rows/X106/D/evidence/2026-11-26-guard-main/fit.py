import json,glob
from dataclasses import replace
from cleverly.longitudinal._memory_guard import FitCounts, predicted_bytes, draw_bytes, MARGIN
E="/home/user/cleverly-beta-plans/rows/X106/D/evidence/2026-11-26-guard-main/"
def fc(raw): return FitCounts(**dict(raw, horizons=tuple(raw["horizons"])))
cells=[]
for l in open("tests/diagnostics/x106_j2d_memory/part_d/gap.jsonl"):
    r=json.loads(l); cells.append(("fit",fc(r["counts"]),r["peak"]))
for f in sorted(glob.glob(E+"heldout-case-*.jsonl")):
    for l in open(f):
        r=json.loads(l); cells.append(("held",fc(r["counts"]),r["peak"]))
rss={}
for f in sorted(glob.glob(E+"rss-?.jsonl")):
    for l in open(f):
        r=json.loads(l); c=fc(r["counts"]); rss[(c.estimator,c.n,c.n_times,c.folds,c.bins,c.jobs)]=r
def ntr(c): return c.n*(c.folds-1)/c.folds if c.folds>1 else c.n
forms={"nTb2":lambda c:c.n*c.n_times*c.bins**2,"ntrTb2":lambda c:ntr(c)*c.n_times*c.bins**2,"ntrb2":lambda c:ntr(c)*c.bins**2,"nb2":lambda c:c.n*c.bins**2}
print("kind est n T F bins | need per form (traced)  | rss need per form")
for k,c,p in cells:
    base=draw_bytes(replace(c,adaptive_density=False))
    r=rss.get((c.estimator,c.n,c.n_times,c.folds,c.bins,1))
    s="%s %s %d %d %d %d | "%(k,c.estimator,c.n,c.n_times,c.folds,c.bins)+" ".join("%s=%.2f"%(nm,(p-base)/fn(c)) for nm,fn in forms.items())
    if r:
        # needed so that MARGIN*draw >= rise? draw is pre-margin; predicted = MARGIN*draw+... use rise/MARGIN
        s+=" | rise/peak %.2f "%(r["rise"]/p) + " ".join("%s=%.2f"%(nm,(r["rise"]/MARGIN-base)/fn(c)) for nm,fn in forms.items())
    print(s)
print()
for nm,fn in forms.items():
    need=[(p-draw_bytes(replace(c,adaptive_density=False)))/fn(c) for k,c,p in cells]
    A=max(need)
    rd=[];rr=[]
    for k,c,p in cells:
        pred=MARGIN*(draw_bytes(replace(c,adaptive_density=False))+A*fn(c))
        pf=predicted_bytes(replace(c,adaptive_density=False))-MARGIN*draw_bytes(replace(c,adaptive_density=False))
        pred+=pf
        rd.append(pred/p)
        r=rss.get((c.estimator,c.n,c.n_times,c.folds,c.bins,1))
        if r: rr.append((pred/r["rise"],c.n,c.bins,c.folds))
    print(nm,"A=%.2f"%A,"traced %.2f-%.2f"%(min(rd),max(rd)),"rss",sorted("%.2f"%x[0] for x in rr))
