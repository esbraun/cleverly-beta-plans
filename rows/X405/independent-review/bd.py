"""Exceptional-law sibling learned-rule-cvtmle-boundary: first draws of its own primary; count stops."""
import sys,warnings,time
from tests.studies import learned_rule_cvtmle_boundary as m
from tests.studies.evidence import replication as rep
class Done(BaseException): pass
part=int(sys.argv[1])
def one(keys,fit_one,**kw):
    d=kw.get("draw"); T=time.time(); n=0; bad=[]
    for k in list(keys)[part::3]:
        if time.time()-T>85: break
        n+=1
        try: fit_one(k,d(k) if d else None)
        except RuntimeError as e: bad.append((k,str(e)[:70]))
    print("draws",n,"stops",len(bad),bad[:3]); raise Done
rep.fit_replicates=one; warnings.simplefilter("ignore")
try: m.draw_and_fit(replicates=m.STUDY.replicates,n=m.STUDY.n,n_jobs=1)
except Done: pass
