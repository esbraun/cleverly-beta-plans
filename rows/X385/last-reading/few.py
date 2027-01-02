"""The draws of the cells with a continuous outcome in which a level can hold one row, and their status."""
import json,glob,warnings;warnings.filterwarnings("ignore")
import numpy as np,pandas as pd
from multiprocessing import Pool
from tests.studies import projection_thin_cells as T, projection_thin_cells_law as TL, replicate_thin_projections as R
J=R.CELLS["ltmle_jkn"]; PATHS=((0,0),(1,0),(1,1))
def cnt(f):
    v=f["V"]==1.0; return min(int((v&(f.A1==a)&(f.A2==b)).sum()) for a,b in PATHS)
def jk(x):
    i,k=x; f=R.laws.draw(J.law,R.sample_rng("ltmle_jkn",i,k)); return i,k,cnt(f)
def fit(x):
    n,i,want=x
    for k in range(20):
        if n=="ltmle_jkn": c,L,g=J,R.laws,R.sample_rng(n,i,k)
        else: c,L,g=T.CELLS[n],TL,T.sample_rng(n,i,k)
        f=L.draw(c.law,g)
        if cnt(f)!=want: continue
        r=L.fit(c.law,f); break
    return n,i,cnt(f),[e.inference for e in r.estimates.values()]
def rows(s,c):
    return pd.concat([d[d.cell==c] for d in(pd.read_parquet(f) for f in sorted(glob.glob(f"tests/canonical/{s}/property-replicates*.parquet")))])
if __name__=="__main__":
    with Pool(4) as p:
        todo=[]
        for n in("rows_ltmle","packed_ltmle"):
            g=rows("projection_thin_cells",n+"__V__corrected"); g=g[g.followers<=2]; todo+=[(n,int(i),int(a)) for i,a in zip(g.replicate,g.followers)]
        g=rows("replicate_thin_projections","ltmle_jkn__V__corrected"); assert len(g)==160000
        m=p.map(jk,[(int(i),0) for i in g.replicate],chunksize=500)
        print("jkn fewest",min(x[2] for x in m),np.bincount([x[2] for x in m])[:6])
        todo+=[("ltmle_jkn",i,c) for i,k,c in m if c<=2]
        print(len(todo)); out=p.map(fit,todo)
    json.dump(out,open("/tmp/w/rep/fc/few.json","w"))
    from collections import Counter
    for q,v in sorted(Counter((n,c,tuple(s)) for n,i,c,s in out).items()): print(q,v)
