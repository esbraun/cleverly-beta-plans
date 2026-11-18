import argparse, json, resource, time, faulthandler
faulthandler.dump_traceback_later(15,repeat=False)
import numpy as np
import pandas as pd
from scipy.special import expit
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly import ATE, CausalStudy, PointTreatment
from cleverly.learners import GLM
from cleverly.estimators import TMLE, CTMLE, DRTMLE, AdaptiveIPTW, DoseResponseTMLE
from cleverly.longitudinal import LTMLE, SDR, IPSI, SequentialGComputation, SequentialIPW, ParametricGFormula, StructuralNestedMean
from cleverly.datasets import make_longitudinal
faulthandler.cancel_dump_traceback_later()

p=argparse.ArgumentParser();p.add_argument('--case');p.add_argument('--n',type=int);p.add_argument('--times',type=int,default=2);a=p.parse_args()
n=a.n; rng=np.random.default_rng(20261114);case=a.case
w=rng.normal(size=(n,4)); treatment=rng.binomial(1,expit(.2*w[:,0]-.2*w[:,1]));y=rng.binomial(1,expit(-.4+.5*treatment+.3*w[:,0]-.2*w[:,1]))
frame=pd.DataFrame(w,columns=['W1','W2','W3','W4']);frame['A']=treatment;frame['Y']=y
cheap=dict(outcome_learner=GLM(family='binomial'),treatment_learner=LogisticRegression(max_iter=1000),n_folds=3,random_state=20261114)
metadata=dict(seed=20261114,p=4,learner='GLM binomial / sklearn logistic',folds=3,targets=1,threads=1)
if case.startswith('point_'):
    method=case.removeprefix('point_');kwargs=dict(cheap)
    if method=='default': kwargs=dict(random_state=20261114);method='tmle';metadata.update(learner='unmodified default SuperLearner library',folds=10)
    cls={'tmle':TMLE,'ctmle':CTMLE,'drtmle':DRTMLE,'iptw':AdaptiveIPTW}[method]
    if method=='drtmle':kwargs.update(reduced_outcome_learner=LinearRegression(),reduced_treatment_learner=LogisticRegression(max_iter=1000),reduced_mechanism_residual_learner=LinearRegression())
    engine=cls(estimands=('ate',),**kwargs)
    start=time.perf_counter();result=engine.fit(frame,outcome='Y',treatment='A',covariates=['W1','W2','W3','W4']);elapsed=time.perf_counter()-start
elif case.startswith('long_'):
    mode=case.removeprefix('long_'); frame,_=make_longitudinal(n=n,seed=20261114,censoring=False)
    cls={'tmle':LTMLE,'sdr':SDR,'ipsi':IPSI,'gcomp':SequentialGComputation,'ipw':SequentialIPW,'gformula':ParametricGFormula,'snmm':StructuralNestedMean}[mode]
    regimens={'always':1,'never':0}
    kwargs=dict(cheap);kwargs.update(simultaneous=False)
    if mode in ('sdr','tmle','ipsi'):
        kwargs['pseudo_learner']=LinearRegression();metadata['pseudo_learner']='sklearn LinearRegression'
    if mode in ('gcomp','ipw','gformula'):
        kwargs.update(n_folds=1,treatment_learner=GLM(family='binomial'))
        metadata.update(folds=1,learner='parametric GLM')
    if mode=='gcomp':kwargs['pseudo_learner']=GLM()
    if mode=='ipw':kwargs.pop('outcome_learner')
    if mode=='ipsi':
        from cleverly.interventions import Incremental
        regimens={'double':Incremental(2.),'half':Incremental(.5)}
    if mode=='gformula':kwargs.pop('outcome_learner');kwargs.update(n_draws=10,covariate_types={'L2':'normal'},treatment_learner=GLM());metadata.update(simulation_draws=10,derivative_draws=10,covariate_types={'L2':'normal'})
    if mode=='snmm':kwargs['regression_learner']=LinearRegression()
    engine=cls(regimens,**kwargs)
    metadata.update(p=2,times=2,regimens=2,targets=3,simultaneous=False)
    start=time.perf_counter();result=engine.fit(frame,outcome='Y',treatment=['A1','A2'],baseline=['W1','W2'],time_varying=[[],['L2']]);elapsed=time.perf_counter()-start
