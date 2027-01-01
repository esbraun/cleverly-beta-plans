from pathlib import Path
import pandas as pd
p=Path(__file__).resolve().parents[2]/"probes"
x=pd.read_parquet("tests/canonical/learned_rule_fold_covariance/property-replicates.parquet",columns=["property","cell","replicate","covered"])
a=pd.read_csv(p/"attacks.csv").fillna("")
a=a.iloc[a.index[a.setting=="settled"][0]:]
for r in pd.read_csv(p/"per-tag.csv").query("held>0").itertuples():
    setting,tag=r.cell.split("__")[:2]
    indices=a.loc[(a.setting==setting)&a.held.str.split().map(lambda tags: tag in tags),"i"]
    y=x.loc[(x.property==r.family)&(x.cell==r.cell)&x.replicate.isin(indices)]
    print(r.cell,len(y),int(y.covered.sum()),r.held,r.old-r.hits)
