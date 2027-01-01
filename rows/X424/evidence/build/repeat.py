import surface as x
from surface import s
from cleverly.inference import _hidden as h
from unittest.mock import patch
from contextlib import nullcontext
for mode in ['slope','surface']:
    if hasattr(h,'_ratio_reach'):
        ctx=patch.object(h,'_ratio_reach',return_value=0.) if mode=='slope' else nullcontext()
    else:
        ctx=x.candidate() if mode=='surface' else nullcontext()
    with ctx:
        f=s.fit('few',5,'repeat')[0]
        e=f['paf']
        print(mode,e.psi,e.std_error,e.variance,e._added)
        print("old leverage",((e.variance-e._split_base)*e.leverage.multiplier+e._split_base)**.5)
        for r in f.repeats:
            p=r.estimates['paf']
            print(p.psi,p.variance,p._added,p._contrast.bound)
