"""Replay the committed L31 keys. Count both outcome classes per positive arm."""
from time import process_time
import numpy as np
import pandas as pd
from tests.studies import replicate_weight_ltmle as s

t = process_time()
c = s.CELLS["L31"]
rows = pd.read_parquet(s.STUDY.artifacts / "property-replicates.parquet",
                       columns=["cell","replicate","failed_refits"])
keys = []
for arm in s.REFIT:
    r = rows[rows.cell == s.cell_name(c.name, arm)]
    keys.append(sorted(r.replicate))
    print(arm,len(r),r.failed_refits.sum(),flush=True)
assert keys[0] == keys[1] == list(range(5600))
mins = np.full(94, 2480)
changed = np.zeros(94, dtype=int)
for i in keys[0]:
    d = s.draw(c, s.draw_seed(c.name,i))
    assert (d.wt > 0).all()
    psu = d.psu.to_numpy()
    if not i:
        g, first = np.unique(psu,return_index=True)
        st = d.st.values[first]
        keep = np.column_stack([f(g,st) for f in (s.designs.brr,s.designs.jkn)]) > 0
    assert np.array_equal(st[psu],d.st.values)
    counts = np.stack([np.bincount(psu[(d.A1.values==a)&(d.A2.values==a)&
                                       (d.Y.values==y)], minlength=62)
                       for a in (0,1) for y in (0,1)])
    assert np.all(counts.sum(axis=1)>0)
    least = (counts @ keep).min(axis=0)
    mins = np.minimum(mins,least)
    changed += least == 0
    if i==99:
        print("100 draw CPU s",process_time()-t,flush=True)
for name,k in [("BRR",slice(32)),("JKn",slice(32,None))]:
    print(name, changed[k].sum(), "/", len(keys[0])*len(mins[k]), "minimum", mins[k].min())
print("CPU s",process_time()-t)
