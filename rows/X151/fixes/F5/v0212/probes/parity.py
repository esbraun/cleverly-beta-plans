"""Parity probe: can the D-F18-2 records' shipped intervals be rebuilt from (psi, se_ic, mult, df)?"""
import gzip, json, math, sys, glob, collections
import numpy as np
from scipy import stats
from scipy.special import expit, logit

def q(df):
    return stats.norm.ppf(0.975) if not np.isfinite(df) else stats.t.ppf(0.975, df)

def sym(psi, se, df): h = q(df)*se; return psi-h, psi+h
def lgt(psi, se, df):
    if not (0 < psi < 1): return (math.nan, math.nan)
    s = se/(psi*(1-psi)); c = logit(psi); h = q(df)*s; return expit(c-h), expit(c+h)
def rlgt(psi, se, df):  # range (-1,1)
    p=(psi+1)/2; lo,hi=lgt(p, se/2, df); return 2*lo-1, 2*hi-1
def mover(r1, r0, rd, m, df):
    v1, v0, vd = r1["se_ic"]**2, r0["se_ic"]**2, rd["se_ic"]**2
    corr = (v1+v0-vd)/(2*math.sqrt(v1*v0)); corr=max(-1,min(1,corr))
    dfa=max(df,5.0)
    l1,u1 = lgt(r1["psi"], math.sqrt(v1*m), dfa); l0,u0 = lgt(r0["psi"], math.sqrt(v0*m), dfa)
    p1,p0=r1["psi"],r0["psi"]; d=p1-p0
    L = d - math.sqrt(max((p1-l1)**2+(u0-p0)**2-2*corr*(p1-l1)*(u0-p0),0))
    U = d + math.sqrt(max((u1-p1)**2+(p0-l0)**2-2*corr*(u1-p1)*(p0-l0),0))
    return L, U

def forms(est, rec, allrec, m=None, full=''):
    m = rec["mult"] if m is None else m
    se = rec["se_ic"]*math.sqrt(m); df = rec["df"]
    out = {"sym": sym(rec["psi"], se, df), "logit": lgt(rec["psi"], se, df), "rlogit": rlgt(rec["psi"], se, df)}
    if est == "ate" and "ey1" in allrec and "ey0" in allrec:
        out["mover"] = mover(allrec["ey1"], allrec["ey0"], rec, m, df)
    if est == "ate" and full.startswith("ate["):
        a, b = full[4:-1].split(" vs ")
        out["mover"] = mover(allrec[f"ey[{a}]"], allrec[f"ey[{b}]"], rec, m, df)
    return out

root = sys.argv[1]
hits = collections.Counter(); total = collections.Counter(); worst = {}
for path in sorted(glob.glob(f"{root}/dev/*.jsonl.gz")):
    cell = path.split("/")[-1].rsplit(".", 3)[0]
    with gzip.open(path, "rt") as fh:
        for i, line in enumerate(fh):
            if i >= 10: break
            row = json.loads(line)
            for var in ("raw", "k20"):
                recs = row["variants"].get(var, {})
                for est, rec in recs.items():
                    if not np.isfinite(rec["lo"]) or not np.isfinite(rec["se_ic"]): continue
                    key = (cell, est.split("[")[0])
                    total[key] += 1
                    f = forms(est.split("[")[0], rec, recs, full=est)
                    best = min(f, key=lambda k: max(abs(f[k][0]-rec["lo"]), abs(f[k][1]-rec["hi"])) if np.isfinite(f[k][0]) else 9)
                    err = max(abs(f[best][0]-rec["lo"]), abs(f[best][1]-rec["hi"]))
                    if err < 1e-8: hits[(key, best)] += 1
                    else: worst[key] = max(worst.get(key, 0), err)
byform = collections.Counter()
for (key, form), n in hits.items(): byform[(key[1], form)] += n
print("matched by (estimand, form):", dict(byform))
print("records:", sum(total.values()), "matched:", sum(hits.values()))
print("unmatched cells (max err):", {f"{k[0]}:{k[1]}": round(v, 6) for k, v in sorted(worst.items())})
