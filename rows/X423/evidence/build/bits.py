"""Run once per checkout with its PYTHONPATH and the invariant battery as argv[1]."""
import dataclasses as dc, hashlib, json, runpy, sys, warnings
import numpy as np
from tests.unit import test_stopping_rule_longitudinal as panel, test_hazard_targeting_rules as hz, test_drtmle_missing as mar, test_drtmle_projection_once as proj
from cleverly.estimators import TMLE, DRTMLE, CTMLE
from tests.conftest import linear_drtmle,linear_in_sample,SELECTOR_CONFIGS
t=runpy.run_path(sys.argv[1])
def encode(x):
    if type(x).__name__ in ("UnfittedOutcome","UnfittedPropensity"):return type(x).__name__
    if isinstance(x,np.ndarray):
        return [x.dtype.str,x.shape,hashlib.sha256(x.tobytes()).hexdigest() if not x.dtype.hasobject else encode(x.tolist())]
    if isinstance(x,(float,np.floating)):return np.asarray(x).tobytes().hex()
    if isinstance(x,(str,int,bool,type(None),np.integer,np.bool_)):return str(x)
    if isinstance(x,dict):return [(str(k),encode(v)) for k,v in x.items()]
    if isinstance(x,(tuple,list)):return [encode(i) for i in x]
    if dc.is_dataclass(x) and not isinstance(x,type):
        return {f.name:encode(object.__getattribute__(x,f.name)) for f in dc.fields(x) if f.name not in ('estimator','elapsed','duration','elapsed_seconds')}
    return type(x).__name__
def audit(label,fn):
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter('always')
        obj=fn()
    h=hashlib.sha256()
    def add(x):
        h.update(json.dumps(encode(x),sort_keys=True).encode())
    add(t['metadata'](obj))
    add([(w.category.__name__,str(w.message)) for w in caught])
    add(getattr(obj,'fit_warnings',()))
    for name,e in obj.estimates.items():
        add([name,t['metadata'](e),e.psi,e.influence_curve])
        if e.supplies_inference:add([e.std_error,e.ci])
    for key in ('fluctuations','stacks','msm_fits','fits'):
        if hasattr(obj,key):add(getattr(obj,key))
    print(label,h.hexdigest(),len(obj.estimates),len(caught),[t['metadata'](e)[3:] for e in obj.estimates.values()],flush=True)
def weighted(d):
    return d.assign(wt=1.05+.3*(np.arange(len(d))%3))
for name,ch in [('ordinary','W'),('iptw','W'),('ctmle_ordered','W'),('drtmle','Z'),('analytic_ate','W'),('direct_ate','Z'),('direct_ate','Zdefault'),('analytic_regimen','W')]:
    audit(name+ch,lambda:t['build'](name,ch,t['prepare'](name,ch),[]))
d=weighted(t['frame']('drtmle','Z'))
for rule in ['scaled_var','sample_size']:
    for targeting in ['iterative','one_step']:
        audit(rule+targeting,lambda:TMLE(**linear_in_sample(stopping=rule,targeting=targeting,estimands=('ate',))).fit(d,outcome='Y',treatment='A',weights='wt').single())
    for order in ['drtmle','benkeser']:
        audit(rule+order,lambda:DRTMLE(**linear_drtmle(update_order=order,stopping=rule,cross_fit=False,estimands=('ate',))).fit(d,outcome='Y',treatment='A',weights='wt').single())
    audit(rule+'ctmle',lambda:CTMLE(strategy='ordered',**linear_in_sample(stopping=rule,estimands=('ate',)),**SELECTOR_CONFIGS['ordered']).fit(weighted(t['frame']('ctmle_ordered','W')),outcome='Y',treatment='A',weights='wt').single())
    audit(rule+'sequential',lambda:panel.end_of_study(rule))
    audit(rule+'msm',lambda:panel.working_model(rule))
    audit(rule+'hazard',lambda:hz._fit(hz.ArmOnly(),stopping=rule))
audit('projection',lambda:proj.build(weighted(proj.sample(n=400)),False,inputs={'weights':'wt'}))
audit('missing',lambda:mar._estimator().fit(weighted(mar._trial()),outcome='Y',treatment='A',covariates=['W1','W2'],delta='Delta',weights='wt').single())
from pathlib import Path
folder=Path(__file__).parents[2]/'probes'
sys.path.insert(0,str(folder))
text=(folder/'routes.py').read_text().split('for case in ')[0]
exec(text.replace('    a,b=fit(data),fit(p)','    audit(case,lambda:fit(data))\n    return'))
for case in 'ATE RiskRatio OddsRatio CounterfactualMean policy mar panel panelMean analytic cv appendix'.split():
    run(case)
