"""Which estimates carry the sentence on ties, on a copy with held, converge and note.patch. Run in this folder."""
exec(open('draws.py').read().split("for tag")[0])
import cleverly
from cleverly._support import POLICY_TIE as T
P=FittedPolicy("p",fit=step,target="fold_average")
for v in ("influence_curve","jackknife"):
    m=LTMLE([DynamicRegimen("q",(P,)),DynamicRegimen("a",(0,)),DynamicRegimen("b",(1,))],reference="a",outcome_learner=LinearRegression(),treatment_learner=LogisticRegression(),n_folds=4,q_bounds=(-9.,9.),random_state=0,simultaneous=False,cluster_variance=v)
    r=m.fit(d,outcome="Y",baseline=["W"],treatment=["A"],id="id")
    def show(tag,r): print(v,tag,{k:(e.support.label,T in e.support.reason) for k,e in r.estimates.items()})
    show("fit",r); show("refit",r.estimator.refit(r.data)); print(repr(next(iter(r.estimates.values()))))
    names=list(r.estimates)
    try:
        c=r.contrast(lambda x:x[0]-x[1],names[:2]); print("contrast",T in c.support.reason,c.support.reason.count(T))
    except Exception as x: print("contrast",type(x).__name__,str(x)[:150])
    t=str(r.summary()); print("summary has note",t.count("training rows of")); 
print(t[-1500:])
