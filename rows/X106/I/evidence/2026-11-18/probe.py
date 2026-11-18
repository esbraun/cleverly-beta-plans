import argparse, json, resource, time
import numpy as np
import pandas as pd
from scipy.special import expit
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly import ATE, CausalStudy, PointTreatment
from cleverly.learners import GLM
from cleverly.estimators import TMLE, CTMLE, DRTMLE, AdaptiveIPTW, DoseResponseTMLE
from cleverly.longitudinal import LTMLE, SDR, IPSI, SequentialGComputation, SequentialIPW, ParametricGFormula, StructuralNestedMean
from cleverly.datasets import make_longitudinal

p=argparse.ArgumentParser();p.add_argument('--case');p.add_argument('--n',type=int);p.add_argument('--profile',action='store_true');a=p.parse_args()
n=a.n; rng=np.random.default_rng(20261114);case=a.case
w=rng.normal(size=(n,4)); treatment=rng.binomial(1,expit(.2*w[:,0]-.2*w[:,1]));y=rng.binomial(1,expit(-.4+.5*treatment+.3*w[:,0]-.2*w[:,1]))
frame=pd.DataFrame(w,columns=['W1','W2','W3','W4']);frame['A']=treatment;frame['Y']=y
cheap=dict(outcome_learner=GLM(family='binomial'),treatment_learner=LogisticRegression(max_iter=1000),n_folds=3,random_state=20261114)
metadata=dict(seed=20261114,p=4,learner='GLM binomial / sklearn logistic',folds=3,targets=1,threads=1)
if a.profile:
    import cProfile
    from threadpoolctl import threadpool_info
    profiler=cProfile.Profile();metadata['profiled_diagnostic']=True;metadata['threadpools']=threadpool_info()
if case.startswith('candidate_'):
    from cleverly.learners.library import default_library
    name=case.removeprefix('candidate_');library=dict(default_library('classification',random_state=20261114));engine=library[name]
    metadata.update(class_counts=np.bincount(treatment,minlength=2).tolist(),learner=repr(engine),folds=None,role='single default classification candidate; no SuperLearner orchestration')
    print(json.dumps({'event':'operation_start','case':case}),flush=True);start=time.perf_counter();profiler.enable() if a.profile else None;engine.fit(w,treatment);elapsed=time.perf_counter()-start;result=None
elif case.startswith('point_'):
    method=case.removeprefix('point_');kwargs=dict(cheap)
    if method=='default': kwargs=dict(random_state=20261114);method='tmle';metadata.update(learner='unmodified default SuperLearner library',folds=10)
    if method.startswith('ctmle_'):
        strategy=method.removeprefix('ctmle_');method='ctmle';kwargs['strategy']=strategy;metadata['ctmle_strategy']=strategy
        if strategy=='discrete':kwargs['candidates']=[[],['W1'],['W1','W2','W3','W4']]
        if strategy in ('lasso','derivative'):
            kwargs['lambdas']=[.1,.01];metadata['mechanism_path']='built-in L1 logistic path, penalties [0.1, 0.01]'
        if strategy=='learners':
            kwargs['treatment_candidates']=[LogisticRegression(max_iter=1000)];metadata['treatment_candidates']=['LogisticRegression(max_iter=1000)']
        if strategy=='oat':metadata['mechanism_design']='outcome-adaptive per-arm predictions'
        if strategy=='discrete':metadata['candidate_covariates']=[[],['W1'],['W1','W2','W3','W4']]
    if method=='iptw_onestep':method='iptw';kwargs['form']='one_step'
    cls={'tmle':TMLE,'ctmle':CTMLE,'drtmle':DRTMLE,'iptw':AdaptiveIPTW}[method]
    if method=='iptw':
        kwargs['outcome_learner']=LinearRegression();metadata['learner']='LinearRegression reduced-outcome / sklearn LogisticRegression treatment'
    if method=='drtmle':
        kwargs.update(reduced_outcome_learner=LinearRegression(),reduced_treatment_learner=LogisticRegression(max_iter=1000),reduced_mechanism_residual_learner=LinearRegression())
        metadata['reduced_learners']={'outcome':'LinearRegression','treatment':'LogisticRegression(max_iter=1000)','mechanism_residual':'LinearRegression'}
    engine=cls(estimands=('ate',),**kwargs)
    print(json.dumps({'event':'operation_start','case':case}),flush=True);start=time.perf_counter();profiler.enable() if a.profile else None;result=engine.fit(frame,outcome='Y',treatment='A',covariates=['W1','W2','W3','W4']);elapsed=time.perf_counter()-start
