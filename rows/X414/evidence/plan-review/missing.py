"""Shown estimates of the 253 kinds whose final reading (clusters, tail, deciding rows) gives a caution they do not carry. python missing.py SHARD SHARDS"""
import os,sys,warnings
os.environ["OMP_NUM_THREADS"]="1"; sys.path[:0]=["src","."]; warnings.simplefilter("ignore")
from dataclasses import replace
from tests.unit._capability_sweep_support import KINDS
from cleverly.inference._readings import design
i,k=map(int,sys.argv[1:])
for j,(name,kind) in enumerate(KINDS.items()):
    if j%k!=i: continue
    try: r=kind.fit()
    except Exception: continue
    data=getattr(r,"data",None); fam=getattr(data,"family",None); lon="ongitudinal" in type(r).__name__
    for n,e in (getattr(r,"estimates",None) or {}).items():
        if not e.supplies_inference: continue
        new=design(replace(e,cautions=()),getattr(data,"cluster",None),fam=="binomial",longitudinal=lon).cautions
        gone=[(c.code,c.where,None if c.count is None else round(c.count,2),c.line) for c in new if c.code not in {q.code for q in e.cautions}]
        if gone: print(type(r).__name__,name,n,fam,e.inference,gone,flush=True)
