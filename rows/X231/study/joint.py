import numpy as np,pandas as pd
from scipy.stats import beta,binom,norm
import sys; sys.path.insert(0,"/tmp/x231-review")
Z=norm.ppf(.995)
def cp(p,R,lo,hi):
    h=np.arange(int((lo-.01)*R),int((hi+.01)*R)); a,b=beta.ppf(.005,h,R-h+1),beta.ppf(.995,h+1,R-h); ok=h[(a>=lo)&(b<=hi)]
    return binom.cdf(ok[-1],R,p)-binom.cdf(ok[0]-1,R,p)
def rp(r,sd,R,extra=0):
    se=sd/R**.5; s=np.hypot(se,extra); return norm.cdf((1.07-Z*se-r)/s)-norm.cdf((.93+Z*se-r)/s)
b=pd.concat([pd.read_pickle("/tmp/x231-review/b1.pkl"),pd.read_pickle("/tmp/x231-review/b3.pkl")])
D=pd.concat([pd.read_csv(f"/home/user/cleverly-tmle/tests/canonical/snmm_cell_floor/{q}/reps.csv.gz",low_memory=False) for q in ("primary","pilot")])
D=D[(D.arm=="glm_k10")&D.std_error.notna()&D.estimate.notna()&D.k_eff.between(5,10,inclusive="left")]
def rr(e,s):
    e=e-e.mean(); a=(s**2).mean(); v=(e**2).mean(); r=(a/v)**.5; return r,(.5*r*(s**2/a-e**2/v)).std()
tot={k:1. for k in ("plug10","pred10","plug40","pred40")}
for (law,n),g in D.groupby(["law","n"]):
    h=b[b.cell==f"band_{law}_n{n}_glm"]; w=np.sqrt((h.target_se**2).mean()/(h.target_u**2).mean())
    q=h[h.e10.notna()]; f=(rr(q.target_e,q.target_u)[0]/rr(q.e10,q.u10)[0])
    raw,sd=rr(g.estimate,g.std_error); r=raw*w*f; sd*=w*f
    lo=g.estimate-(g.estimate-g.ci_lower)*w*f; hi=g.estimate+(g.ci_upper-g.estimate)*w*f; c=((lo<=g.truth)&(g.truth<=hi)).mean()
    direct=rr(h.target_e,h.target_se)[0]; ex=sd/len(g)**.5
    o=[]
    for R in (10000,40000):
        o+= [cp(c,R,.92,.98)*rp(r,sd,R), rp(r,sd,R,ex)]
    for k,v in zip(("plug10","pred10","plug40","pred40"),o): tot[k]*=v
    print(f"{law:12s}{n:5d} raw10 {raw:.4f} (m={len(g)}, se {ex:.4f}) widen {w:.4f} shift {f:.4f} -> ratio {r:.4f} cov {c:.4f} | R=10k pass {o[0]:.4f} predictive {o[1]:.4f} | 40k {o[2]:.4f} {o[3]:.4f} | direct {direct:.3f} m={len(h)}, cov {h.target_c.mean():.4f}")
print("product",tot)
R=60000
rare={"rare0 first":(.9491,.9953,.76),"rare0 mod":(.9488,.9946,.76),"rare1 mod":(.9484,1.0037,.78),"rare1 con":(.9482,1.0055,.79),"r04b first":(.9498,1.0089,.78),"r04b mod":(.9496,1.0101,.78)}
x=1
for k,(c,r,s) in rare.items():
    v=cp(c,R,.94,.97)*rp(r,s,R); x*=v
    # mutation at uncorrected coverage .937 / .94: fail prob
    m=[1-cp(p,R,.94,.97) for p in (.930,.937,.940)]; print(k,f"{v:.6f} at .945 {cp(.945,R,.94,.97):.4f} mutation power at .930/.937/.940",m)
print("rare",x); y=1
for c,r in ((.955,1.014),(.95,1.),(.949,.999),(.947,.999)): v=cp(c,20000,.935,.965)*rp(r,.8,20000); y*=v; print("dense",v)
print("P(primary cov lower>=.90) at .94",1-binom.cdf(min(h for h in range(1700,2000) if beta.ppf(.005,h,2001-h)>=.9)-1,2000,.94))
