import json, numpy as np, collections
from scipy import stats
P="/home/user/cleverly-beta-plans/rows/Fix-9/probes/rev3/"
rows=[json.loads(l) for l in open(P+"reread3.jsonl")]
d=collections.defaultdict(dict)
for r in rows:
    if r["grid"]=="v4" and r["n"]==2000: d[(r["learner"],r["law"])][r["draw"]]=r["nearest"]
for k,v in sorted(d.items()):
    x=np.array(list(v.values()))
    print(k,len(x),"med %.3f max %.3f >0.5 %d >1 %d >3 %d"%(np.median(x),x.max(),(x>0.5).sum(),(x>1).sum(),(x>3).sum()))
b=collections.defaultdict(list)
for l in open(P+"lrnb.jsonl"):
    r=json.loads(l); b[(r["learner"],r["law"])].append(r["v4|r3sup"])
for k,v in b.items():
    x=np.array(v); print("B/U",k,len(x),"med %.3f max %.3f >1 %d >0.5 %d"%(np.median(x),x.max(),(x>1).sum(),(x>0.5).sum()))
print("--- P(at most 2 of 20 exceed 1.0) given rate p:")
for p in (0.033,0.05,0.10,0.15):
    print(" p=%.3f  P=%.3f"%(p,stats.binom.cdf(2,20,p)))
# predictive with Jeffreys posterior from k of m
def pred(k,m,n=20,c=2):
    a,bb=k+0.5,m-k+0.5
    return sum(stats.betabinom.pmf(j,n,a,bb) for j in range(c+1))
for lab,k,m in (("G",2,60),("T",2,20),("C",0,20),("S",0,30),("B boost",1,10),("U boost",0,10)):
    print("predictive P(pass <=2/20 above 1.0) %s from %d/%d: %.3f"%(lab,k,m,pred(k,m)))
# P(none above 3.0 in 20) predictive from 0/m
for lab,m in (("T",20),("G",60),("B",10)):
    print("predictive P(0 of 20 above 3.0) %s from 0/%d: %.3f"%(lab,m,pred(0,m,20,0)))
