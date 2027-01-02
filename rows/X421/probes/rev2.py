"""Run once per source tree, one thread. Compare + lines verbatim."""
from check import sample, fit, np, LogisticRegression
from hashlib import sha256
import warnings
from scipy.linalg import hadamard
from sklearn.linear_model import LinearRegression
from cleverly.estimators import TMLE
from cleverly.estimators.serialize import dumps, loads
from cleverly.interventions import Shift
from cleverly.msm import MSM
from cleverly.longitudinal import LTMLE, SDR
from cleverly.data.replicates import ReplicateDesign
import cleverly.learners.density as den

grids = []
original = den._grid
def trace(*a, **kw):
    g = original(*a, **kw)
    grids.append((g.n_total, sum(g.occupied), digest(g.edges.tobytes())))
    return g
den._grid = trace

def digest(x):
    return sha256(repr(x).encode()).hexdigest()[:16]

def signature(xs):
    return [(str(k), x.psi, x.std_error, x.ci, x.plugin_interval, x.inference,
             x.support.label, x.influence_curve.tobytes(), repr(x.bootstrap))
            for k,x in xs.items()]

seed = 42199173
def run(d, kind, **args):
    lr = LogisticRegression(C=np.inf, max_iter=5000, tol=1e-10)
    opts = dict(outcome_learner=lr, treatment_learner=lr, random_state=seed,
                simultaneous=False, density_bins=6)
    pol = [Shift(0.,cap=None), Shift(.2,cap=4.)]
    if kind in ('L','S'):
        est = (LTMLE if kind=='L' else SDR)(
            dict(zip(['natural','up'],pol)), reference='natural',
            pseudo_learner=LinearRegression(), n_folds=1, ratio='density', **opts)
        z = est.fit(d, outcome='Y', treatment=['A','B'], baseline=['W'],
                    time_varying=[[],[]], continuous_treatment=['A','B'], weights='wt')
    else:
        route = dict(policies=pol,ratio='density')
        opts.update(cross_fit=False)
        if kind=='M':
            route = dict(msm=MSM.linear(doses=(1.,2.5,4.)))
        if kind=='fixed':
            from cleverly.learners.crossfit import Folds, SplitPlan
            plan = SplitPlan.from_folds([Folds(assignment=(np.arange(len(d))//2)%5,n_folds=5)])
            opts.update(cross_fit=True,n_folds=5,split_plan=plan)
        if kind=='fold':
            opts.update(cross_fit=True,n_folds=5,repeats=3)
        if kind=='boot':
            opts.update(n_bootstrap=4)
        if kind=='BRR':
            from cleverly.learners.glm import GLM
            opts.update(outcome_learner=GLM(),treatment_learner=GLM())
            opts.update(replicate_variance='refit',density_bins=None)
        if kind=="half":
            opts.update(density_bins=None)
        if kind=='domain':
            opts.update(outcome_learner=LinearRegression())
        est = TMLE(**route, **opts)
        from cleverly.data.causal_data import CausalData
        data = CausalData.from_frame(d,outcome="Y",treatment="A",covariates=["W"],
                    treatment_kind="continuous",weights="wt",**args)
        z = est.fit(data).single()
        if kind=="fold":
            print("splits",digest([f.assignment[:500].tobytes() for f in z.split_plan.to_folds()]))
        if kind=='P':
            r = est.refit(z.data,random_state=seed)
            t,_ = est.retarget(z.data,z.nuisance,estimands=z.config.estimands,
                               conditions=z.config.support_conditions)
            print('replay',digest(signature(r.estimates)),digest(signature(t)))
    s = signature(z.estimates)
    if kind in ('L','S'):
        print('status',kind,[(k,v.inference,v.support.label) for k,v in z.estimates.items()])
    assert s == signature(loads(dumps(z)).estimates)
    return s, list(z.estimates.values())

refs = {}

def show(d,kind,**kw):
    grids.clear()
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter('always')
        try:
            s,x = run(d,kind,**kw)
            a = x[-1]
            if d.wt.min()>0:
                refs[kind] = x
            elif kind in refs:
                base = refs[kind]
                print("distance",kind, max(abs(i.psi-j.psi)/i.std_error for i,j in zip(base,x)),
                      max(abs(j.std_error/i.std_error-1) for i,j in zip(base,x)),
                      max(np.max(np.abs(np.subtract(i.ci,j.ci)))/i.std_error for i,j in zip(base,x)),
                      [(i.inference,i.support.label) for i in x]==[(i.inference,i.support.label) for i in base])
            print('+' if d.wt.min()>0 else '-',kind,digest(s),
                  a.psi,a.std_error,a.ci,a.inference,a.support.label,
                  [str(u.message)[:260] for u in w],
                  len(w),digest([(u.category.__name__,str(u.message)) for u in w]),
                  len(grids),str(grids[:2]),digest(grids))
            return a
        except Exception as err:
            if kind not in ("fixed","BRR"):
                raise
            print(kind,type(err).__name__,str(err)[:700])

d,e = sample(38)
for f in d,e:
    f['B'] = f.A*.3+np.sin(np.arange(len(f)))+2
    f['unit'] = np.arange(len(f))//2
    for k in ['P','M','L','S','fixed','fold','boot']:
        show(f,k,**(dict(id='unit') if k in ('fixed','fold','boot') else {}))
e.loc[e.wt==0,'unit'] = np.arange(60)//2
show(e,'fold',id='unit')
show(e,'boot',id='unit')
b,_ = sample(39,1280)
g = np.arange(len(b))//40
b['unit'],b['st'] = g,g//2
cols = []
for j,h in enumerate(hadamard(32)[:,1:17]):
    cols.append('r'+str(j))
    b[cols[-1]] = 2.*((g%2==0)==(h[g//2]>0))
show(b,'BRR',id='unit',replicates=ReplicateDesign(columns=tuple(cols),type='BRR',strata='st'))
show(b.assign(wt=b.r0), 'half', id='unit')
r = np.random.default_rng([42199,8317,88,5,2])
g = np.arange(800)//8
w = r.normal(size=800)
a = 2+.5*w+r.normal(size=800)
import pandas as pd
u = pd.DataFrame(dict(W=w,A=a,unit=g,Y=.4*a+w+r.normal(size=100)[g]+r.normal(size=800)))
x,y = [show(u.assign(wt=(np.arange(800)%2==j).astype(float)), 'domain',id='unit')
       for j in range(2)]
if x and y:
    c = np.bincount(g, x.influence_curve-y.influence_curve)
    print('paired', x.psi-y.psi, np.linalg.norm(c)/800, np.hypot(x.std_error,y.std_error))

from cleverly.estimators.dose_response import DoseResponseTMLE,DoseResponse,make_estimate
from scipy.special import expit
r = np.random.default_rng(4)
w = r.normal(size=500)
a = r.normal(2.5+.6*w,1.2)
d = pd.DataFrame(dict(Y=r.binomial(1,expit(-1+.5*a-.08*a*a+.4*w)),
                      A=a,W=w,wt=1.05+.3*(np.arange(500)%3)))
extra = d[d.A.between(d.A.quantile(.1),d.A.quantile(.9))].sample(60,random_state=1)
e = pd.concat([d,extra.assign(wt=0.,A=extra.A+1e-7)],ignore_index=True)
def dose(f, strat):
    lr = LogisticRegression(C=np.inf,max_iter=5000,tol=1e-10)
    with warnings.catch_warnings(record=True) as ws:
        z = DoseResponseTMLE(DoseResponse.spanning((1.,4.),3,fractions=(.25,)),
            outcome_learner=lr,treatment_learner=lr,random_state=0,cross_fit=False,
            density_bins=20).fit(f.assign(S=(f.W>0).astype(int)), outcome='Y',
            treatment='A',covariates=['W','S'] if strat else ['W'],weights='wt',strata=['S'] if strat else None)
    print('dose',len(f),digest(signature(z.estimates)),[s.rows for s in z.pair_support],
          digest([str(q.message) for q in ws]))
    return z
for strat in False,True:
    x,y = dose(d,strat),dose(e,strat)
    for k,v in x.estimates.items():
        ref = make_estimate(k,v.psi,np.r_[v.influence_curve*560/500,np.zeros(60)],
              n=560,cluster=None,scale='level',alpha=v.alpha,inference=v.inference,
              support=v.support,rule_widened=False,skew_interval=True)
        t = y.estimates[k]
        print('mapped', (t.psi-ref.psi)/ref.std_error,t.std_error/ref.std_error-1,
              np.max(np.abs(np.subtract(t.ci,ref.ci)))/ref.std_error)
u,_ = sample(16,980)
u.A = (u.A-u.A.min())*3/np.ptp(u.A)+1
u.loc[u.A.idxmin(),'wt'] = 0.
for f in (u[u.wt>0],u):
    try:
        fit(f,None,.5,True)
        print('accepted')
    except Exception as err:
        print(type(err).__name__,str(err))
