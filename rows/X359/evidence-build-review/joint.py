"""Joint pass probability of the declared run, from probes of the new code. Run from the study checkout."""
import glob, numpy as np, pandas as pd
from scipy import stats
from tests.studies import projection_methods as s, projection_methods_pilot as p, repeated_sizing as rs
D="/home/user/runs/rev/"; M=s.STUDY.margins
probe=pd.read_parquet("tests/studies/projection_methods_probes.parquet"); probe=probe[probe.version=="one_pass"]
def old(mode): q=probe[probe["mode"]==mode]; return pd.DataFrame({"i":q.replicate,"term":q.term,"err":q.estimate-q.truth,"se":q.plugin_std_error})
def new(pat): return [pd.read_csv(f)[["i","term","err","se"]] for f in glob.glob(D+pat)]
def b(e): x=e.mean()/e.std(ddof=1); return x,((1+x*x/2)/len(e))**.5
out={}
glm=pd.concat([old("glm4k_probe"),*new("rungs3/dr_glm_4k-0.csv")]); assert not glm.duplicated(["i","term"]).any()
rng=np.random.default_rng(1)
for t in s.TERMS:
    q=glm[glm.term==t]; e,w=q.err.to_numpy(),q.se.to_numpy(); r=w.mean()/e.std(ddof=1); n=len(e)
    k=[(lambda i:w[i].mean()/e[i].std(ddof=1))(rng.integers(0,n,n)) for _ in range(1000)]; sd=np.std(k); bb=b(e)
    print("dr_glm",t,n,"ratio",round(r,4),"+-",round(sd,4),"k",round(sd*n**.5/r,3),"bias",np.round(bb,3),"cov",(abs(e)<1.96*w).mean())
    g=np.linspace(r-6*sd,r+6*sd,2001); wt=stats.norm.pdf(g,r,sd); f=s.conservative_pass_probability if t=="(intercept)" else s.sanity_pass_probability
    out["dr_glm "+t]=float((wt*[f(x,17600) for x in g]).sum()/wt.sum())
a=pd.concat(new("rungs/dr_slow_4k-*.csv")+new("rungs2/dr_slow_4k-0.csv")+new("rungs3/dr_slow_4k-0.csv")); c=pd.concat([old("ladder_probe"),*new("rungs2/dr_slow_64k-0.csv"),*new("rungs3/dr_slow_64k-0.csv")])
for d in (a,c): assert not d.duplicated(["i","term"]).any()
for t in s.TERMS:
    x,y=b(a[a.term==t].err),b(c[c.term==t].err); g=abs(y[0])-abs(x[0]); v=((2+x[0]**2/2+y[0]**2/2)/1000)**.5; tot=(v*v+x[1]**2+y[1]**2)**.5
    print("growth",t,len(a)//2,len(c)//2,np.round(x,3),np.round(y,3),round(g,3)); out["growth "+t]=float(stats.norm.cdf((g-2.576*v)/tot))
q=pd.read_csv(D+"rungs3/dr_both_4k-0.csv"); pr=1
for t in s.TERMS:
    x,se=b(q[q.term==t].err); g=np.linspace(x-6*se,x+6*se,801); w=stats.norm.pdf(g,x,se); v=float((w*rs.bias_equivalent_probability(M,abs(g),2400)).sum()/w.sum()); pr*=v; print("dr_both",t,round(x,3),round(se,3),v)
out["dr_both bias"]=pr
import os
if os.path.exists("/home/user/runs/x359/known-pilot.parquet"):
    rows=pd.read_parquet("/home/user/runs/x359/known-pilot.parquet"); S,C=p.summarize(rows); n=int(S.replicates.min()); G=rs.calibration_groups(dict(zip(S.cell,S.se_ratio)),n,p.label_correlations(C)); print(S.to_string())
    out["dr_known arms"]=rs.calibration_family_pass_probability(M,5600,G,rs.heterogeneity_bound(G)); 
    z=S.iloc[0]; out["primary coverage"]=float(rs.coverage_floor_pass_probability(M,2400,z.coverage))
    out["bias rows"]=float(np.prod(rs.bias_equivalent_probability(M,abs(S.standardized_bias.to_numpy())+.04,2400)))
f=pd.read_csv("/home/user/cleverly-tmle/tests/studies/dr_known_three_4k/summary.csv"); q=pd.read_csv("/home/user/cleverly-tmle/tests/studies/dr_known_three_4k/correlations.csv"); out["three arms"]=p.three_size(f,q)[1]
for k,v in out.items(): print(f"{k:20s}{v:.4f}")
print("product",np.prod(list(out.values())), "one minus misses",1-sum(1-v for v in out.values()))
for n in (2000,16000):
    d=pd.read_csv(f"{D}diag{n}.csv")
    for t,q in d.groupby("term"):
        e,w=q.err.to_numpy(),q.se.to_numpy(); m=len(e); k=[(lambda i:w[i].mean()/e[i].std(ddof=1))(rng.integers(0,m,m)) for _ in range(600)]; print("diag",n,t,m,round(w.mean()/e.std(ddof=1),4),"+-",round(np.std(k),4),"cov",round((abs(e)<1.96*w).mean(),4))
