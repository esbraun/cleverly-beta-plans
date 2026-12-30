"""X361: the label of one tree fit at each cross-fitting and guard. Law two, binary, 1,000 rows. python armlabel_routes.py"""
import measure as M,numpy as np,warnings
from cleverly.estimators import DRTMLE
from sklearn.linear_model import LogisticRegression
warnings.simplefilter("ignore");f,_=M.draw("two","binary",1000,np.random.default_rng([1,1000]))
for kw in (dict(cross_fit=True,reduced_crossfit="pooled"),dict(cross_fit=True,reduced_crossfit="foldwise"),dict(cross_fit=False)):
  for g in(("Q","g"),("g",),("Q",)):
    r=DRTMLE(outcome_learner=LogisticRegression(C=np.inf,max_iter=2000),simultaneous=False,estimands=("ate","ey1"),random_state=0,guard=g,**M.reduced("tree"),**kw).fit(f,outcome="Y",treatment="A",covariates=["V","W"],treatment_probabilities={0:"p0",1:"p1"}).single()
    print(kw,g,sorted({(k.split("[")[0],str(getattr(e.support,"value",getattr(e.support,"label",e.support)))[:60],getattr(e.support,"row",None)) for k,e in r.estimates.items()}))
