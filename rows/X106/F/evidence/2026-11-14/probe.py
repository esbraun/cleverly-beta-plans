"""X106 part F probe, copied from the assessment's plots/probe.py (immutable original).

Changes: no hard-coded sys.path (each arm sets PYTHONPATH=<worktree>/src); argv[3] is a JSON
object of plot keyword arguments; PDF bytes are recorded; the arm's import path, HEAD and
sentinel are recorded and a path outside $ARM_WORKTREE is refused; part F fixtures added.
Run with PYTHONDONTWRITEBYTECODE=1."""
import os, sys, json, time, resource, threading, io, warnings
from pathlib import Path
if len(sys.argv)>2 and int(sys.argv[2])>=1_000_000 and Path(__file__).with_name('defer-million.flag').exists():
    print(json.dumps({'case':sys.argv[1],'n':int(sys.argv[2]),'status':'scheduled_deferred','reason':'global heavy token yielded after 300k chunk; not a runtime attempt'}),flush=True)
    sys.exit(0)
for key in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[key]='1'
os.environ['MPLBACKEND']='Agg'
os.environ.setdefault('MPLCONFIGDIR','/tmp/scaling-mpl')
import psutil
proc=psutil.Process()
measurements={}
def measured(stage, call):
    print(json.dumps({'event':'stage_start','stage':stage}),flush=True)
    samples=[proc.memory_info().rss]; stop=threading.Event()
    def sample():
        while not stop.wait(.005): samples.append(proc.memory_info().rss)
    thread=threading.Thread(target=sample,daemon=True); thread.start(); start=time.perf_counter()
    try: return call()
    finally:
        elapsed=time.perf_counter()-start; samples.append(proc.memory_info().rss); stop.set(); thread.join()
        measurements[stage]={'seconds':elapsed,'start_rss_bytes':samples[0],'sampled_peak_rss_bytes':max(samples),'incremental_peak_rss_bytes':max(samples)-samples[0],'ending_rss_bytes':samples[-1]}
        print(json.dumps({'event':'stage_end','stage':stage,**measurements[stage]}),flush=True)

def imports():
    global np,pd,plt,plotting,LogisticRegression,LinearRegression
    import numpy as np
    import pandas as pd
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from sklearn.linear_model import LogisticRegression,LinearRegression
    from cleverly import plotting
    matplotlib.rcParams['svg.hashsalt']='x106f'
measured('imports',imports)
case=sys.argv[1]; n=int(sys.argv[2]); seed=721
plot_kwargs=json.loads(sys.argv[3]) if len(sys.argv)>3 else {}
import cleverly, inspect, subprocess
arm_root=os.environ.get('ARM_WORKTREE')
arm={'cleverly_file':cleverly.__file__,'worktree':arm_root,
     'sentinel_max_points':'max_points' in inspect.signature(plotting.influence).parameters}
if not arm_root or not os.path.realpath(cleverly.__file__).startswith(os.path.realpath(arm_root)+os.sep):
    print(json.dumps({'case':case,'n':n,'status':'refused','reason':'cleverly imported outside ARM_WORKTREE','arm':arm}),flush=True); sys.exit(2)
arm['head']=subprocess.run(['git','-C',arm_root,'rev-parse','HEAD'],capture_output=True,text=True).stdout.strip()

def point(n, repeats=1):
    from cleverly import ATE,CausalStudy,PointTreatment
    rng=np.random.default_rng(seed)
    w=rng.normal(size=(n,2)); a=rng.binomial(1,1/(1+np.exp(-.5*w[:,0])))
    y=rng.binomial(1,1/(1+np.exp(-(-.5+.8*a+.3*w[:,0]+.2*w[:,1]))))
    frame=pd.DataFrame({'Y':y,'A':a,'W1':w[:,0],'W2':w[:,1]})
    def fit():
        return CausalStudy(frame,design=PointTreatment(outcome='Y',treatment='A',adjustment=('W1','W2'))).identify(ATE()).estimate(outcome_learner=LogisticRegression(max_iter=1000),treatment_learner=LogisticRegression(max_iter=1000),cross_fit=(repeats>1),n_folds=2,repeats=repeats,random_state=seed)
    return measured('estimation',fit)

