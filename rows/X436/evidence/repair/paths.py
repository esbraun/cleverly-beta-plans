"""Unregistered deterministic examples. Run from the library root."""
from sklearn.linear_model import LinearRegression
from tests.unit.test_required_cells import *
from cleverly.interventions import FittedPolicy, Randomizer
from cleverly.validation._sampled_refute import check_sample
import warnings
warnings.simplefilter("ignore")
lr=LogisticRegression(max_iter=500)
opts=dict(outcome_learner=lr,treatment_learner=lr,ratio="classifier",simultaneous=False,random_state=74360815)
cols=dict(outcome='Y',treatment=['A','B','D'],continuous_treatment=['D'],covariates=['W'],weights='wt')
def run(name,fn):
    try:
        z=fn()
        print(name,'accepted',z if isinstance(z,(str,tuple)) else list(z.estimates))
    except Exception as e:
        print(name,type(e).__name__,str(e)[:230])
def point(f,policy,folds=1,**extra):
    return TMLE(policies=[policy],n_folds=folds,cross_fit=folds>1,repeats=3 if folds>1 else 1,**opts).fit(f,**(cols | ({"covariates":["W","S"]} if extra else {})),**extra).single()
def long(f,policy,folds=1):
    return LTMLE({"p":DynamicRegimen("p",(0,policy))},pseudo_learner=LinearRegression(),n_folds=folds,**opts).fit(f,baseline=["W"],time_varying=[[],[]],treatment=["G",["A","B","D"]],outcome='Y',continuous_treatment=['D'],weights="wt")
f=sample(1)
f["S"]=np.arange(len(f))%2
run('stratum',lambda:point(f,both(),strata=['S']))
run('fold',lambda:point(f,both(),3))
run('history',lambda:point(f,both()))
run('subset',lambda:point(f[f.S==1],both()))
def retarget():
    fit=point(f,both())
    out,_=TMLE(policies=[both()],cross_fit=False,**opts).retarget(fit.data,fit.nuisance,estimands=fit.config.estimands)
    for k,e in out.items(): assert e.psi==fit[k].psi
    return 'identical'
run('retarget',retarget)
run('refutation sample',lambda:check_sample(point(f,both()),np.arange(480)))
for panel in [False,True]:
    def boot():
        z=evaluate(f,both(),panel,"classifier",n_bootstrap=10)
        return str(z.bootstrap.n_failed)+' failed draws of 10'
    run('bootstrap '+str(panel),boot)
    def scalar():
        g=sample(0)
        g.loc[g.A==1,'wt']=0
        return evaluate(g,both(),panel,"classifier")
    run('one category weightless '+str(panel),scalar)
    run('level outside labels '+str(panel),lambda:evaluate(sample(0),both(lambda a,h:np.full(len(a),2)),panel,'classifier'))
run('zero randomizer',lambda:Randomizer((0,1),(1,0)))
g=sample(0)
g['G']=np.arange(len(g))%2
g.loc[1,'W']=21
run('nonfollower',lambda:long(g,both(marked)))
g.loc[0,'W']=21
run('follower',lambda:long(g,both(marked)))
g.loc[1,"W"]=22
def learn(frame):
    train=set(frame["W"])
    def seen(a,h):
        return np.where(h["W"].isin(train),1,a)
    return both(seen)
for fun in [learn,lambda frame:both()]:
    pol=FittedPolicy('learned',fun,target='fold_average')
    run('learned point '+fun.__name__,lambda:point(g,pol,3))
    run('learned panel '+fun.__name__,lambda:long(g,pol,5))
from cleverly.estimators.serialize import dumps, loads
def saved():
    z=point(f,both())
    copy=loads(dumps(z))
    for k,e in z.estimates.items():
        assert (e.psi,e.variance,e.positive_count)==(copy[k].psi,copy[k].variance,copy[k].positive_count)
    return "identical"
run("saved",saved)
def missing():
    h=f.copy()
    h["delta"]=(h.index%11!=3).astype(int)
    h.loc[h.delta==0,"Y"]=np.nan
    h["id"]=h.index//4
    return TMLE(policies=[both()],cross_fit=False,missingness_learner=lr,**opts).fit(h,**cols,delta="delta",id="id").single()
run("missing outcomes and clusters",missing)
def single(panel):
    h=sample(0)
    h.loc[h.A==1,"wt"]=0
    node=["A","D"]
    policy=JointPolicy("Aonly",{"A":both().components["A"]},policy_kind="known")
    if panel:
        return LTMLE({"p":DynamicRegimen("p",(policy,))},n_folds=1,**opts).fit(h,baseline=["W"],time_varying=[[]],treatment=[node],outcome="Y",continuous_treatment=["D"],weights="wt")
    return TMLE(policies=[policy],cross_fit=False,**opts).fit(h,**(cols | {"treatment":node})).single()
for panel in (False,True):
    run("one categorical component "+str(panel),lambda:single(panel))
