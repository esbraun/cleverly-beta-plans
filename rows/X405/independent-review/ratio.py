"""Read F prefix rows: SE ratio over all draws and over shown draws; and the control/ceiling gates under withholding."""
import numpy as np, pandas as pd, pyarrow.dataset as ds
from tests.studies import learned_rule_fold_covariance_properties as f
from tests.studies.evidence.inference import clopper_pearson as cp
from pathlib import Path
P=str(Path(__file__).resolve().parent.parent/"probes")+"/"
a=pd.read_csv(P+"attacks.csv").fillna("")
t=ds.dataset(str(f.STUDY.artifact("property-replicates.parquet")))
print(sorted(t.schema.names))
n={"fold_targeting":600,"levels":600,"strata":600,"no_effect_500_rows":2300}
for s,m in n.items():
    cells=[c.split("/")[1] for c in f.cells_of(s) if "__value" in c]
    x=t.to_table(columns=["property","cell","replicate","estimate","truth","std_error","covered"],filter=ds.field("cell").isin(cells)&(ds.field("replicate")<m)).to_pandas()
    for c,g in x.groupby("cell"):
        tag=c.split("__")[1]; held={int(r.i) for r in a.itertuples() if r.setting==s and tag in r.held.split()}
        h=g.replicate.isin(held); e=g.estimate-g.truth
        r=lambda q:g.std_error[q].mean()/e[q].std(ddof=1)
        full=t.to_table(columns=["std_error","estimate","truth"],filter=ds.field("cell")==c).to_pandas()
        print(c,"n",len(g),"held",h.sum(),"ratio all %.4f shown %.4f"%(r(h==h),r(~h)),"SE held/shown %.3f"%(g.std_error[h].mean()/g.std_error[~h].mean()),"declared run ratio %.4f"%(full.std_error.mean()/(full.estimate-full.truth).std(ddof=1)))
print("floor/ceiling gates: delivered reading")
for N,shown,w,what in[(30000,.94,0,"control F no_effect curve_alone"),(30000,.94,.03,"same"),(8000,.94,.035,"control R covariates_20"),(8000,.985,0,"ceiling .98"),(8000,.985,.01,"same"),(8000,.985,.02,"same")]:
    W=round(N*w); H=round((N-W)*shown); i=cp(H,N,confidence_level=.99); j=cp(H,N-W,confidence_level=.99)
    print(what,N,"shown",shown,"W/N",w,"delivered [%.4f, %.4f]"%(i.low,i.high),"shown [%.4f, %.4f]"%(j.low,j.high),"| <.92:",i.high<.92,j.high<.92,"| within [.92,.98]:",i.low>=.92 and i.high<=.98,j.low>=.92 and j.high<=.98)