elif case.startswith('long_'):
    mode=case.removeprefix('long_'); frame,_=make_longitudinal(n=n,seed=20261114,censoring=False)
    cls={'tmle':LTMLE,'sdr':SDR,'ipsi':IPSI,'gcomp':SequentialGComputation,'ipw':SequentialIPW,'gformula':ParametricGFormula,'snmm':StructuralNestedMean}[mode]
    regimens={'always':1,'never':0}
    kwargs=dict(cheap);kwargs.update(simultaneous=False)
    if mode=='ipsi':
        from cleverly.interventions import Incremental
        regimens={'double':Incremental(2.),'half':Incremental(.5)}
    if mode=='gformula':kwargs.pop('outcome_learner');kwargs.update(n_draws=10);metadata['simulation_draws']=10
    if mode=='snmm':kwargs['regression_learner']=LinearRegression()
    engine=cls(regimens,**kwargs)
    metadata.update(p=2,times=2,regimens=2,targets=3,simultaneous=False)
    print(json.dumps({'event':'operation_start','case':case}),flush=True);start=time.perf_counter();profiler.enable() if a.profile else None;result=engine.fit(frame,outcome='Y',treatment=['A1','A2'],baseline=['W1','W2'],time_varying=[[],['L2']]);elapsed=time.perf_counter()-start
elif case=='dose':
    from cleverly.dose_response import DoseResponse
    dose=rng.normal(2.5+.6*w[:,0],1.2);frame['A']=dose;frame['Y']=rng.binomial(1,expit(-1+.5*dose-.08*dose*dose+.4*w[:,0]))
    engine=DoseResponseTMLE(DoseResponse.spanning((1.,4.),3,fractions=(.25,)),**cheap)
    metadata.update(doses=3,fractions=[.25],default_multiplier_draws=10000)
    print(json.dumps({'event':'operation_start','case':case}),flush=True);start=time.perf_counter();profiler.enable() if a.profile else None;result=engine.fit(frame,outcome='Y',treatment='A',covariates=['W1','W2','W3','W4']);elapsed=time.perf_counter()-start
elif case in ('continuous','continuous_ties','continuous_preflight'):
    from cleverly.survival import ContinuousSurvivalTMLE
    event_time=rng.exponential(1/np.exp(-1+.3*w[:,0]-.4*treatment));drop=rng.exponential(1/.15,size=n)
    t=np.minimum(event_time,drop);event=(event_time<=drop).astype(int)
    if case=='continuous_ties':t=np.ceil(t*2)/2
    frame=pd.DataFrame({'time':t,'event':event,'A':treatment,'W1':w[:,0]})
    engine=ContinuousSurvivalTMLE([1.,2.],n_folds=3,learner_folds=3,random_state=20261114)
    metadata.update(targets=8,causes=1,arms=2,learner_folds=3,p=1,learner='default Cox library / logistic propensity selection',folds=3,horizons=2,event_grid=int(np.unique(t[t<=2.]).size),followup_unique_times=int(np.unique(t).size),default_iterations=500)
    metadata['two_initial_array_lower_bound_mib']=32*n*metadata['event_grid']/2**20
    if case=='continuous_preflight':
        result=None;elapsed=None;metadata['guarded']='source_allocation_bound; no estimator fit attempted'
    else:
        print(json.dumps({'fixture':metadata}),flush=True)
        print(json.dumps({'event':'operation_start','case':case}),flush=True);start=time.perf_counter();profiler.enable() if a.profile else None;result=engine.fit(frame,time='time',event='event',treatment='A',baseline=['W1']);elapsed=time.perf_counter()-start
elif case in ('plot_conditional','plot_conditional_no_simultaneous'):
    from cleverly import ConditionalContrast
    from cleverly.bases import Modifiers, Linear
    plot_rng=np.random.default_rng(721);plot_w=plot_rng.uniform(-1,1,(n,2));plot_a=plot_rng.binomial(1,.5,n)
    plot_y=plot_rng.binomial(1,.25+.05*plot_w[:,1]+plot_a*(.15+.05*plot_w[:,0]))
    plot_frame=pd.DataFrame({'Y':plot_y,'A':plot_a,'W1':plot_w[:,0],'W2':plot_w[:,1]})
    metadata.update(seed=721,p=2,learner='sklearn LogisticRegression(max_iter=1000) for both nuisances',folds=1,cross_fit=False,targets=2,basis='Linear(W1), two terms',simultaneous=case=='plot_conditional',stage_times={})
    def checkpoint(stage,call):
        print(json.dumps({'event':'stage_start','stage':stage}),flush=True);before=time.perf_counter();answer=call();seconds=time.perf_counter()-before
        metadata['stage_times'][stage]=seconds;print(json.dumps({'event':'stage_end','stage':stage,'seconds':seconds}),flush=True);return answer
    print(json.dumps({'event':'operation_start','case':case}),flush=True);start=time.perf_counter();profiler.enable() if a.profile else None
    effect=checkpoint('construct_identify',lambda:CausalStudy(plot_frame,design=PointTreatment(outcome='Y',treatment='A',adjustment=('W1','W2'))).identify(ConditionalContrast(Modifiers(['W1'],domains={'W1':(-1,1)}),model=Linear(['W1']))))
    fit=checkpoint('estimate',lambda:effect.estimate(outcome_learner=LogisticRegression(max_iter=1000),treatment_learner=LogisticRegression(max_iter=1000),cross_fit=False,random_state=721,simultaneous=case=='plot_conditional'))
    result=checkpoint('effect_curve_conversion',lambda:fit.effect_curve());elapsed=time.perf_counter()-start
