"""Finding 7: one library's thin intervals on the study's samples, saved for comparison.
Usage: f7_draw.py out.pkl first count; run it with each library on the same keys."""
import sys, pickle, warnings, dataclasses
import numpy as np
import cleverly
from cleverly.exceptions import CleverlyError
base = "base" in cleverly.__file__
if not hasattr(__import__("cleverly.longitudinal.structural",fromlist=["x"]),"_Decided"): pass
from tests.studies import snmm_few_rows as study
out={}
def ci(e): return tuple(map(float, e.plugin_interval if not e.supplies_inference else e.ci))
import contextlib
exact = hasattr(study,"residual_designs")
scope = study.residual_designs if exact and not base else (lambda: contextlib.nullcontext({}))
for name in sys.argv[4:]:
    cell=study.CELLS[name]
    for rep in range(int(sys.argv[2]), int(sys.argv[2])+int(sys.argv[3])):
        for att in range(20):
            rng=study.sample_rng(name,rep,att,77)
            frame=study.draw_law(name,rng)
            try:
                with warnings.catch_warnings(), scope() as z:
                    warnings.simplefilter("ignore"); res=study.fit(cell,frame,int(rng.integers(2**31)))
            except CleverlyError: continue
            break
        for short in cell.estimates:
            n=study.ESTIMATES[short]; e=res[n]; t=study.truths(name)[short]
            row=dict(att=att,truth=t,psi=float(e.psi),se=float(e.plugin_std_error),ci=ci(e),shown=e.supplies_inference)
            if not base:
                f=study.former(res,n,frame,*([dict(z)] if exact else [])); row["fse"]=float(f.plugin_std_error)
                f2=dataclasses.replace(f,inference="influence_curve") if not f.supplies_inference else f
                row["fci"]=tuple(map(float,f2.ci))
            row["exact"]=exact; out[name,short,rep]=row
pickle.dump(out,open(sys.argv[1],"wb"))
