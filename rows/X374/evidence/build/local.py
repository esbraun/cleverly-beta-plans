"""Check every bounded call on exactly the inputs it received. Run beside base and tmle."""
import ast, dataclasses as dc, warnings
from pathlib import Path
import numpy as np
from cleverly.fluctuation import iterative as it
from unittest.mock import patch
source=Path("base/src/cleverly/fluctuation/iterative.py").read_text()
name="_solve_fluctuation_bounded"
node=next(n for n in ast.parse(source).body if getattr(n,"name",None)==name)
namespace={}
exec("from __future__ import annotations\n"+ast.get_source_segment(source,node),vars(it),namespace)
old=namespace[name]
new=getattr(it,name)
calls=[]
def checked(y,q,h,w,mask,**kw):
    result=new(y,q,h,w,mask,**kw)
    args=(y,q,h,w,mask)
    opts=kw|dict(warn=False)
    baseline=old(*args,**opts)
    last=old(*args,**(opts|dict(iterate="last")))
    if h.free_basis and kw["iterate"]=="best" and last.converged:
        expected=dc.replace(last,best_iterate=last.n_iter)
    else:
        expected=baseline
    np.testing.assert_equal(dc.asdict(result),dc.asdict(expected))
    calls.append((len(y),result.best_iterate,result.n_iter,result.failure,baseline.best_iterate))
    return result
def monitor():
    return patch.object(it,name,checked)

def reference(y,q,h,w,mask,**kw):
    args=(y,q,h,w,mask)
    last=old(*args,**(kw|dict(iterate="last",warn=False)))
    if kw["stopping"]=="relative":
        rows=np.ones(len(y),bool) if mask is None else mask
        basis=it.FreeBasis(y,q.started(kw["floor"]),h,w,rows,target_weights=kw["target_weights"])
        met=basis.state(last.targeted).statistic<=kw["tol"]
    else:
        met=last.rule_ratio<=1
    if met:
        return dc.replace(last,best_iterate=last.n_iter)
    fallback=old(*args,**kw)
    print("unsolved fallback",fallback.best_iterate,last.n_iter,fallback.failure)
    return fallback
