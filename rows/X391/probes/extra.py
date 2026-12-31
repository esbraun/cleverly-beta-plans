from routes import *
from sklearn.linear_model import LogisticRegression
def working():
    b=design(fit(sample(7,391),estimands=('msm',),msm=MSM(design=model,terms=('one','a'),link='identity',design_kind='known'),targeting_scheme='fold',n_folds=10,g_bounds=(.05,.95)).single())
    print('side',list(b.cv_targeting.fold_evaluated))
    s=check(b,list(b.estimates))
    for x in [s,suppress(replace(b,extra={**b.extra,'cv_tmle':replace(b.cv_targeting,headline='fold_evaluated')}),list(b.estimates))]:
        v=working_model_means(x)
        print('coefficients',list(x.coefficients()),'lower',v.lower,'spread',v.link_std_error)
def nonlinear():
    z=sample(8,391)
    for _,j in random_partition(80,10,seed=0):z.loc[j,'y']=[0,0,1,1]*2
    b=design(TMLE(estimands=('ey1','ey0','rr','paf'),outcome_learner=DummyClassifier(),treatment_learner=DummyClassifier(),targeting_scheme='fold',n_folds=10,random_state=0,g_bounds=(.05,.95)).fit(z,outcome='y',treatment='a',covariates=['x']).single())
    check(b,list(b.cv_targeting.fold_evaluated))
def miss():
    z=sample(7,391)
    z.loc[::6,'y']=np.nan
    z['obs']=z.y.notna().astype(int)
    b=design(TMLE(estimands=('ate',),n_folds=10,cv_evaluation=True,random_state=0,simultaneous=False,q_bounds=(0.,20.),outcome_learner=LinearRegression(),treatment_learner=DummyClassifier(),g_bounds=(.05,.95),missingness_learner=LogisticRegression()).fit(z,outcome='y',treatment='a',covariates=['x'],delta='obs').single())
    from cleverly.sensitivity.missingness import missingness_tilt
    s=check(b,['ate'])
    print(missingness_tilt(s,[-.1,.1]).to_frame())
def constantall():
    for m in (7,8):
        b=design(fit(sample(m,391).assign(y=5.),t='ey_obs',cv_evaluation=True,n_folds=10,g_bounds=(.05,.95)).single())
        print('constant',b['ey_obs'].plugin_std_error)
def limit():
    b=design(simple(7,max_iter=1,tol=1e-16,fluctuation="logistic",outcome_learner=__import__("sklearn.dummy",fromlist=["DummyRegressor"]).DummyRegressor()))
    print('converged',[(k,f.converged) for k,f in b.repeats[0].fluctuations.items()])
def loo_fold():
    orig=ctx.make_estimate
    def piece(*args,**kw):
        if kw['n']!=1:return orig(*args,**kw)
        from cleverly.inference import ParameterEstimate
        return ParameterEstimate(name=args[0],psi=args[1],influence_curve=args[2],variance=float('nan'),n=1,n_clusters=1,scale=kw['scale'],alpha=kw['alpha'],log_psi=kw.get('log_psi'))
    try:
        ctx.make_estimate=piece
        b=design(fit(d.iloc[:20],t='ate',n_folds=20,targeting_scheme='fold',g_bounds=(.05,.95)).single())
        check(b,['ate'])
    finally:ctx.make_estimate=orig
if __name__=='__main__':
    for f in [working,nonlinear,miss,constantall,limit,loo_fold]:timed(f.__name__,f)