elif case in ('hazard','hazard_t4','hazard_t8','survival_ctmle','survival_drtmle'):
    from cleverly.datasets import make_point_survival
    from cleverly.longitudinal import LongitudinalData, SurvivalCTMLE, SurvivalDRTMLE
    if case.startswith('hazard_t'):a.times=int(case.removeprefix('hazard_t'))
    grid=list(range(1,a.times+1))
    frame,_=make_point_survival(n=n,seed=20261114,n_times=a.times)
    data=LongitudinalData.from_time_to_event(frame,time='time',event='event',treatment='A',baseline=['W1','W2'],grid=grid)
    cls=LTMLE if case.startswith('hazard') else {'survival_ctmle':SurvivalCTMLE,'survival_drtmle':SurvivalDRTMLE}[case]
    kwargs=dict(cheap,simultaneous=False,horizons=grid,survival_model='hazard')
    kwargs.update(censoring_learner=LogisticRegression(max_iter=1000))
    if case=='survival_ctmle':
        kwargs.pop('treatment_learner');kwargs.pop('censoring_learner');kwargs.update(selection_folds=3)
        metadata['learner']='binomial GLM event hazard / internal candidate main-term logistic mechanisms'
    if case=='survival_drtmle':metadata['reduced_regression']='fixed401-bin Gaussian kernel /21bandwidth candidates'
    engine=cls({'always':1,'never':0},**kwargs)
    metadata.update(p=2,times=a.times,regimens=2,targets=3*a.times,simultaneous=False,survival_model='hazard',expanded_person_time_rows=int(np.sum(frame['time'])))
    start=time.perf_counter();result=engine.fit(data);elapsed=time.perf_counter()-start
elif case in ('learned','msm','mtp','long_default'):
    from cleverly.longitudinal import LearnedRegimen
    from cleverly.msm import MSM
    from cleverly.interventions import Shift
    frame,_=make_longitudinal(n=n,seed=20261114,censoring=False)
    kwargs=dict(cheap,simultaneous=False,pseudo_learner=LinearRegression())
    metadata['pseudo_learner']='sklearn LinearRegression'
    regimens={'always':1,'never':0}
    fitkwargs=dict(outcome='Y',treatment=['A1','A2'],baseline=['W1','W2'],time_varying=[[],['L2']])
    if case=='learned':regimens=LearnedRegimen();metadata.update(policy_learning='outer-fold backward plug-in')
    if case=='msm':
        def design(label,horizon,frame):return np.column_stack((np.ones(len(frame)),np.full(len(frame),{'always':2.,'never':0.}[label])))
        kwargs['msm']=MSM(design=design,terms=('intercept','duration'),design_kind='known')
    if case=='mtp':
        frame['A1']=.4*np.asarray(frame['W1'])+rng.normal(size=n)
        frame['L2']=.6*np.asarray(frame['W1'])+.3*np.asarray(frame['A1'])+rng.normal(size=n)
        frame['A2']=.3*np.asarray(frame['L2'])+.2*np.asarray(frame['A1'])+rng.normal(size=n)
        frame['Y']=rng.binomial(1,expit(-.4+.3*np.asarray(frame['A1'])+.4*np.asarray(frame['A2'])+.3*np.asarray(frame['L2'])))
        regimens={'natural':Shift(0.,cap=None),'up':Shift(.2,cap=None)}
        fitkwargs['continuous_treatment']=['A1','A2'];kwargs['density_bins']=10;metadata['density_bins']=10
    if case=='long_default':kwargs=dict(random_state=20261114);metadata.update(learner='unmodified default SuperLearner library',folds=10,simultaneous=True)
    engine=LTMLE(regimens,**kwargs)
    metadata.update(p=2,times=2,regimens=1 if case=='learned' else 2)
    start=time.perf_counter();result=engine.fit(frame,**fitkwargs);elapsed=time.perf_counter()-start
