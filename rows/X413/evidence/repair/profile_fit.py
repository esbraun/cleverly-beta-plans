"""Counterbalance order within pairs and use CPU time on the review fixture."""
import check
from pathlib import Path
import time
import numpy as np
src=(Path(__file__).resolve().parents[1]/'build-review-2'/'small.py').read_text()
exec(src.split('on();off();')[0])
import cProfile,pstats
on()
pairs=[]
for fn in on,off:
    p=cProfile.Profile()
    p.enable()
    for i in range(6): fn()
    p.disable()
    pairs.append({(Path(k[0]).name,k[-1]):(v[3]/.006,v[2]/.006,v[1]/6) for k,v in pstats.Stats(p).stats.items()})
for key,(t,s,n) in sorted(pairs[0].items(),key=lambda item:-item[1][0]):
    u,v,m=pairs[1].get(key,(0,0,0))
    if (t-u>0.4 and n!=m) or 'readings' in key[0]: print(key,*np.round([t,u,s,v,n,m],2))
