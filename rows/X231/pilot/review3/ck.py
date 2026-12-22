"""F4: does today's contrast curve equal pure level minus pure reference bit for bit, repeated, one-split, in-sample; repeats[0] on a refit; status order."""
import numpy as np,pandas as pd,warnings
from cleverly.longitudinal import StructuralNestedMean
from cleverly.learners import GLM
import cleverly.longitudinal.structural as S
warnings.simplefilter('ignore')
sols=[];o=S._solve
def sv(st,w): r=o(st,w);sols.append(r);return r
S._solve=sv
rng=np.random.default_rng(1);n=400;W=rng.normal(size=n);A1=rng.binomial(1,.5,n);L2=W+A1+rng.normal(size=n);A2=rng.binomial(1,.5,n)
f=pd.DataFrame(dict(W=W,A1=A1,L2=L2,A2=A2,Y=L2+A1+A2+rng.normal(size=n)))
for nm,kw in (('one split',dict(n_folds=5)),('repeated',dict(n_folds=5,repeats=3)),('in sample',dict(n_folds=1))):
    sols.clear()
    r=StructuralNestedMean({"a":1,"n":0},reference="n",blip_features={1:["W"],2:["W"]},outcome_learner=GLM(family="gaussian"),treatment_learner=GLM(family="binomial"),random_state=1,**kw).fit(f,outcome="Y",treatment=["A1","A2"],baseline=["W"],time_varying=[[],["L2"]],family="gaussian")
    ok=[]
    c=[k for k,v in r.kinds.items() if v=='contrast'][0]
    for s,rep in zip(sols,r.repeats):
        g={x.label:S._level_curve(s,S._regimen_inputs(r.data,r.config.nodes,x.codes))[1] for x in r.static_regimens}
        ok.append(np.array_equal(g['a']-g['n'],rep.estimates[c].influence_curve))
    rf=r._refit(r.repeats[0].folds)
    print(nm,'pure level difference == stored curve',ok,'refit repeats',len(rf.repeats),'supplies',r.estimates[c].supplies_inference)
