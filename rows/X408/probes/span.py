"""Directional screen on sparse contributions. H columns, row index j.
A separate Boolean marks full. Include zero for observed survivors."""
import numpy as np

def decide(groups):
    gap=width=0.
    for group in groups:
        (full,seen),_,_,_=group[0]
        v=np.zeros(seen.shape)
        size=np.zeros_like(v)
        for _,j,h,b in group:
            v[j,:h]+=b
            size[j,:h]+=abs(b)
        v[abs(v)<=1e-6*size]=0
        a=v[seen]
        if not full: a=np.r_[a,0.]
        if not a.size: continue
        lo,hi=min(a),max(a)
        width=max(width,hi-lo)
        if full:
            gap=max(gap,lo,-hi)
    return gap>0 and width < (1-1e-6)*gap
