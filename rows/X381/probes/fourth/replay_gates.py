"""Replays against the committed property rows, by key, and the study's own verdicts on the
replaced rows.  argv: prefix.  Run in a tree with the study's rows."""
import sys,glob,pickle,numpy as np,pandas as pd
from tests.studies import score_assessment_properties as pr
from tests.canonical import __path__ as c
R={k:v for f in glob.glob(sys.argv[1]+".[0-9]") for k,v in pickle.load(open(f,"rb")).items()}
old=pd.read_parquet(c[0]+"/score_assessment/property-replicates.parquet").reset_index(drop=True)
key=["property","cell","replicate"]
assert not old.duplicated(key).any()
bad=[(k,v[0]) for k,v in R.items() if v[1] is None]
new=pd.DataFrame([r|{"group":k[0]} for k,v in R.items() if v[1] is not None for r in v[0]])
m=new.merge(old,on=key,how="left",suffixes=("","_old"),indicator=True)
assert (m._merge=="both").all() and not new.duplicated(key).any()
se=np.where(m.std_error_old>0,m.std_error_old,1.)
m["move"]=abs(m.estimate-m.estimate_old)/se; m["se_move"]=abs(m.std_error-m.std_error_old)/se
m["flip"]=(m.covered!=m.covered_old)|(m.rejected.fillna(-1)!=m.rejected_old.fillna(-1))
thin=pd.Series({k:v[1]["reduced"] for k,v in R.items() if v[1] is not None})
out=pd.Series({k:v[1]["out_of_span"] for k,v in R.items() if v[1] is not None})
print("refits",len(R),"failed",len(bad),bad[:5],"rows",len(m))
for g,b in m.groupby("group",sort=False):
    t,o=thin[g],out[g]; full=b.replicate.map(t)==0
    print(f"{g:18s} fits {len(t):6d} rows {len(b):6d} | full span max estimate move {b.move[full].max():.1e} SE, SE move {b.se_move[full].max():.1e} | dropped {int((t>0).sum())}: max move {b.move[~full].max() if (~full).any() else 0:.4f}, out of span {o[t>0].min() if (t>0).any() else 0:.0e}..{o[t>0].max() if (t>0).any() else 0:.0e} | cells with a changed row {sorted(set(b.cell[b.flip]))} {int(b.flip.sum())}")
if len(sys.argv)>2:
    at=old.set_index(key).copy(); n=new.set_index(key)
    for col in ("estimate","std_error","covered","rejected"): at.loc[n.index,col]=n[col].astype(at[col].dtype)
    a=pr.summarize_properties(old); b=pr.summarize_properties(at.reset_index()[old.columns])
    a,b=(x.set_index(["property","cell"]) for x in (a,b)); b=b.loc[a.index]
    bools=[x for x in a.columns if a[x].dtype==bool or a[x].dropna().isin([True,False]).all() and len(a[x].dropna())]
    d=(a[bools].astype(object)!=b[bools].astype(object))&~(a[bools].isna()&b[bools].isna())
    print("cells",len(a),"verdict columns",bools,"changed verdicts",int(d.to_numpy().sum())); print(d[d.any(axis=1)])
    for x in ("coverage","se_ratio","standardized_bias"): print(x,"largest change",np.nanmax(abs(a[x]-b[x])))
