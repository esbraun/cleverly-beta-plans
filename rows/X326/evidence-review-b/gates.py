"""Recompute the stronger checks (97.5% ceiling, coverage inside the scope) from committed files."""
import sys, numpy as np, pandas as pd
from scipy.stats import beta
root, parquet = sys.argv[1], sys.argv[2]
def cp(k,n,a=.01): return (beta.ppf(a/2,k,n-k+1) if k else 0., beta.ppf(1-a/2,k+1,n-k) if k<n else 1.)
t=pd.read_csv(root+"/tests/canonical/ovb_limit_plain/properties.csv")
print(t.columns.tolist())
u=t[(t.property=="upper_level_coverage")]
g=u[u.role=="positive"]
print("97.5: coverage",g.coverage.min(),g.coverage.max(),"ci upper max",g.coverage_ci_upper.max(),"mean",g.coverage.mean())
print(g.groupby(g.cell.str.split('_').str[0]).coverage.agg(['min','max']))
import pyarrow.parquet as pq
print(pq.ParquetFile(parquet).schema_arrow.names)
d=pd.read_parquet(parquet,columns=["cell","replicate","covered","covered_975","covered_995","in_scope","withheld","role","estimate","std_error","truth","scope_fault"])
rep=d[d.withheld==0]
out=[]
for c,x in rep.groupby("cell"):
    i=x.in_scope==1
    r=dict(cell=c,role=x.role.iloc[0],n=len(x),nin=int(i.sum()))
    for L,f in((95,"covered"),(975,"covered_975")):
        k=int(x[f][i].sum()); lo,hi=cp(k,int(i.sum())); r|={f"in{L}":k/i.sum(),f"in{L}_lo":lo,f"in{L}_hi":hi}
        if (~i).any(): r[f"out{L}"]=x[f][~i].mean()
    out.append(r)
o=pd.DataFrame(out); o.to_csv("data/inscope.csv",index=False)
p=o[o.role=="positive"]
print(len(p),p[["in95","in95_lo","in95_hi","in975","in975_lo","in975_hi"]].agg(['min','max']))
print("least in-scope share",(p.nin/p.n).min())
print(p.sort_values("in95").head(4)); 
q=p.dropna(subset=["out95"]); w=(q.n-q.nin); print("out of scope pooled coverage",(q.out95*w).sum()/w.sum(),(q.out975*w).sum()/w.sum(),"fits",w.sum()); print(((q.n-q.nin)/q.n).max())
for n in (20000,24000,60000):
    print(n,"97.5 ceiling .99: widest passing coverage", max(k/n for k in range(int(.985*n),n+1) if cp(k,n)[1]<.99))
