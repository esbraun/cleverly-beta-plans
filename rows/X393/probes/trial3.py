"""Adapt the two worker returns in memory, leaving the variance functions intact."""
import inspect,textwrap
from check3 import mark
import cleverly.longitudinal.estimator as E
from cleverly.exceptions import DataWarning

def install():
    for name,code in [("_jackknife","code"),("_replicate_refit","r")]:
        src=textwrap.dedent(inspect.getsource(getattr(E._SequentialEstimator,name)))
        guard="True" if code=="code" else "rw.rscales[r]>0"
        src=src.replace('return '+code+', None,','return None, '+code+', None,')
        src=src.replace('return '+code+', dict(result.estimates)',
            'return (mark(result) if '+guard+' else None), '+code+', dict(result.estimates)')
        src=src.replace("refits = map_parallel","batch = map_parallel")
        src=src.replace("    out = ","    refits = [(i,v,s) for _,i,v,s in batch]\n    out = ",1)
        src=src.replace("    return out", """    hits = [(i,m) for m,i,_,_ in batch if m]
    if hits:
        _warn(f"Bounded variance refits {len(hits)} first {hits[0]}",DataWarning,stacklevel=3)
    return out""")
        ns=dict(vars(E),mark=mark,DataWarning=DataWarning)
        exec("from __future__ import annotations\n"+src,ns)
        setattr(E._SequentialEstimator,name,ns[name])