def fixture():
    if case in ('influence','influence_clustered','forest'):
        from cleverly.inference import make_estimate
        rng=np.random.default_rng(seed); values=rng.standard_t(5,size=n)
        cluster=np.arange(n)//20 if case=='influence_clustered' else None
        est=make_estimate('ate',.2,values,n=n,rule_widened=False,cluster=cluster)
        return est, {'cluster':cluster} if cluster is not None else {}
    if case in ('overlap','balance','calibration','calibration_report','balance_summary','repeats','forest_result'):
        fit=point(n,repeats=2 if case=='repeats' else 1)
        if case=='balance_summary':
            from cleverly.sensitivity import covariate_balance
            return measured('summary_preparation',lambda:covariate_balance(fit)),{}
        if case=='calibration_report':
            return measured('summary_preparation',lambda:fit.diagnostics.nuisance_models()),{}
        return fit,{}
    if case in ('weights','overlap_longitudinal','curve_longitudinal','weights_no_simultaneous','overlap_longitudinal_no_simultaneous','curve_longitudinal_no_simultaneous'):
        from cleverly.datasets import make_longitudinal_survival
        from cleverly.longitudinal import LTMLE
        frame,_=make_longitudinal_survival(n=n,seed=seed)
        def fit():
            return LTMLE({'always':1,'never':0},n_folds=1,random_state=seed,outcome_learner=LinearRegression(),treatment_learner=LogisticRegression(max_iter=1000),censoring_learner=LogisticRegression(max_iter=1000),simultaneous=('no_simultaneous' not in case)).fit(frame,outcome=['Y1','Y2'],treatment=['A1','A2'],baseline=['W1','W2'],time_varying=[[],['L2']],censoring=['C1','C2'])
        return measured('estimation',fit),{}
    if case=='curve_effect_ep':
        from cleverly import CausalStudy,PointTreatment,ConditionalContrast
        from cleverly.bases import Modifiers,Linear
        from cleverly.learners import GLM
        rng=np.random.default_rng(seed);w=rng.uniform(-1,1,(n,2));a=rng.binomial(1,.5,n)
        y=rng.binomial(1,.25+.05*w[:,1]+a*(.15+.05*w[:,0]))
        frame=pd.DataFrame({'Y':y,'A':a,'W1':w[:,0],'W2':w[:,1]})
        def fit_ep():
            return CausalStudy(frame,design=PointTreatment(outcome='Y',treatment='A',adjustment=('W1','W2'))).identify(ConditionalContrast(Modifiers(['W1'],domains={'W1':(-1,1)}),model=Linear(['W1']))).estimate('ep',outcome_learner=GLM(family='binomial'),treatment_learner=LogisticRegression(max_iter=1000),n_folds=3,random_state=seed)
        return measured('estimation',fit_ep),{}
    if case in ('curve_effect','curve_effect_no_simultaneous'):
        from cleverly import CausalStudy,PointTreatment,ConditionalContrast
        from cleverly.bases import Modifiers,Linear
        rng=np.random.default_rng(seed); w=rng.uniform(-1,1,(n,2)); a=rng.binomial(1,.5,n)
        y=rng.binomial(1,.25+.05*w[:,1]+a*(.15+.05*w[:,0]))
        frame=pd.DataFrame({'Y':y,'A':a,'W1':w[:,0],'W2':w[:,1]})
        def fit():
            return CausalStudy(frame,design=PointTreatment(outcome='Y',treatment='A',adjustment=('W1','W2'))).identify(ConditionalContrast(Modifiers(['W1'],domains={'W1':(-1,1)}),model=Linear(['W1']))).estimate(outcome_learner=LogisticRegression(max_iter=1000),treatment_learner=LogisticRegression(max_iter=1000),cross_fit=False,random_state=seed,simultaneous=(case!='curve_effect_no_simultaneous')).effect_curve()
        return measured('estimation',fit),{}
    if case=='overlap_three_arm':
        from cleverly.datasets import make_multi_arm
        from cleverly.estimators import TMLE
        frame,_=make_multi_arm(n=n,seed=seed)
        def fit():
            return TMLE(outcome_learner=LinearRegression(),treatment_learner=LogisticRegression(max_iter=1000),cross_fit=False,random_state=seed).fit(frame,outcome='Y',treatment='A').single()
        return measured('estimation',fit),{}
    if case.startswith('balance_p'):
        # prepared balance with many covariates: n subjects, P = int(case[9:]) covariates
        from cleverly import ATE,CausalStudy,PointTreatment
        from cleverly.sensitivity import covariate_balance
        p=int(case[len('balance_p'):]); rng=np.random.default_rng(seed)
        w=rng.normal(size=(n,p)); a=rng.binomial(1,1/(1+np.exp(-.4*w[:,0]))); y=rng.binomial(1,1/(1+np.exp(-(.5*a+w[:,0]))))
        frame=pd.DataFrame(w,columns=[f'W{i}' for i in range(p)]); frame['A']=a; frame['Y']=y
        def fit():
            return CausalStudy(frame,design=PointTreatment(outcome='Y',treatment='A',adjustment=tuple(f'W{i}' for i in range(p)))).identify(ATE()).estimate(outcome_learner=LogisticRegression(C=.1,max_iter=200),treatment_learner=LogisticRegression(C=.1,max_iter=200),cross_fit=False,random_state=seed)
        fitted=measured('estimation',fit)
        return measured('summary_preparation',lambda:covariate_balance(fitted)),{}
    if case=='zipper_large':
        # n is the replication count B; three estimands, coverage near 0.9
        import dataclasses
        from tests.unit.test_plotting_zipper import _study
        base=_study(n_replicates=2); rng=np.random.default_rng(seed); records=[]
        template={r.estimand:r for r in base.replications}
        for name,record in template.items():
            truth=float(record.truth); ratio=name=='rr'
            centre=rng.normal(0.0,1.0,size=n); half=np.full(n,1.6449)
            for i in range(n):
                lo,hi=centre[i]-half[i],centre[i]+half[i]
                lower,upper=(truth*np.exp(.1*lo),truth*np.exp(.1*hi)) if ratio else (truth+.1*lo,truth+.1*hi)
                records.append(dataclasses.replace(record,replicate=i,seed=i,lower=float(lower),upper=float(upper),covered=bool(lower<=truth<=upper)))
        return dataclasses.replace(base,replications=records,n_replicates=n),{}
    if case=='learners':
        from tests.unit.test_plotting_diagnostics import ensemble
        return ensemble.__wrapped__(),{}
    if case=='bootstrap':
        from cleverly.inference.bootstrap import BootstrapResult
        import inspect
        rng=np.random.default_rng(seed)
        return BootstrapResult(draws={'ate':rng.normal(.2,.03,size=1000)},n_requested=1000,n_failed=0,resampling='iid'),{}
    if case=='confounding':
        from tests.unit.test_plotting_confounding import fit
        from cleverly.sensitivity import contour_data
        return contour_data(fit.__wrapped__(),'ate',grid_size=26,grid_bounds=(.6,.6)),{}
    if case=='sensitivity':
        fit=point(n)
        return measured('sensitivity_preparation',lambda:fit.diagnostics.truncation_curve()),{}
    if case=='targeting':
        from tests.unit.test_plotting_targeting import _fit
        from cleverly.targeting_curves import targeting_fit
        fit,data,w=_fit(300)
        return targeting_fit(fit,data,{'S':w[:,0]},pair=(1.,0.),n_half_samples=50,random_state=seed),{}
    if case=='zipper':
        from tests.unit.test_plotting_zipper import _study
        return _study(n_replicates=100),{}
    raise ValueError(case)

