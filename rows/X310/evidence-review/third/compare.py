import sys,importlib.abc,importlib.util,subprocess,contextlib,hashlib,traceback,warnings,struct
from pathlib import Path
base=Path(__file__).parent
mode=sys.argv[1]
if mode=='old':
    def git(*args):
        return subprocess.check_output(['git',*args])
    files={'./'+s:s for s in git('diff','--name-only','962e6322..2787f4b8','--','src').decode().splitlines()}
    class Old(importlib.abc.MetaPathFinder,importlib.abc.Loader):
        def find_spec(self,fullname,path=None,target=None):
            p='./src/'+fullname.replace('.','/')+'.py'
            if p in files:return importlib.util.spec_from_file_location(fullname,Path(p).resolve(),loader=self)
        def exec_module(self,module):
            path=Path(module.__file__).relative_to(Path.cwd()).as_posix()
            exec(compile(git('show','962e6322:'+path),path,'exec'),vars(module))
    sys.meta_path.insert(0,Old())
from tests.unit.test_few_folds import _fit,_frame,_columns,_estimator,ESTIMATORS,TMLE,SplitPlan,random_partition
from tests.unit.test_adaptive_iptw_truncation import CASES
from cleverly.estimators.serialize import load
from cleverly.sensitivity._derived import _derived_risk_ratio
from cleverly.sensitivity.omitted_variable import _bound_draws
from cleverly.validation import _learner_assessment as gap,planned_refits
from tests.unit.test_simulated_confounding_longitudinal import _ltmle,_panel,COLUMNS,CONTRAST,ConfounderStrengthGrid,simulated_confounding
import numpy as np
warnings.simplefilter('ignore')
assert hasattr(TMLE,'_retarget_draw')==(mode!='old')
def bits(*xs):
    h=hashlib.sha256()
    for x in xs:
        a=np.asarray(x,dtype='<f8')
        h.update(str(a.shape).encode()+a.tobytes())
    return h.hexdigest()
def estimate(e):
    if not e.supplies_inference:return bits(e.psi,e.plugin_std_error)
    return bits(e.psi,e.std_error,e.ci,e.pvalue,getattr(e,'influence_curve',None))
def show(q):
    return [estimate(e) for e in q.estimates.values()]
def frame(q):
    return bits(q.diagnostics.truncation_curve(bounds=[.05,.2]).frame.select_dtypes('number').values)
def point(k,b):
    r=_fit(TMLE,n_folds=k,repeats=b)
    r.save(base/'compare.bin')
    for a in [r,load(base/'compare.bin')]:
        print('fit',show(a),[show(d) for d in a.repeats])
        print('curve',frame(a))
        print('rr',estimate(_derived_risk_ratio(a,'ate')))
        print('bound',[bits(d.psi,d.curve) for d in _bound_draws(a,'ate','auto')])
        if k>=5:print('direct',[estimate(a.estimator.retarget(a.data,d.nuisance,estimands=['ate'],g_bounds=(.2,.8))[0]['ate']) for d in a.repeats])
def adaptive(k,b):
    r=CASES['repeats'].result(n_folds=max(3,k),repeats=b)
    print('adaptive',show(r),frame(r))
def long(k,b):
    r=_ltmle(n_folds=k,repeats=b,q_bounds=(-10.,10.)).fit(_panel(seed=0),**COLUMNS)
    print('long',show(r),[show(d) for d in r.repeats])
    x=simulated_confounding(r,CONTRAST,grid=ConfounderStrengthGrid(treatment=(0.,),outcome=(0.,.1)),random_state=3)
    print('confounding',x.complete,bits([c.estimate for c in x.cells]))
    kw=dict(estimand=CONTRAST,tests=('random_common_cause',),n_replicates=2,random_state=3)
    print('noise',planned_refits(r,**kw),bits(r.diagnostics.refute(**kw).tests[0].values))
    print('price',gap.learner_assessment(r,checks=('drift',),plan_only=True)['drift'].reading)
    print('replay',frame(r))
def boot(k,b):
    for kind in ESTIMATORS[:2 if b==1 else 1]:
        q=_estimator(kind,n_folds=k,repeats=b,n_bootstrap=4).fit(_frame().assign(j=np.arange(240)%20),**_columns(kind,id='j'))
        print('bootstrap',kind.__name__,show(q.single() if kind is TMLE else q))
def plan(k,b):
    from unittest.mock import patch
    r=_fit(TMLE,n_folds=k,repeats=b,split_plan=SplitPlan.from_folds([random_partition(240,k,seed=i+8) for i in range(b)]))
    actual=gap._point_gap_estimator
    def clear(r):
        a,x,y=actual(r)
        a.split_plan=None
        return a,x,y
    for fn in [actual,clear]:
        r.assessment_cache.clear()
        with patch.object(gap,'_point_gap_estimator',fn):
            print('plan',fn==clear,r.diagnostics.learners(checks=('overfit_gap',),random_state=0)['overfit_gap'].reading)
    print(r.repeats[0].estimates['ate'].summary())
with (base/(mode+'.txt')).open('w',encoding='utf8',newline='\n',buffering=1) as out,contextlib.redirect_stdout(out):
    for k,b in [(5,1),(5,3),(2,3)]:
        for fn in [point,adaptive,long,boot,plan]:
            print(k,b,fn.__name__)
            try:fn(k,b)
            except Exception:traceback.print_exc(file=out)
