"""python attack.py [case ...]. Compare pre-solve routing to an explicit empty guard."""
from rule import install, simple, flexible, DRTMLE, np, M, reduced
from screen import warnings, Path, LinearRegression, LogisticRegression, sys, time
from limits import example, Fixed
from cleverly.estimators.serialize import dumps, loads
from cleverly.validation import refute, correction_check
from cleverly.sensitivity import truncation_curve
from tests.studies import canonical_known_mechanism_drtmle as D
from grid import Means

def fitcase(kind,guard=('Q','g')):
    cont=kind in ('base','units')
    f,_=M.draw('two','continuous' if cont else 'binary',1000,np.random.default_rng([50100,1000]))
    if kind=='units': f.Y=f.Y*10+42
    if kind=='one': f.loc[f.A==1,'Y']=1.
    if kind=='allone': f.Y=1.
    if kind=='zeroarm': f.A=0.
    f['block']=np.arange(len(f))//5
    f['weight']=(np.arange(len(f))%4!=0).astype(float)
    f['site']=(f.V>0).astype(float)
    folds=kind in ('foldwise','pooled','repeats','cluster','twofold','step','estimated_cf')
    args=dict(outcome='Y',treatment='A',covariates=['V','W'],treatment_probabilities={0:'p0',1:'p1'})
    log=lambda: LogisticRegression(C=np.inf,max_iter=2000)
    cfg=dict(outcome_learner=LinearRegression() if cont else log(),treatment_learner=log(),
        guard=guard,cross_fit=folds,n_folds=5,random_state=0,simultaneous=False,
        g_bounds=(.01,.99),estimands=('ate','ey0','ey1'),**reduced('tree'))
    if kind=='saved': cfg.update(estimands=('ate','ey0','ey1','rr','or','par','paf','ey_obs'))
    if kind=='multi':
        f=D.law.sample(2000,36100,arms=3)
        cfg.update(outcome_learner=D.OutcomeGLM('wrong',3),estimands=('ey','ate'))
        args.update(covariates=D.COVARIATES,treatment_probabilities=D.PROBABILITIES[3])
    if kind=='limit':
        f=example()
        cfg.update(outcome_learner=Fixed())
    if kind=='twofold': cfg.update(n_folds=2)
    if kind=='step': cfg.update(targeting='one_step')
    if kind=='bi': cfg.update(reduction='bivariate')
    if kind=='cluster': args.update(id='block')
    if kind in ('zero','sample','estimated_w','empty'):
        if kind=='empty': f.weight=1.-f.A
        args.update(weights='weight',mechanism_law='sample' if kind=='sample' else 'target',weights_estimated=kind=='estimated_w')
    if kind=='strata': args.update(strata=['site'],covariates=['V','W','site'])
    if kind=='pooled': cfg.update(reduced_crossfit='pooled')
    if kind=='repeats': cfg.update(repeats=2)
    if kind=='cap': cfg.update(max_iter=1,tol=1e-14)
    if kind=='companion': cfg.update(evaluation=f.copy())
    if kind=='band': cfg.update(simultaneous=True)
    if kind=='boot': cfg.update(n_bootstrap=4)
    if kind in ('qr','gr1','gr2','bi_unused','cubic'):
        cfg.update(**reduced('linear'))
        if kind=='cubic': cfg.update(**reduced('cubic'))
        else:
            key=list(reduced('linear'))[dict(qr=0,gr1=1,gr2=2,bi_unused=2)[kind]]
            cfg[key]=reduced('tree')[key]
            if kind=='bi_unused': cfg['reduction']='bivariate'
    if kind.startswith('estimated_g') or kind=='estimated_cf':
        args.pop('treatment_probabilities')
        cfg.update(**reduced('s100' if kind!='estimated_cf' else 's5'))
        if kind=='estimated_g_cap': cfg['max_outer']=1
    if kind in ('missing','missing_cf','composite'):
        f['delta']=1.*(np.arange(len(f))%4!=0)
        f.loc[f.delta==0,'Y']=np.nan
        args.update(delta='delta')
        cfg.update(cross_fit=kind=='missing_cf',missingness_learner=log(),max_outer=2)
        if kind=='composite': args.pop('treatment_probabilities')
    if kind=='projection':
        cfg.update(effect_modification=M.EffectModification(M.Linear(['V','W']),M.Modifiers(['V','W']),'difference'))
        cfg.pop('estimands')
    if kind=='natural': cfg.update(estimands=('ey_obs',))
    if kind=='unspecified': cfg.update(reduced_treatment_learner=None,treatment_learner=None,
          reduced_outcome_learner=LinearRegression(),reduced_mechanism_residual_learner=LinearRegression())
    if kind=='g': cfg['guard']=('g',) if guard else ()
    if kind=='q': cfg['guard']=('Q',) if guard else ()
    return DRTMLE(**cfg).fit(f,**args).single()

