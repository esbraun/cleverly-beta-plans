"""X137 E: pooled constants for stacks built by index, one set per pooled family group.

The guard predicts a pooled call as max(draw, pooled) (X168-F6).  Each pooled phase's traced peak
(absolute, as F6 recorded it) must be covered by the pooled term.  SDR fits its pooled censoring
inside the recursion, where the phase's peak includes the recursion's arrays, so SDR gets its own
constants; the iterated-mean and hazard fits share one set.  Per group, a linear program finds
the constants that minimise the largest margined whole-call prediction over traced peak, subject
to coverage, constants >= 0.  Usage: fit5.py RECORDS.jsonl"""
import json, sys
import numpy as np
from scipy.optimize import linprog
from cleverly.longitudinal import _memory_guard as G
LEVELS = 2
rows=[json.loads(l) for l in open(sys.argv[1])]
def is_check(r):
    c=r["case"]; return c["n"]==50000 or c["separable"] or c["eliminate"]
def counts_of(r):
    c=r["counts"]; return G.FitCounts(**{k:(tuple(v) if isinstance(v,list) else v) for k,v in c.items()})
def ks(r):
    case=r["case"]; out=[]
    for p in r["phases"]:
        k = LEVELS+1 if p["phase"]=="hazards" else (case["R"]+LEVELS+1 if case["est"]=="hz" else case["R"]+1)
        out.append((k, r["counts"]["n_times"], p))
    return out
def feat(c,k,t):
    h = 1
    n,w=c["n"],c["width"]
    return np.array([1.0, 8.0*n*t*(w+1)*h, 8.0*n*t*(k+6), 8.0*n*(w+1)*(k+1)])
GROUPS={"sdr": lambda r: r["case"]["est"]=="sdr", "default": lambda r: r["case"]["est"]!="sdr"}
out={}
for g,sel in GROUPS.items():
    A,b=[],[]
    for r in rows:
        if is_check(r) or not sel(r): continue
        c=r["counts"]; peak=r["peak"]
        for k,t,p in ks(r):
            f=feat(c,k,t)
            A.append(np.append(-f,0.0)); b.append(-p["peak"])
            A.append(np.append(G.MARGIN*f,-peak)); b.append(0.0)
    A,b=np.array(A),np.array(b); s=np.append(np.abs(A[:,:4]).max(0),1.0)
    res=linprog(c=np.array([0,0,0,0,1.0]),A_ub=A/s,b_ub=b,bounds=[(0,None)]*5,method="highs"); assert res.success, res.message
    const=(res.x/s)[:4]
    out[g]=dict(c0=const[0],c_stack=const[1],c_rows=const[2],c_design=const[3])
    print(f"{g}: c0 %.6g bytes, c_stack %.6g, c_rows %.6g, c_design %.6g (units of 8n per count)"%tuple(const))
def total(r):
    const=np.array(list(out["sdr" if r["case"]["est"]=="sdr" else "default"].values()))
    c=r["counts"]; draw=G.draw_bytes(counts_of(r))
    return max(draw, max(feat(c,k,t)@const for k,t,_ in ks(r)))
for label,sel in (("fitted",lambda r: not is_check(r)),("check",is_check)):
    print(f"\n{label}: est n T P F R J | traced peak MB | node-wise MARGIN*draw/peak | MARGIN*pred/peak")
    for r in rows:
        if not sel(r): continue
        draw=G.draw_bytes(counts_of(r)); ratio=G.MARGIN*total(r)/r["peak"]; case=r["case"]
        flag="" if 1.0<=ratio<=3.5 else "  <-- outside [1, 3.5]"
        print(f"  {case['est']} {case['n']} {case['T']} {case['P']} {case['F']} {case['R']} {case['J']} | {r['peak']/1e6:9.1f} | {G.MARGIN*draw/r['peak']:5.2f} | {ratio:5.2f}{flag}")
json.dump(out,open("x137-pooled-constants.json","w"),indent=1)
