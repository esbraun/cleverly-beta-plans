"""Same two-response construction as oracle.py. Vary both finite reaches."""
from unittest.mock import patch
import numpy as np
import replay as r
import oracle as a

original=r.fix.cuts
def known(*args):
    idx,k,v,q=original(*args)
    y=args[1][idx]
    counts=np.cumsum(np.isfinite(y))[k]
    return idx,k,v,np.where((v==1)&(counts==2),.82,q)

with patch.object(r.fix,'cuts',known),patch.object(a._hidden,'_reach',a.known):
    print('truth',r.trial(a.f,[2.]).to_string(index=False))
print('full',r.trial(a.f,[2.]).to_string(index=False))
