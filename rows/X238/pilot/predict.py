import re, numpy as np
from scipy.stats import beta,binom
rng=np.random.default_rng(1); D={}
for f in ("sizing.txt","extend.txt"):
    for l in open(__import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)),f)):
        m=re.match(r"(\S+) (\S+) m (\d+) fail \d+ cov (\S+) SEr (\S+) bias/sd (\S+) iid/cl (\S+)",l)
        if m: D.setdefault((m[1],m[2]),[]).append((int(m[3]),float(m[4]),float(m[5]),float(m[6])))
here=__import__("os").path.dirname(__import__("os").path.abspath(__file__))
for l in open(here+"/split.txt"):
    m=re.match(r"(\S+) (\S+) all (\S+)",l)   # coverage only: the SE ratio repeats the cell's earlier pilots
    if m:
        v=D[(m[1],m[2])]; M=sum(x[0] for x in v); v.append((1000,float(m[3]),sum(x[0]*x[2] for x in v)/M,0.))
# Pilot 1 (ate only) and the 6,000-draw run read the same law at 26 unequal clusters.
D[("un26rare","ate")].append((1000,.885,1.04,0.))
for l in open(here+"/un26.txt"):
    m=re.match(r"(\S+) (\S+) draws (\d+) all (\S+) SEr (\S+)",l)
    if m: D[(m[1],m[2])].append((int(m[3]),float(m[4]),float(m[5]),0.))
def lo(k,R): return beta.ppf(.005,k,R-k+1)
def crit(R): return next(k for k in range(int(.9*R),R) if lo(k,R)>=.90)
def pg(h,m,R,n=400000): return binom.sf(crit(R)-1,R,rng.beta(h+.5,m-h+.5,n)).mean()
z=2.576; miss=0; green=0; out=[]
for (c,e),v in sorted(D.items()):
    M=sum(x[0] for x in v); cov=sum(x[0]*x[1] for x in v)/M; r=sum(x[0]*x[2] for x in v)/M; h=round(cov*M)
    R=20000 if c.startswith("eq104") else 10000
    rare="rare" in c and e!="ey0"; g=pg(h,M,R); extra=1.; ctl=1.
    s=.75/R**.5; sp=(.75**2/R+.75**2/M)**.5; q=rng.normal(r,sp,400000)
    if c.startswith("eq104"):
        p=rng.beta(h+.5,M-h+.5,400000); k=rng.binomial(R,p); hi=beta.ppf(.995,k+1,R-k); l=lo(k,R)
        extra=((q-z*s>=.93)&(q+z*s<=1.07)&(l>=.92)&(hi<=.98)).mean()
    if c[-5:]!="const" and e!="ey0": ctl=(q+z*s<=1.2).mean()
    tot=min(g*extra*ctl,1); out.append((c,e,M,round(cov,4),round(r,3),round(g,3),round(extra,3)))
    if rare or c.startswith("eq104"): print(*out[-1],"pass",round(tot,3))
    if not rare: miss+=1-tot
    if rare and tot>.95: green+=1-tot
    if rare and tot<=.95:
        pr=np.quantile(rng.binomial(R,rng.beta(h+.5,M-h+.5,400000))/R,[.005,.995]); print("   99% predictive interval of the study's coverage",np.round(pr,3))
print("sum of misses over non-rare cells, pilot-predictive",round(miss,4))
print("sum over every cell declared green",round(miss+green,4))
print("largest non-rare misses",sorted([(round(1-o[5]*o[6],4),o[0],o[1]) for o in out if not("rare" in o[0] and o[1]!="ey0")],reverse=True)[:4])
# at target: SE ratio 1, coverage .95; a gated 104 cell
for R in (10000,20000):
    s=.75/R**.5; q=rng.normal(1,s,10**6); print(R,"band miss at target",1-((q-z*s>=.93)&(q+z*s<=1.07)).mean(),"coverage floor .92 miss",1-(lo(rng.binomial(R,.95,200000),R)>=.92).mean(), "crit",crit(R))
