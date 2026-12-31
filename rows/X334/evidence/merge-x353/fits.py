from pathlib import Path
import sys, hashlib, json, warnings
import numpy as np
import pandas as pd
import cleverly
from cleverly.longitudinal import LTMLE, DynamicRegimen
from cleverly.estimators.serialize import loads,dumps
from tests.unit._unseen_history_support import drawn,share_of,logistic
from tests.unit.test_boundary_node_variance import _frame,_fit
root=Path.cwd().parent
side=Path.cwd().name
assert Path(cleverly.__file__).resolve()==root/side/'src/cleverly/__init__.py'
print(side,'src/cleverly/__init__.py')
warnings.simplefilter("ignore")
def policy(name,probs):
    def at(i,p):
        return drawn(lambda h:share_of(np.where(np.asarray(h['W'])>1.1,p,.24) if i==1 else p,h),name+str(i))
    return DynamicRegimen(name,tuple(at(i,p) for i,p in enumerate(probs)))
def joint(algorithm):
    n=850
    rng=np.random.default_rng(70351)
    d={'W':rng.normal(size=n)}
    alive=np.ones(n,bool)
    for k,g in enumerate([.5,.24,.25],1):
        a=rng.binomial(1,g,n)
        y=rng.random(n)<(np.where(d['W']>1.1,0.,.12) if k>1 else .012*a)
        d[f'A{k}']=np.where(alive,a,np.nan)
        d[f'Y{k}']=np.where(alive,y.astype(float),np.nan)
        alive &= ~y
    plans={'hi':policy('hi',[.98,.95,.25]),'lo':policy('lo',[.98,.05,.25])}
    return LTMLE(plans,reference='lo',survival_model='hazard',targeting=algorithm,
        outcome_learner=logistic(),treatment_learner=logistic(),n_folds=1,
        random_state=0,simultaneous=False).fit(pd.DataFrame(d),baseline=['W'],
        outcome=['Y1','Y2','Y3'],treatment=['A1','A2','A3'])
def bits(x):
    a=np.ascontiguousarray(x,dtype='<f8')
    return hashlib.sha256(str(a.shape).encode()+a.tobytes()).hexdigest() if a.size>2 else a.tobytes().hex()
def read(e):
    out={k:bits(getattr(e,k)) for k in ['psi','influence_curve','variance','std_error','ci','pvalue']}
    out.update(status=e.inference,label=e.support.label,scale=e.interval_scale)
    if e.node is not None:
        out['node']=bits(e.node.node_variance)
        out['weights']=bits(e.node.loadings.loadings)
        if hasattr(e.node,'decision_variance'):
            out['decision']=bits(e.node.decision_variance)
            out['binomial']=bits(e.node.loadings.decision)
    if hasattr(e,'_hidden'):
        out.update(hidden=bits(e._hidden),added=bits(e._added))
        if e._record:
            out['scores']=[bits(v) for v in e._record.residuals]
            out['predictions']=[bits(v) for v in e._record.predictions]
        if e.components and e.node and e.supplies_inference:
            from cleverly.inference._hidden import hidden_variance
            out['gross']=bits(hidden_variance(*(a._record for a in e.components),e.alpha))
    return out
records={}
def keep(case,r):
    rows={k:read(v) for k,v in r.estimates.items()}
    if side=='tmle':
        assert rows=={k:read(v) for k,v in loads(dumps(r)).estimates.items()}
    records[case]=rows
    for k,v in r.estimates.items():
        if v.components:
            print(case,k,v.psi,v.std_error,getattr(v,'_added',None),v.node and v.node.node_variance,v.inference)
for algorithm in ('iterative','one_step'):
    keep(algorithm,joint(algorithm))
for seed,hazard,held in [(503,True,False),(504,True,True),(505,False,True)]:
    keep(str(seed),_fit(_frame(seed=seed,quiet={1:(2,)} if held else None,weighted=True),hazard=hazard,simultaneous=False))
if side!='main':
    from tests.unit.test_hidden_variance_refits import _point_fit
    keep('point',_point_fit()[1])
Path(__file__).with_name(side+'.json').write_text(json.dumps(records,indent=1)+'\n',newline='\n')