def read(r):
    s=r.estimator
    first=next(iter(r.estimates))
    e=r.estimates.get('ate',r.estimates[first])
    v=M.score_check(r)
    print('route',flexible(s,r.data),r.extra['drtmle'].guard_in_force,
          'point/se/status',round(e.psi,8),round(e.plugin_std_error,8),e.inference,e.support.label,
          'scores',len(v.rows),sum(not x.passed for x in v.rows),'corrections',len(correction_check(r,tolerance=1e-4).rows),
          'draws',len(r.repeats))
    if r.solved_corrections: return
    assert all(t.nuisance.reduced is t.nuisance.inner is None and all(x.reduction is None for x in t.fluctuations.values()) for t in r.repeats)

def compare(r,other):
    assert set(r.estimates)==set(other.estimates)
    for key,e in r.estimates.items():
        v=other.estimates[key]
        assert e.inference==v.inference
        np.testing.assert_allclose([e.psi,e.plugin_std_error],[v.psi,v.plugin_std_error],rtol=0,atol=1e-12)
        np.testing.assert_allclose(e.influence_curve,v.influence_curve,rtol=0,atol=1e-12)
        if e.inference=='influence_curve':
            np.testing.assert_allclose(e.ci,v.ci,rtol=0,atol=1e-12)

def extra(r):
    s=r.estimator
    print('means',[(k,round(v.psi,7)) for k,v in r.estimates.items()])
    loaded=loads(dumps(r))
    compare(r,loaded)
    compare(r,loaded.estimator.refit(loaded.data))
    print('saved and refit agree')
    for pair in [(.01,.99),(.25,.75)]:
        try: print('retarget',pair,s.retarget(r.data,r.nuisance,estimands=('ate',),g_bounds=pair)[0]['ate'].psi)
        except Exception as e: print('retarget',type(e).__name__,str(e)[:90])
    try: print('sweep',type(truncation_curve(r,bounds=[(.005,.995),(.01,.99)] )).__name__)
    except Exception as e: print('sweep',type(e).__name__,str(e)[:125])
    for test in ['placebo','random_common_cause','subset']:
        try:
            result=refute(r,tests=[test],n_replicates=3,random_state=361)
            print(test,str(result)[:285])
        except Exception as e: print(test,type(e).__name__,str(e)[:125])

cases='saved limit qr gr1 gr2 bi bi_unused q g cubic unspecified zero sample estimated_w empty strata foldwise pooled repeats twofold step cluster one allone zeroarm base units cap multi natural companion band boot estimated_g estimated_g_cap estimated_cf missing missing_cf composite projection'.split()
def go():
    install()
    warnings.simplefilter('ignore')
    print('boundary',[(k,simple(Means(k),1),simple(reduced('s'+str(k))['reduced_outcome_learner'],1)) for k in (3,4,5,100)])
    for kind in sys.argv[1:] or cases:
        print(kind,end=' ',flush=True)
        t=time.process_time()
        try:
            r=fitcase(kind)
            read(r)
            if kind=='saved': extra(r)
            if kind=='limit': print('treated',r.estimates['ey1'].psi)
            if not r.solved_corrections and kind!='projection':
                compare(r,fitcase(kind,()))
                print('ordinary agrees',round(time.process_time()-t,3))
            if kind=='estimated_g':
                print('experimental reason',r.estimates['ate'].support.reason[:130])
        except Exception as err: print(type(err).__name__,str(err)[:150])
        sys.stdout.flush()
if __name__=='__main__': go()
