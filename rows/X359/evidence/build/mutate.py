"""Mutate one live definition at a time and restore all its imported bindings."""
import sys,inspect, warnings
from pathlib import Path
import cleverly
print(Path(cleverly.__file__).resolve().relative_to(Path.cwd()))
from tests.unit import test_drtmle_projection_once as t
from tests.conftest import _first_order_curves
from cleverly.inference import influence as i
from cleverly.estimators import reduced as r, targeting as a
import importlib
m=importlib.import_module("cleverly.estimators.tmle")

def mutant(fn,changes):
    import textwrap
    source=textwrap.dedent(inspect.getsource(fn))
    for before,after in changes:
        assert before in source
        source=source.replace(before,after,1)
    table={}
    exec("from __future__ import annotations\n"+source, fn.__globals__,table)
    return table[fn.__name__]

def run(label,fn,changes,check):
    obj=m.TMLE if fn==m.TMLE._solve_reduction else None
    copies=[obj] if obj else [mod for mod in tuple(sys.modules.values()) if mod and vars(mod).get(fn.__name__) is fn]
    alt=mutant(fn,changes)
    orig=a._reduction_submodel
    if label=='alternation':
        from dataclasses import replace
        a._reduction_submodel=lambda *args,**kw:replace(orig(*args,**kw),free_basis=False)
    try:
        for mod in copies:
            setattr(mod,fn.__name__,alt)
        with _first_order_curves(), warnings.catch_warnings():
            warnings.simplefilter("ignore")
            check()
    except Exception as e:
        import traceback
        print(label,type(e).__name__,str(e)[:140],traceback.extract_tb(e.__traceback__)[-1].line)
    else:
        print(label,"SURVIVED")
    finally:
        for mod in copies:
            setattr(mod,fn.__name__,fn)
        a._reduction_submodel=orig
        assert all(getattr(mod,fn.__name__) is fn for mod in copies)

f=i.effect_modification_coefficients
point=("if corrects_point:","if False:")
curve=("if corrections is not None:","if False:")
run("both",f,[point,curve],t.test_declared_reference)
run("arm",f,[("corrections[treated] -","corrections[treated] +"),("np.asarray(corrections[model.pair[1]]","-np.asarray(corrections[model.pair[1]]")],t.test_declared_reference)
run("units",f,[("correction = scaler.unscale_influence(","correction = (")],t.test_declared_reference)
for name,c in [("point",point),("curve",curve)]:
    run(name,f,[c],t.test_wrong_reduction)
for name,where,expr in [("direct",.8,"x"),("range",.65,"np.clip(x,grid[0],grid[-1])")]:
    run(name,r.fit_reduced,[("np.where(x - lo <= hi - x, lo, hi)",expr)],lambda: t.test_nearest(where))
run("clip target",r.fit_reduced,[("term_values.append(values)","z=target if weight is None else target*weight; term_values.append(np.clip(values,z[eligible].min(),z[eligible].max()))")],lambda:t.test_recoding(False))
run("span",a.span_basis,[("return basis, back","return columns, np.eye(columns.shape[1])")],lambda:t.test_estimated_reference("cubic"))
run("alternation",m.TMLE._solve_reduction,[('if group == "effect_modification":','if False:')],lambda:t.test_stability(False,t.BOTH))
run("omit size",a.span_basis,[("scale > 1e-12 * sizes","scale > 0")],lambda:t.test_span_separates_roundoff_from_signal(98.2,0.9,-1e-6))
