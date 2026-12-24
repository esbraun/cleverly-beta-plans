import pandas as pd,numpy as np
from scipy.stats import beta
def cp(k,n): return f"{k/n:.3f} ({beta.ppf(.005,k,n-k+1) if k else 0:.3f}-{beta.ppf(.995,k+1,n-k) if k<n else 1:.3f})"
for C in ("S5","S4"):
    o=pd.read_pickle(f"/tmp/warn_{C}.pkl"); o["e"]=o.mid-o.theta; o["cov"]=(o.e/o.se).abs()<=1.959964; o["z0"]=(o.psi0-o.theta0)/o.se0; o["c0"]=o.z0.abs()<=1.959964
    if C=="S4": o["share"]=1-o.share
    sd=o[o["rand"]].e.std()
    def line(n,g):
        if len(g)<5: print(n,len(g)); return
        print(f"{n:26s} n={len(g):5d} cov {cp(int(g['cov'].sum()),len(g))} meanz {(g.e/g.se).mean():+.2f} SE/SD {np.sqrt((g.se**2).mean())/g.e.std():.2f} | one-arm value cov {cp(int(g.c0.sum()),len(g))} meanz {g.z0.mean():+.2f} | over {((g.e/g.se)>1.96).mean():.3f} under {((g.e/g.se)<-1.96).mean():.3f} share med {g.share.median():.4f}")
    print(C); line("marked",o[o.marked]); line("random unmarked",o[o["rand"]]); u=o[~o.marked]
    line("unmarked share 0",u[u.share==0])
    m=o[o.marked].share; print(m.quantile([.05,.25,.5,.75,.95,1]).round(4).tolist())
    for a,b in ((0,.01),(.01,.02),(.02,.03),(.03,.04),(.04,.06),(.06,.1),(.1,.2),(.2,1)):
        for nm,g in (("marked",o[o.marked]),("unmarked",u)):
            h=g[(g.share>a)&(g.share<=b)]; len(h) and line(f"{nm} {a}-{b}",h)
    # same selection: match on one-arm error
    print("by one-arm z")
    for a,b in ((-9,0),(0,.5),(.5,1),(1,1.5),(1.5,2),(2,9)):
        for nm,g in (("marked",o[o.marked]),("unmarked",u[u["rand"]])):
            h=g[(g.z0>a)&(g.z0<=b)]; len(h) and line(f"{nm} z0 {a}..{b}",h)
