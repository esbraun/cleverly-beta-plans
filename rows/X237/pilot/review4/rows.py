import warnings; warnings.simplefilter("ignore")
import cleverly._support_rows as R, pandas as pd, pathlib, collections
ev=collections.OrderedDict()
for r in R.POINT_ROWS:
    k=r.key
    if "in_sample" not in str(k.splitting): continue
    print(r.id, k.engine, k.outcome, k.treatment, "| dep",k.dependence,"| w",getattr(k,"weights",None),"| miss",k.missing,"|",r.evidence, r.cells[:5])
    for e in r.evidence: ev.setdefault(e,[]).append(r.id)
print(len(ev))
for e in ev:
    p=pathlib.Path("tests/canonical")/e.replace("-","_")/"properties.csv"
    if not p.exists(): print("--",e,"none"); continue
    d=pd.read_csv(p); c=[x for x in d.columns if x in("n","n_obs","sample_size","n_clusters")]
    print("--",e,{x:sorted(d[x].dropna().unique())[:12] for x in c} or list(d.columns)[:12])