elif case in ('dose','dose_fixed'):
    from cleverly.dose_response import DoseResponse
    dose=rng.normal(2.5+.6*w[:,0],1.2);frame['A']=dose;frame['Y']=rng.binomial(1,expit(-1+.5*dose-.08*dose*dose+.4*w[:,0]))
    kwargs=dict(cheap)
    if case=='dose_fixed':kwargs['density_bins']=10
    engine=DoseResponseTMLE(DoseResponse.spanning((1.,4.),3,fractions=(.25,)),**kwargs)
    metadata.update(doses=3,fractions=[.25],default_multiplier_draws=10000,density_bin_configuration='fixed10' if case=='dose_fixed' else 'growing_default')
    start=time.perf_counter();result=engine.fit(frame,outcome='Y',treatment='A',covariates=['W1','W2','W3','W4']);elapsed=time.perf_counter()-start
elif case in ('continuous','continuous_ties'):
    from cleverly.survival import ContinuousSurvivalTMLE
    event_time=rng.exponential(1/np.exp(-1+.3*w[:,0]-.4*treatment));drop=rng.exponential(1/.15,size=n)
    t=np.minimum(event_time,drop);event=(event_time<=drop).astype(int)
    if case=='continuous_ties':t=np.ceil(t*2)/2
    frame=pd.DataFrame({'time':t,'event':event,'A':treatment,'W1':w[:,0]})
    engine=ContinuousSurvivalTMLE([1.,2.],n_folds=3,learner_folds=3,random_state=20261114)
    metadata.update(p=1,learner='default Cox library / logistic propensity selection',folds=3,horizons=2,event_grid=int(np.unique(t).size),default_iterations=500)
    start=time.perf_counter();result=engine.fit(frame,time='time',event='event',treatment='A',baseline=['W1']);elapsed=time.perf_counter()-start
elif case in ('ep','conditional','atmle'):
    from cleverly import ConditionalContrast, TrialWithExternalData, TrialATE
    from cleverly.effect_modification import Modifiers
    from cleverly.basis import Linear
    if case=='atmle':
        frame['S']=rng.binomial(1,.4,size=n)
        effect=CausalStudy(frame,design=TrialWithExternalData(outcome='Y',treatment='A',adjustment=['W1','W2','W3','W4'],source='S')).identify(TrialATE(population='trial'))
        method='atmle'
    else:
        question=ConditionalContrast(Modifiers(['W1'],domains={'W1':(-5.,5.)}),model=Linear(['W1']))
        effect=CausalStudy(frame,design=PointTreatment(outcome='Y',treatment='A',adjustment=['W1','W2','W3','W4'])).identify(question);method='ep' if case=='ep' else 'tmle'
    metadata.update(targets=2)
    start=time.perf_counter();result=effect.estimate(method,**cheap,simultaneous=False);elapsed=time.perf_counter()-start
else: raise ValueError(case)
if hasattr(result,'estimates'):names=list(result.estimates)
elif hasattr(result,'single'):names=list(result.single().estimates)
else:names=[]
metadata['targets']=len(names)
if getattr(result,'selection',None):
    metadata['selection_folds']=3
    metadata['selection_paths']={str(k):dict(positions=len(v.moves),selected=int(v.selected),search_steps=list(v.n_steps),all_path_solvers_converged=bool(all(v.converged))) for k,v in result.selection.items()}
if getattr(result,'drift',None):
    metadata['drift_records']={str(k):dict(iterations=int(v.n_iter),reductions=len(v.reductions),converged=bool(v.converged)) for k,v in result.drift.items()} if all(hasattr(v,'n_iter') for v in result.drift.values()) else {str(k):'see warnings for convergence' for k in result.drift}
if case in ('dose','dose_fixed'):
    from cleverly.learners.density import default_density_bins
    metadata.update(quadrature_nodes=int(result.n_nodes),density_bins=10 if case=='dose_fixed' else default_density_bins(n),quadrature_shift_in_se=float(result.quadrature_shift))
print(json.dumps(dict(case=case,n=n,operation_s=elapsed,peak_rss_resource_mib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024,metadata=metadata,estimate_names=names)),flush=True)
