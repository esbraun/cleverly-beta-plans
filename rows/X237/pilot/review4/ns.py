import warnings; warnings.simplefilter("ignore")
import sys; sys.path.insert(0,".")
import pandas as pd, importlib
from tests.studies.evidence import registry as g
print([n for n in dir(g) if not n.startswith("_")])
recs=g.registered()
slugs=set(l[3:].split(" ")[0] for l in open("/tmp/x237-review4/rows.txt") if l.startswith("-- "))
recs=recs.values() if hasattr(recs,"values") else recs
seen=set()
for s in recs:
    slug=getattr(s,"slug",None)
    if slug not in slugs: continue
    seen.add(slug)
    out={}
    root=next((getattr(s,a) for a in ('artifact_dir','artifacts','directory','path') if hasattr(s,a)),None)
    root=g.ROOT/str(root)
    f=list(root.glob("prop*.csv"))
    for p in f:
        d=pd.read_csv(p)
        for c in d.columns:
            if c in("n","n_obs","sample_size"): out[p.name]=sorted(set(d[c].dropna().astype(int)))
    print(slug, s.runner_module, s.properties_module, "PRIMARY", s.n if hasattr(s,"n") else "", out)
print("unseen",slugs-seen)
