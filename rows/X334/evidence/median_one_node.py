"""One treatment node, a repeated cross-fit: the median's interval at the law of `hidden_side`, against its first split.
median_one_node.py START N, from the root of the build. Own seeds (3340018)."""
import sys,warnings;warnings.filterwarnings("ignore");sys.path.insert(0,".")
import numpy as np
from collections import Counter
from cleverly.estimators import TMLE
from tests.studies import correlated_contrast_interval as c
rows=[];lab=Counter()
for i in range(int(sys.argv[1]),int(sys.argv[1])+int(sys.argv[2])):
    d,t,rev,cov,q,g,kw,known=c._point("hidden_side",np.random.default_rng([3340018,i]),6000)
    r=TMLE(outcome_learner=q,treatment_learner=g,cross_fit=True,n_folds=2,repeats=3,simultaneous=False,estimands=None,random_state=0,**kw).fit(d,outcome="Y",treatment="A",covariates=list(cov),**known).single()
    k,m=next((k,v) for k,v in r.estimates.items() if k.startswith("ate"));s=-t if rev and rev in m.name else t
    if not m.supplies_inference: lab["withheld"]+=1;continue
    a=r.repeats[0].estimates[k];hit=lambda e:e.ci[0]<=s<=e.ci[1];lab[m.support.label]+=1;rows.append([hit(m),a.supplies_inference and hit(a),m.std_error,a.std_error])
print(len(rows),dict(lab),"median covers, first split covers, mean SEs",np.round(np.mean(rows,0),5))
