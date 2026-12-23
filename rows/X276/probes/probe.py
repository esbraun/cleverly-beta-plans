import sys, warnings
sys.path.insert(0,'/home/user/cleverly-tmle')
import numpy as np
from sklearn.linear_model import LogisticRegression as LR
from cleverly.longitudinal import LTMLE, SurvivalDRTMLE, LongitudinalData
from tests.unit.test_survival_drtmle import sample_frame
import tests.unit.test_survival_drtmle as T
ARMS={"a1":1,"a0":0}
def data(n,seed,known):
    f=sample_frame(n,seed,known=known)
    if known: print([c for c in f.columns])
    kw={}
    if known:
        t=[c for c in f if c.startswith('p')or'ret' in c.lower() or 'g' in c.lower()]
    return f
def fit(kind,d,**kw):
    b=dict(reference="a0",outcome_learner=LR(),treatment_learner=LR(),censoring_learner=LR(),n_folds=10,random_state=0,horizons=[5.0],max_iter=200)|kw
    if kind=="native": return LTMLE(ARMS,survival_model="hazard",simultaneous=False,**b).fit(d)
    return SurvivalDRTMLE(ARMS,guard=() if kind=="empty" else ("Q","g"),**b).fit(d)
def show(tag,r):
    for k,e in r.estimates.items():
        s=e.support
        print(tag,k,f"{e.psi:.6f} {e.std_error if hasattr(e,'std_error') else ''}",e.ci and tuple(round(x,5) for x in e.ci), s.status if hasattr(s,'status') else s, getattr(s,'row',None), e.inference_status if hasattr(e,'inference_status') else '')
if __name__=="__main__":
    import inspect
    n=int(sys.argv[1]); known=sys.argv[2]=="known"
    print(inspect.getsource(T.sampled) if hasattr(T,'sampled') else '') if n==0 else None
    f=sample_frame(n,90431,known=known)
    cols=dict(time="time",event="event",treatment="A",baseline=["W1","W2"])
    if known:
        print(list(f.columns))
        cols|=T.KNOWN if hasattr(T,'KNOWN') else {}
    if known:
        import tests.unit.test_known_node_support_keys as K
    d=LongitudinalData.from_time_to_event(f,**cols) if not known else T.panel(f,known=True) if hasattr(T,'panel') else None
    for kind in ("native","empty","default"):
        with warnings.catch_warnings(record=True) as w:
            warnings.simplefilter("always"); r=fit(kind,d)
        show(kind,r); print("  drift",r.drift is not None,"status",r.inference_status,"warn",len(w)); 
        print("  ",[l for l in str(r.summary()).splitlines() if 'ethod' in l or 'DR-TMLE' in l or 'drift' in l][:4])
