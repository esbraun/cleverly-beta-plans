import pandas as pd,numpy as np,ast
s=pd.read_pickle("/tmp/s5.pkl"); 
r=s.recs.map(ast.literal_eval)
# recs: per level in fit order (z0,z1)
s["rec"]=[x[0] if l=="z0" else x[len(x)//2] for x,l in zip(r,s.label)]
s["nrec"]=r.map(len)
for k,j in zip(["old","pool","n1","nf","share1"],range(5)): s[k]=s.rec.map(lambda t:t[j])
print(s.nrec.unique()); print(s.groupby(["label","support"])[["old","pool","n1","nf","share1"]].describe(percentiles=[.5]).T.to_string())
p=pd.read_parquet("tests/canonical/learned_rule_ovb_limits/property-replicates.parquet")
print(p.columns.tolist()); q=p[p.cell.str.startswith("S5")]; print(q.groupby(["property","cell"]).size())
s.to_pickle("/tmp/s5b.pkl")
