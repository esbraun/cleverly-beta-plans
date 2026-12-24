import pandas as pd,numpy as np
from scipy.stats import beta,norm,ttest_ind
s=pd.read_pickle("/tmp/s5b.pkl")
p=pd.read_parquet("tests/canonical/learned_rule_ovb_limits/property-replicates.parquet")
def cp(k,n): return "none" if n==0 else (round(k/n,4),round(beta.ppf(.005,k,n-k+1),3) if k else 0,round(beta.ppf(.995,k+1,n-k),3) if k<n else 1)
q=p[(p.property=="interval_calibration")]
for z in ("z0","z1"):
    lo=q[q.cell==f"S5_{z}_lower__declared"].set_index("replicate"); up=q[q.cell==f"S5_{z}_upper__declared"].set_index("replicate")
    d=s[s.label==z].set_index("i"); d["theta"]=(lo.truth+up.truth)/2
    print("repro: midpoint of centers minus psi", float(((lo.estimate+up.estimate)/2-d.psi).abs().max()))
    d["err"]=(d.psi-d.theta)/d.se; d["cov"]=(d.err.abs()<=norm.ppf(.975))
    for lab,g in [("experimental",d[d.support=="experimental"]),("supported",d[d.support=="supported"]),("n1<=60",d[(d.n1<=60)]),("n1==0",d[d.n1==0]),("all",d)]:
        if len(g)==0: continue
        e=g.psi-g.theta
        print(z,lab,len(g),"psi cov",cp(int(g["cov"].sum()),len(g)),"SE/SD",round(np.sqrt((g.se**2).mean())/e.std(),3) if len(g)>2 else "","bias/SD",round(e.mean()/e.std(),3))
        for nm,x in (("lower",lo),("upper",up)):
            x=x.loc[g.index]; y=x[x.withheld==0]; print("    ",nm,"withheld",int((x.withheld!=0).sum()),"two-sided",cp(int(y.covered.sum()),len(y)),"one-sided",cp(int(y.limit_covers.sum()),len(y)))
print("---- z1 by n1 decile")
d["b"]=pd.qcut(d.n1,10,duplicates="drop")
for b,g in d.groupby("b",observed=True):
    e=g.psi-g.theta; print(b,len(g),"cov",round(g["cov"].mean(),3),"bias/SD",round(e.mean()/ (d.psi-d.theta).std(),2),"SE/SD",round(g.se.mean()/e.std(),3),"labelled",(g.support=="experimental").sum())
d[["n1","old","pool","support","psi","se","theta"]].to_pickle("/tmp/z1.pkl")
