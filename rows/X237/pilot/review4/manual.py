"""Expanded outcome columns of the studies the sweep could not call: d on the fit itself, via classify."""
import warnings; warnings.simplefilter("ignore")
import sys; sys.path.insert(0,"."); sys.path.insert(0,"/tmp/x237-review4")
import collections,importlib,time,inspect
import sweep as W, cleverly._support as S
from tests.studies.evidence import registry as g
from sklearn.pipeline import Pipeline
import tests.parallel
want="projection-compositions projection-methods option-stopping-point option-treatment-adjustment option-outcome-by-arm option-patience policy-point-mtp vector-mtp point-mtp-tuning categorical-incremental known-score-att drtmle-one-wrong ctmle-oat-per-arm-parametric ctmle-oat-per-arm-parametric-extensions canonical-ctmle-sequences composite-missing-drtmle known-treatment-mechanism-drtmle full-refit-bootstrap-and-derived-contrasts two-phase-tmle case-control-known-prevalence learned-rule-in-sample learned-rule-optimal-compositions".split()
class Stop(BaseException): pass
for s in g.registered():
    if s.slug not in want: continue
    m=importlib.import_module(s.runner_module); W.patch(); W.LOG.clear(); t=time.time()
    try:
        kw={k:v for k,v in dict(replicates=1,n=s.n,n_jobs=1).items() if k in inspect.signature(m.draw_and_fit).parameters}
        m.draw_and_fit(**kw)
        note=""
    except BaseException as e: note=repr(e)[:150]
    for x in dict.fromkeys((str(x[0]),*(x[1:4] if x[0]!="ERR" else x[1:2]),*( [round(x[4]) if x[4]==x[4] else None,round(x[5],4),x[6],x[7]] if x[0]!="ERR" else [])) for x in W.LOG): print(s.slug,x)
    print("   ",s.slug,"%.0fs"%(time.time()-t),note,flush=True)