elif case=='variable_importance':
    from cleverly import variable_importance
    frame['B']=rng.binomial(1,expit(.2*w[:,1]))
    metadata.update(candidates=2,full_fits=2)
    print(json.dumps({'event':'operation_start','case':case}),flush=True);start=time.perf_counter();profiler.enable() if a.profile else None;result=variable_importance(frame,outcome='Y',candidates=['A','B'],covariates=['W1','W2','W3','W4'],estimator=TMLE(**cheap));elapsed=time.perf_counter()-start
elif case in ('ep','ep_cv','conditional','atmle','atmle_pooled'):
    from cleverly import ConditionalContrast, TrialWithExternalData, TrialATE
    from cleverly.bases import Modifiers, Linear
    if case.startswith('atmle'):
        frame['S']=rng.binomial(1,.4,size=n)
        effect=CausalStudy(frame,design=TrialWithExternalData(outcome='Y',treatment='A',adjustment=['W1','W2','W3','W4'],source='S')).identify(TrialATE(population='trial'))
        method='atmle'
        if case=='atmle_pooled':
            from cleverly import AdaptiveTMLEMethod
            method=AdaptiveTMLEMethod(form='pooled')
    else:
        if case=='ep_cv':
            w[:,0]=rng.uniform(-1,1,n);treatment=rng.binomial(1,expit(.2*w[:,0]-.2*w[:,1]));y=rng.binomial(1,expit(-.4+.5*treatment+.3*w[:,0]-.2*w[:,1]))
            frame['W1']=w[:,0];frame['A']=treatment;frame['Y']=y;metadata['fixture_modifier']='W1 uniform(-1,1), remaining W normal'
        question=ConditionalContrast(Modifiers(['W1'],domains={'W1':(-1.,1.) if case=='ep_cv' else (-10.,10.)}),model=None if case=='ep_cv' else Linear(['W1']))
        effect=CausalStudy(frame,design=PointTreatment(outcome='Y',treatment='A',adjustment=['W1','W2','W3','W4'])).identify(question);method='ep' if case in ('ep','ep_cv') else 'tmle'
    metadata.update(targets=1 if case.startswith('atmle') else 2)
    if case=='conditional':metadata.update(simultaneous=False,basis='Linear(W1), two terms')
    if case=='ep':metadata.update(sieve='fixed Linear(W1), two terms',default_sieve_cv=False)
    if case=='ep_cv':metadata.update(sieve='default additive cosine, sizes 1 through 6 selected by CV',default_sieve_cv=True)
    if case.startswith('atmle'):metadata.update(form='pooled' if case=='atmle_pooled' else 'cv',default_working_basis=True)
    print(json.dumps({'event':'operation_start','case':case}),flush=True);start=time.perf_counter();profiler.enable() if a.profile else None;result=effect.estimate(method,**cheap,**({'simultaneous':False} if case=='conditional' else {}));elapsed=time.perf_counter()-start
else: raise ValueError(case)
if a.profile:
    import io,pathlib,pstats
    profiler.disable()
    out=io.StringIO();stats=pstats.Stats(profiler,stream=out).strip_dirs().sort_stats('cumulative');stats.print_stats(50);stats.sort_stats('tottime').print_stats(35)
    profile_path=pathlib.Path(__file__).resolve().parent/f'profile-{case}-{n}.txt';profile_path.write_text(out.getvalue());metadata['profile_path']=profile_path.name
raw=fit if case.startswith('plot_conditional') else (result.single() if hasattr(result,'single') else result)
if hasattr(raw,'fluctuations'):
    metadata['targeting']={}
    for key,fluct in raw.fluctuations.items():
        reduction=getattr(fluct,'reduction',None)
        metadata['targeting'][key]={name:getattr(fluct,name) for name in ['n_iter','n_solver_calls','converged','failure','trace'] if hasattr(fluct,name)}
        if reduction is not None:metadata['targeting'][key]['reduction']={name:getattr(reduction,name) for name in ['rounds','converged','exit_reason'] if hasattr(reduction,name)}
if case in ('point_iptw','point_iptw_onestep') and hasattr(raw,'extra'):
    detail=raw.extra.get('adaptive_iptw');metadata['iptw_rounds']=getattr(detail,'rounds',None);metadata['iptw_stop']=getattr(detail,'stop',None)
if case.startswith('atmle') and hasattr(result,'fit'):metadata.update(atmle_passes=result.fit.passes,atmle_converged=result.fit.converged)
if case.startswith('ep') and hasattr(result,'sieve') and result.sieve is not None:metadata['chosen_sieve_size']=result.sieve.chosen
if hasattr(result,'estimates'):names=list(result.estimates)
elif hasattr(result,'single'):names=list(result.single().estimates)
else:names=[]
print(json.dumps(dict(case=case,n=n,operation_s=elapsed,peak_rss_resource_mib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024,metadata=metadata,estimate_names=names),default=lambda value:value.item() if isinstance(value,np.generic) else str(value)),flush=True)
