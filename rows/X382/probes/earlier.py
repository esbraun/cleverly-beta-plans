"""Certify node one by design support, replay every uncovered column."""
from pathlib import Path
from time import process_time
import warnings
import numpy as np
import pandas as pd
from tests.studies import replicate_weight_ltmle as s
from cleverly.longitudinal import sequential as seq
import sys
warnings.simplefilter("ignore")
c=s.CELLS["L31"]
pilot="--pilot" in sys.argv
stream="pilot" if pilot else "property"
if pilot:
    sys.argv.remove("--pilot")
    r=pd.read_csv(s.PILOT_DIR/"pilot-rows.csv.gz",usecols=["cell","replicate"])
else:
    r=pd.read_parquet(s.STUDY.artifacts/"property-replicates.parquet",columns=["cell","replicate"])
keys=[sorted(r.replicate[r.cell==s.cell_name(c.name,a)]) for a in s.REFIT]
assert keys[0]==keys[1]==list(range(800 if pilot else 5600))
start=process_time()
def screen(i):
    d=s.draw(c,s.draw_seed(c.name,i,stream))
    if pilot:
        assert (d.wt>0).all()
        for arm in (0,1):
            follow=(d.A1.values==arm)&(d.A2.values==arm)
            u,idx=np.unique(d.psu,return_index=True)
            layers=d.st.values[idx]
            live=np.column_stack([fn(u,layers) for fn in (s.designs.brr,s.designs.jkn)])>0
            for y in (0,1):
                assert (np.bincount(d.psu.values[follow&(d.Y.values==y)],minlength=62)@live>0).all()
    g,j=np.unique(d.psu,return_index=True)
    st=d.st.values[j]
    keep=s.designs.brr(g,st)>0
    a,w,v,b,l=d[["A1","W","V","S","L1"]].values.astype(int).T
    bins=16*a+8*w+4*v+2*b+l
    counts=np.bincount(62*bins+d.psu.values,minlength=32*62).reshape(32,62)
    present=counts.sum(1)[:,None]
    left=np.column_stack((counts@keep,present-counts))
    return np.flatnonzero(((left==0)&(present>0)).any(0))
if len(sys.argv)==1:
    total=0
    for i in keys[0]:
        total+=len(screen(i))
        if i in (99,999,5599):
            print(i+1,total,process_time()-start,flush=True)
else:
    lo,hi=map(int,sys.argv[1:])
    path=Path(__file__).with_name(f"{stream}-{lo}.txt" if pilot else f"columns-{lo}.txt")
    done={int(line.split()[0]) for line in path.read_text().splitlines()} if path.exists() else set()
    orig=seq.constant_target
    def compare(y,m):
        global checks
        a=orig(y,m)
        b=orig(y,m&(data.weights>0))
        checks+=1
        if a!=b:
            raise AssertionError((i,k,a,b))
        return a
    seq.constant_target=compare
    for i in keys[0][lo:hi]:
        if i in done: continue
        columns=screen(i)
        checks=fail=0
        if len(columns):
            seed=s.draw_seed(c.name,i,stream)
            built=s.build_designs(s.draw(c,seed))
            cache={}
            for k in columns:
                typ="BRR" if k<32 else "JKn"
                if typ not in cache: cache[typ]=s.longitudinal_data(built,typ)
                data=cache[typ].with_replicate_weights(int(k if k<32 else k-32))
                try: s.estimator(seed).fit(data)
                except (ValueError,RuntimeError) as e:
                    fail+=1
                    print(i,k,type(e).__name__,str(e)[:80],flush=True)
        with path.open("a",newline="\n") as f:
            print(i,sum(int(k<32) for k in columns),sum(int(k>=32) for k in columns),checks,fail,round(process_time()-start,4),file=f)
