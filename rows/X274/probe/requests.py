import sys, warnings, json, numpy as np
root=sys.argv[1]; sys.path[:0]=[root,root+"/src"]
warnings.simplefilter("ignore")
import cleverly; assert cleverly.__file__.startswith(root+"/"), cleverly.__file__
from sklearn.linear_model import LogisticRegression as L
from cleverly.estimators import TMLE
from tests.studies.support_cases import frame
F=dict(cross_fit=True,cv_evaluation=True,n_folds=2,targeting_scheme="fold")
def fit(req,data=None,**k):
    s={**F,**k}; d=frame(1000,seed=78021) if data is None else data
    return TMLE(estimands=req,outcome_learner=L(max_iter=2000),treatment_learner=L(max_iter=2000),simultaneous=s.pop("simultaneous",False),random_state=0,**s).fit(d,outcome="Y",treatment="A",covariates=["W1","W2"]).single()
def show(tag,r):
    for k,e in r.estimates.items():
        s=e.support; print(tag,"|",k,"|",float(e.psi).hex(),[float(x).hex() for x in e.ci],"|",s.label,s.row,s.evidence,"|",s.reason[:230],"| LIM",s.limits)
def attempt(tag,f):
    try: show(tag,f())
    except Exception as x: print(tag,"|",type(x).__name__,str(x)[:260])
attempt("ate",lambda:fit(("ate",)))
attempt("ey",lambda:fit(("ey",)))
attempt("ey1",lambda:fit(("ey1",)))
attempt("ey0",lambda:fit(("ey0",)))
attempt("ate+ey",lambda:fit(("ate","ey")))
attempt("rr",lambda:fit(("rr",)))
attempt("ate+rr",lambda:fit(("ate","rr")))
d=frame(1000,seed=78021); d=d.assign(A=np.where(d.A==1,"drug","control"))
attempt("labels",lambda:fit(("ate","ey"),d))
attempt("ref1",lambda:fit(("ate","ey"),reference=1.0))
attempt("V5",lambda:fit(("ate","ey"),n_folds=5))
attempt("simult",lambda:fit(("ate","ey"),simultaneous=True))
attempt("policyvar",lambda:fit(("ate","ey"),variance="policy_weighted"))
attempt("pooled T03",lambda:fit(("ate","ey"),targeting_scheme="pooled"))
attempt("fold,noCVeval",lambda:fit(("ate","ey"),cv_evaluation=False))
r=fit(("ate","ey"))
for nm,f in [("contrast",lambda:r.contrast(lambda m:m["ey1"]-m["ey0"],names=("ey1","ey0"))),("ratio",lambda:r.ratio("ey1","ey0"))]:
    try:
        e=f(); print(nm,"|",e.support.label,e.support.row,e.support.reason[:300])
    except Exception as x: print(nm,"|",type(x).__name__,str(x)[:200])
