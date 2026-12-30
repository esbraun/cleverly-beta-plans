"""Fit the first case of every support row with a yes/no outcome and list each unclustered difference with an interval: its label, the means it records and their policy records."""
import sys,warnings,signal,json,traceback; warnings.filterwarnings('ignore'); sys.path.insert(0,'.')
from multiprocessing import get_context
def fit(i):
    import warnings; warnings.filterwarnings('ignore')
    from tests.studies import support_cases as s
    from cleverly.estimators import TMLE
    import importlib
    seq=importlib.import_module('cleverly.longitudinal.estimator')._SequentialEstimator
    case=s.CASES[i]; signal.signal(signal.SIGALRM,lambda *a:(_ for _ in ()).throw(TimeoutError())); signal.alarm(60)
    try:
        got=None; err=''
        for engine in (seq,TMLE):
            def at(self,data,*a,**k): raise s._Stopped((self,data,a,k))
            try: got=s._run_until(case,engine,'fit',at); break
            except TimeoutError: raise
            except BaseException as x: err=type(x).__name__+str(x)[:80]
        if got is None:
            try: b=case.build()
            except TimeoutError: raise
            except BaseException as x: return case.row,case.cell,'NOFIT '+err+str(x)[:60],[]
            if not isinstance(b,tuple): return case.row,case.cell,'NOFIT '+err,[]
            e0,d0,names=b
            if hasattr(e0,'estimands'):
                import copy; e0=copy.copy(e0); e0.estimands=tuple(names)
            got=(e0,d0,(),{})
        e,d,a,k=got; r=e.fit(d,*a,**k)
        if hasattr(r,'single') and not hasattr(r,'estimates'):
            r=r.single()
        out=[]
        for n,x in r.estimates.items():
            if x.scale!='difference' or not x.supplies_inference: continue
            rec=None if x.components is None else [c._record is not None for c in x.components]
            out.append((n,x.support.label,x.outcome_family,x.bounds,x.n_clusters<x.n,rec,x.interval_scale,x.reference_df is not None or x.curve_t_reference,x.transform is not None))
        return case.row,case.cell,'ok '+type(e).__name__+' rep%s'%getattr(e,'repeats',1),out
    except TimeoutError: return case.row,case.cell,'TIMEOUT',[]
    except BaseException as x: return case.row,case.cell,'ERR '+type(x).__name__+' '+str(x)[:120],[]
    finally: signal.alarm(0)
if __name__=='__main__':
    from tests.studies import support_cases as s
    seen={};
    for i,c in enumerate(s.CASES): seen.setdefault(c.row,i)
    todo=[seen[r] for r in json.load(open('/tmp/keep.json')) if r in seen] if sys.argv[2:]==['KEEP'] else list(seen.values()) if len(sys.argv)<2 else [i for r,i in seen.items() if r.startswith(tuple(sys.argv[2:]))]
    with get_context('spawn').Pool(4,maxtasksperchild=12) as P, open(sys.argv[1] if len(sys.argv)>1 else '/tmp/scan.jsonl','w') as f:
        for x in P.imap_unordered(fit,todo): f.write(json.dumps(x)+'\n'); f.flush()