out={'export_settings':{'svg.hashsalt':'x106f','svg_metadata':{'Date':None},'pdf_metadata':{'CreationDate':None}},'arm':arm,'plot_kwargs':plot_kwargs,'case':case,'n':n,'seed':seed,'fixture_seed':({'learners':0,'confounding':1,'targeting':3,'zipper':5}.get(case,seed)),'pid':os.getpid(),'measurements':measurements}
try:
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter('always')
        source,kwargs=measured('fixture_total',fixture)
        if case in ('curve_effect','curve_effect_no_simultaneous'):
            out['producer_simultaneous_present']=source.fit.simultaneous is not None
            out['producer_simultaneous_requested']=case=='curve_effect'
            out['projection_coefficients']=len(source.fit.estimates)
        if case in ('weights','overlap_longitudinal','curve_longitudinal','weights_no_simultaneous','overlap_longitudinal_no_simultaneous','curve_longitudinal_no_simultaneous'):
            out['producer_simultaneous_requested']='no_simultaneous' not in case
            out['producer_simultaneous_present']=source.simultaneous is not None
        function={'weights_no_simultaneous':'weights','overlap_longitudinal_no_simultaneous':'overlap','curve_longitudinal_no_simultaneous':'curve','forest_result':'forest','influence_clustered':'influence','balance_summary':'balance','calibration_report':'calibration','overlap_longitudinal':'overlap','curve_longitudinal':'curve','curve_effect':'curve','curve_effect_no_simultaneous':'curve','curve_effect_ep':'curve'}.get(case,case)
        function={'overlap_three_arm':'overlap','zipper_large':'zipper'}.get(case,'balance' if case.startswith('balance_p') else function)
        rasterize=plot_kwargs.pop('_rasterize',False)
        fig=measured('construction',lambda:getattr(plotting,function)(source,**kwargs,**plot_kwargs))
        # Revision R1 (small-data cells that were REVISE on cold-call noise): with
        # PROBE_WARM_REPEATS=k, k further warm calls are timed after the cold one and their
        # median is recorded as construction_warm; the cold stage stays as it was.
        warm=int(os.environ.get('PROBE_WARM_REPEATS','0'))
        if warm:
            times=[]
            for _ in range(warm):
                plt.close(fig)
                start=time.perf_counter(); fig=getattr(plotting,function)(source,**kwargs,**plot_kwargs); times.append(time.perf_counter()-start)
            times.sort()
            measurements['construction_warm']={'seconds':times[len(times)//2],'all_seconds':times,
                'incremental_peak_rss_bytes':measurements['construction']['incremental_peak_rss_bytes']}
        if rasterize:  # F1b, report only: rasterize the influence line in vector output
            for ax in fig.axes:
                for line in ax.lines:
                    if line.get_gid()=='cleverly-influence-curve': line.set_rasterized(True)
        out['rasterized']=bool(rasterize)
        measured('canvas_draw',fig.canvas.draw)
        counts={'axes':len(fig.axes),'lines':0,'line_vertices':0,'patches':0,'collection_offsets':0,'collection_segments':0}
        for ax in fig.axes:
            counts['lines']+=len(ax.lines);counts['patches']+=len(ax.patches)
            counts['line_vertices']+=sum(len(line.get_xdata()) for line in ax.lines)
            for item in ax.collections:
                counts['collection_offsets']+=len(item.get_offsets())
                if hasattr(item,'get_segments'):counts['collection_segments']+=len(item.get_segments())
        out['artists']=counts
        out['figure']={'size_inches':fig.get_size_inches().tolist(),'dpi':float(fig.dpi),'path_simplify':bool(plt.rcParams['path.simplify']),'path_simplify_threshold':float(plt.rcParams['path.simplify_threshold']),'agg_path_chunksize':int(plt.rcParams['agg.path.chunksize'])}
        for extension in ('png','svg','pdf'):
            stream=io.BytesIO()
            meta={'svg':{'Date':None},'pdf':{'CreationDate':None},'png':None}[extension]
            measured('save_'+extension,lambda:fig.savefig(stream,format=extension,metadata=meta))
            out[extension+'_sha256']=__import__('hashlib').sha256(stream.getvalue()).hexdigest()
            out[extension+'_bytes']=stream.tell()
        out['notes']=plotting.notes(fig)
        out['warnings']=list(dict.fromkeys(str(w.message) for w in caught))
        plt.close(fig)
    out['status']='ok'
except Exception as exc:
    import traceback
    out['status']='error';out['error']=repr(exc);out['traceback']=traceback.format_exc()
out['process_peak_rss_kib']=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
print(json.dumps(out),flush=True)
