"""Evaluate actual designs. Substitute existing withheld status only to probe readers."""
from law import *
from screen import block,F
from dataclasses import replace
from cleverly.estimators.serialize import dumps,loads
from cleverly.msm import MSM,working_model_means
from cleverly.targets import base as ctx
from cleverly.exceptions import CapabilityError
import time
def timed(label,f):
    start=time.process_time()
    try:f()
    except Exception as ex:
        print(label,type(ex).__name__,str(ex).splitlines()[0][:145])
    print(label,round(time.process_time()-start,4),flush=True)
def stress(w,a,j):
    # equal-unit flat arm reference
    k=[int(((a[i]==1)&(w[i]>0)).sum()) for i in j]
    m=[int((w[i]>0).sum()) for i in j]
    if min(k)==0:return False
    g=sum(F(u,n) for u,n in zip(k,m))/len(m)
    return 10000*sum(F(u-1,n*n) for u,n in zip(k,m))>=8649*g*g*sum(F(1,u) for u in k)
def design(b):
    data=b.data
    w=data.weights
    a=data.treatment
    for draw in b.repeats:
        j=[t for _,t in draw.nuisance.folds]
        def read(w,matched=True):return block(w,j,data.cluster,matched)
        print('base',read(w),'treated',read(w*(a==1)),'ref',read(w*(a==0)),'refit',read(w*(a==1),False),read(w*(a==0),False),stress(w,a,j),stress(w,1-a,j))
        if data.has_strata:print('strata',[read(w*(data.strata==s)) for s in range(data.n_strata)])
    print([(k,round(v.psi,4),v.inference,v.support.label) for k,v in b.estimates.items()][:6])
    return b
def suppress(b,names):
    def change(e):return replace(e,inference='out_of_range_plugin',support=replace(e.support,label='experimental',evidence=())) if e.name in names else e
    def report(r):return {k:change(e) for k,e in r.items()}
    detail=b.cv_targeting
    return replace(b,estimates=report(b.estimates) if detail.headline=='fold_evaluated' else b.estimates,
        extra={**b.extra,'cv_tmle':replace(detail,fold_evaluated=report(detail.fold_evaluated))},
        repeats=tuple(replace(d,estimates=report(d.estimates)) if detail.headline=='fold_evaluated' else d for d in b.repeats))
def check(b,names):
    s=loads(dumps(suppress(b,names)))
    print('loaded',s.cv_targeting.headline,s.cv_targeting.inference)
    for k in names:
        assert s.cv_targeting.pooled[k].ci==b.cv_targeting.pooled[k].ci
        assert not s.cv_targeting.fold_evaluated[k].supplies_inference
    try:print('detail SE leak',list(s.cv_targeting.std_error)[:5])
    except CapabilityError:print('detail blocked')
    if s.cv_targeting.headline=='fold_evaluated':
        c=s.contrast(lambda v:v[0],list(s.estimates))
        print('contrast',c.psi,c.inference,c.supplies_inference)
    return s
def simple(m,**kw):
    return fit(sample(m,456),**(dict(estimands=('ate','att'),n_folds=10,cv_evaluation=True,g_bounds=(.05,.95))|kw)).single()
def mixed():
    b=design(simple(8))
    check(b,['att'])
def side():
    b=design(simple(8,cv_evaluation=False,targeting_scheme='fold'))
    check(b,['ate','att'])
def repeats():
    b=design(simple(20,repeats=3))
    check(b,['att'])
def refit():
    b=design(simple(8,estimands=('ey_obs',)))
    w=np.ones(80)
    w[0]=0
    c=b.data.with_weights(w,estimated=False)
    design(b.estimator.refit(c,frozen_folds=[b.nuisance.folds]))
    e=b.estimator.retarget(c,b.nuisance,estimands=('ey_obs',))[0]['ey_obs']
    print('cached',e.psi,block(c.weights,[j for _,j in b.nuisance.folds]))
    w[:]=0
    for _,j in b.nuisance.folds:w[j[0]]=1
    w[j]=0
    b.estimator.retarget(b.data.with_weights(w,estimated=False),b.nuisance,estimands=('ey_obs',))
def model(a,data):
    n=len(data['x'])
    return np.column_stack([np.ones(n),np.broadcast_to(a,(n,))])
def msm():
    b=design(fit(sample(7,391),estimands=('msm',),msm=MSM(design=model,terms=('one','a'),link='identity',design_kind='known'),cv_evaluation=True,n_folds=10,g_bounds=(.05,.95)).single())
    s=check(b,list(b.estimates))
    print(list(s.coefficients()),working_model_means(s).lower,working_model_means(s).link_std_error)
def cluster(m):
    z=d.iloc[:5*m*6].copy()
    z['id']=np.arange(len(z))//6
    design(TMLE(estimands=('ey_obs',),n_folds=5,random_state=0,cv_evaluation=True,g_bounds=(.05,.95),q_bounds=(0.,20.)).fit(z,outcome='y',treatment='a',covariates=['x'],id='id').single())
def strata():
    z=sample(24,391)
    for _,j in random_partition(len(z),10,seed=0):z.loc[j,'s']=(np.arange(24)<7)*1.
    design(TMLE(estimands=('ey','ate'),outcome_learner=LinearRegression(),treatment_learner=DummyClassifier(),n_folds=10,random_state=0,cv_evaluation=True,g_bounds=(.05,.95),q_bounds=(0.,20.)).fit(z,outcome='y',treatment='a',covariates=['x','s'],strata=['s']).single())
def learned():
    from tests.unit._learned_rule_support import fit,law_frame
    design(fit(law_frame(103,1),repeats=2))
def constant():
    z=sample(7,391)
    z.loc[z.a==1,'y']=6.
    design(fit(z,estimands=('ey1','ey0','ate'),cv_evaluation=True,n_folds=10,g_bounds=(.05,.95)).single())
def ratio():
    z=sample(8,391)
    for _,j in random_partition(80,10,seed=0):z.loc[j,'y']=[0,0,1,1]*2
    b=design(TMLE(estimands=('ey1','ey0','rr'),outcome_learner=DummyClassifier(),treatment_learner=DummyClassifier(),cv_evaluation=True,n_folds=10,random_state=0,g_bounds=(.05,.95)).fit(z,outcome='y',treatment='a',covariates=['x']).single())
    check(b,['ey1'])
def loo(t):
    original=ctx.make_estimate
    def piece(*args,**kw):
        if kw['n']!=1:return original(*args,**kw)
        from cleverly.inference import ParameterEstimate
        return ParameterEstimate(name=args[0],psi=args[1],influence_curve=args[2],variance=float('nan'),n=1,n_clusters=1,scale=kw['scale'],alpha=kw['alpha'],log_psi=kw.get('log_psi'))
    try:
        ctx.make_estimate=piece
        b=design(fit(d.iloc[:20],t=t,n_folds=20,cv_evaluation=True,g_bounds=(.05,.95)).single())
        check(b,[t])
    finally:ctx.make_estimate=original
if __name__=='__main__':
    for f in [mixed,side,repeats,refit,msm,strata,learned,constant,ratio]:
        timed(f.__name__,f)
    for m in (1,2,8):timed(f'cluster{m}',lambda:cluster(m))
    for t in ('ey_obs','ate','att'):timed('loo'+t,lambda:loo(t))
