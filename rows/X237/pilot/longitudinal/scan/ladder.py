import json
import pandas as pd
from pathlib import Path
from cleverly._support import registered_rows
from tests.studies.evidence.registry import registered
scan={}
for l in open('/tmp/scan.jsonl'):
    r=json.loads(l); v=[w[0] for w in r['worst'].values()]; scan[r['slug']]=(max(v) if v else None,r['n'],r['err'][:50])
named={}
for r in registered_rows():
    if r.key.kind!="point" and "in_sample" in r.key.splitting:
        for s in r.evidence: named.setdefault(s,[]).append(r.id)
for s in registered():
    if s.slug in named:
        q=[p for p in map(Path,[*map(str,(s.artifact(x) if callable(s.artifact) else x for x in ("properties.csv",)))]) if p.exists()] if callable(s.artifact) else []
        if not q: q=list(Path("tests/canonical").glob(s.slug.replace("-","_")+"/properties.csv"))
        w=scan.get(s.slug)
        if q:
            d=pd.read_csv(q[0]); c=[x for x in d.columns if x in('n','sample_size','n_obs')]
            g=d if 'role' not in d else d[(d.role=='positive')&d.property.astype(str).str.contains('calib|cover|root|simul|infer|refer') if 'property' in d else d.role=='positive']
            ns=sorted(g[c[0]].dropna().unique()) if c else None
            est=None if not(ns and w and w[0]) else round(w[0]*w[1]/ns[0],4)
            print(s.slug,w,"min n",ns and ns[:3],"worst at min n ~",est)
        else: print(s.slug,w,"no properties")
