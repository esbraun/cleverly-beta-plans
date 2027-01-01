"""Two-node witness, its second paths and design inputs."""
from local import monitor,calls,np,warnings
from tests.unit import test_projection_basis as t
from cleverly.longitudinal.estimator import _refit_bound,_exact_replay_equal
from cleverly.estimators.serialize import dumps,loads
from cleverly.exceptions import CleverlyError
import pandas as pd
import traceback

def design(label,h,x):
    c=np.eye(3)[np.asarray(x['V']).astype(int)]
    a=float(str(label)=='treat')
    return np.column_stack([c*a,c*(1-a)])

def check(case):
    r=np.random.default_rng([11,0])
    n=300
    v=r.integers(0,3,n)
    y1=r.binomial(1,np.choose(v,[.2,.3,.15]))
    y2=np.where(y1==1,1,r.binomial(1,.2,n))
    d=pd.DataFrame(dict(V=v,A=r.binomial(1,.5,n),Y1=y1,Y2=y2,C1=1,C2=1,
        wt=(np.arange(n)%11!=0).astype(float),pair=np.arange(n)//2))
    cols={}
    opts=dict(n_folds=1,stopping="scaled_var")
    if case=="weights": cols.update(weights="wt")
    if case=="clusters": cols.update(id="pair")
    if case=="repeats": opts.update(n_folds=2,repeats=2)
    if case=="bootstrap": opts.update(n_bootstrap=3,stopping="relative")
    if case=="missing":
        rows=(d.Y1==0)&(d.index%7==0)
        d.loc[rows,"C2"]=0
        d.loc[rows,"Y2"]=np.nan
    def fit(mode):
        return t.LTMLE({"treat":1,"control":0},**opts,random_state=17,
          msm=t.MSM(design=design,terms=tuple('abcdef'),design_kind='known',link='logit'),
          outcome_learner=t._CellPilot(0,.015),pseudo_learner=t._PseudoPilot(),
          treatment_learner=t.DummyClassifier(),censoring_learner=t.DummyClassifier(),
          step_bound=.5,iterate=mode,max_iter=400).fit(d,treatment='A',outcome=['Y1','Y2'],
          baseline=['V'],censoring=['C1','C2'],time_varying=[[],[]],**cols)
    best=fit("best")
    saved=loads(dumps(best))
    assert _exact_replay_equal(saved.estimates,best.estimates)
    if case in ("plain","bootstrap"):
        last=fit("last")
        t._same_estimates(best,last)
        if case=="bootstrap":
            from local import patch,it,name,reference
            print("max difference from global last",max(np.max(abs(v-last.bootstrap.draws[k])) for k,v in best.bootstrap.draws.items()))
            print("bootstrap solves",calls)
            with patch.object(it,name,reference):
                oracle=fit("best")
            np.testing.assert_equal(best.bootstrap.draws,oracle.bootstrap.draws)
            print("local prefix oracle matched every draw")
    for rep in saved.repeats:
        replay=_refit_bound(saved,rep,saved.config.g_bounds)
        assert _exact_replay_equal(replay.msm_fits,rep.msm_fits)
    assert len(saved.diagnostics.truncation_curve([.02]))>0

for case in ("plain","clusters","weights","missing","repeats","bootstrap"):
    calls.clear()
    try:
        with monitor(),warnings.catch_warnings():
            warnings.simplefilter("ignore")
            check(case)
        print("PASS",case,len(calls),"changed",sum(k!=old for n,k,m,f,old in calls))
    except CleverlyError as e:
        print("REFUSAL",case,type(e).__name__,str(e)[:180])
    except Exception:
        print("ERROR",case)
        traceback.print_exc(limit=4)
