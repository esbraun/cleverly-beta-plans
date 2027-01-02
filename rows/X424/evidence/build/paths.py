import warnings
import numpy as np,pandas as pd
import screen as s
from cleverly.estimators import TMLE,CTMLE,DRTMLE,AdaptiveIPTW
from cleverly.inference import Transform
from cleverly.sensitivity.missingness import missingness_tilt
from cleverly.exceptions import CapabilityError
from sklearn.linear_model import LinearRegression
from tests.unit.test_attributable_mar_stack import _frame
from tests.unit.test_policy_ratio_interval import _sparse_fraction
warnings.simplefilter("ignore")
for name,route,se in [('few','plain',0),('ref_p2','plain',0),('complete','fold',.073433),('few','strata',.415604),('few','stack',.386941),('few','repeat',.387694),('few','id',.040548),('few','reverse',0),('few','weight',.432032),('few','scaled',.432032)]:
    f,_,notes=s.fit(name,5 if name=='few' else 8,route)
    e=f['paf']
    print(name,route,e.ci,e.std_error,notes)
    if se and route!='plain':assert abs(e.std_error-se)<.00000051
    assert s.loads(s.dumps(f))['paf'].ci==e.ci
    if route=='plain' and name=='few':
        plain=e
        m=s.res.transform_estimate(e,Transform('twice',lambda u:2*u,lambda u:u/2,lambda u:2))
        print('mapped',e._contrast.bound,m._contrast.bound)
        assert m._contrast.bound==4*e._contrast.bound
    if route=='reverse':np.testing.assert_allclose(e.ci,plain.ci,atol=1e-10,rtol=1e-9)
with warnings.catch_warnings(record=True) as ws:
    warnings.simplefilter('always')
    e=_sparse_fraction('empty')['paf']
    print('extrap',e.psi,e.ci,e.support.label,e.inference,'before added',np.sqrt(e.variance),e.std_error,[w.category.__name__ for w in ws])
    from tests.unit.test_plotting_core import _interval_segments
    fig=_sparse_fraction('empty').plot()
    assert any(np.allclose(seg[:,0],e.ci,atol=1e-10,rtol=1e-9) for ax in fig.axes for seg in _interval_segments(ax))
def check(cls,mode,missing,opts,role,boot):
    data=_frame(n=800)
    if not missing:data=data.dropna().reset_index(drop=True)
    k=np.arange(len(data))
    data['wt']=np.where(k%13==0,0.,1.+data.W2)
    data['cluster']=k//4
    data['g1']=1/(1+np.exp(-.4*data.W1))
    data['g0']=1-data.g1
    args={'plain':{},'weight':dict(weights='wt'),'cluster':dict(id='cluster'),'strata':dict(strata='W2'),'repeat':{},'known':dict(treatment_probabilities={0:'g0',1:'g1'})}[role]
    names=('ate','par','paf')
    model=cls(outcome_learner=s.c.ix(),treatment_learner=s.c.lr(),missingness_learner=s.c.ix(),random_state=9,cross_fit=role=='repeat',repeats=2 if role=='repeat' else 1,n_folds=3,n_bootstrap=boot,simultaneous=False,estimands=names,**opts)
    f=model.fit(data,treatment="A",delta="Delta" if missing else None,outcome="Y",covariates=["W1","W2"],**args).single()
    old=s.loads(s.dumps(f))
    e=f["paf"]
    np.testing.assert_equal(e.plugin_interval,old['paf'].plugin_interval)
    assert e.support.label==old['paf'].support.label
    if boot: assert e.bootstrap is not None
    print('saved',e.inference,boot,end=' ')
    if role!='repeat':
        replay,_=model.retarget(f.data,f.nuisance,estimands=names)
        from cleverly.inference.influence import apply_leverage
        if e.leverage is not None and replay["paf"].leverage is None:replay["paf"]=apply_leverage(replay["paf"],e.leverage)
        np.testing.assert_allclose(e.plugin_interval,replay['paf'].plugin_interval,rtol=1e-9,atol=1e-10)
        print('retarget',end=' ')
    if missing:
        a,b=[missingness_tilt(x,[-1.,0.,1.]).to_frame() for x in (f,old)]
        pd.testing.assert_frame_equal(a,b)
        print('tilt',end=' ')
    print('ok')
for cls,mode,opts in [(TMLE,'tmle',{}),(CTMLE,'ct',{}),(CTMLE,'oat',dict(strategy='oat',oat_design='per_arm')),(DRTMLE,'dr',dict(reduced_outcome_learner=LinearRegression(),reduced_mechanism_residual_learner=LinearRegression())),(AdaptiveIPTW,'targeted',{}),(AdaptiveIPTW,'one_step',dict(form='one_step'))]:
    for missing in [False,True]:
        for role in ['plain','weight','cluster','strata','repeat']+(['known'] if cls==AdaptiveIPTW and not missing else []):
            for boot in (2,0):
                print(mode,missing,role,boot,end=' ')
                try:check(cls,mode,missing,opts,role,boot)
                except (CapabilityError,ValueError) as err:print(type(err).__name__,str(err)[:100])
                except Exception as err: print("CHECK",type(err).__name__,str(err)[:180])
                else:break
