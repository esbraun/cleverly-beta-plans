from replay3 import *
from trial3 import install
from check3 import mark
from cleverly.interventions import FittedPolicy,ModifiedPolicy
from cleverly.longitudinal import DynamicRegimen
from cleverly.estimators.serialize import dumps,loads
import time
warnings.simplefilter("ignore")
known=ModifiedPolicy("one",apply=lambda a,h: np.ones(len(a)),policy_kind="known")
plan=DynamicRegimen("q",(FittedPolicy("f",fit=lambda f:known,target="fold_average"),))
def inputs(tag):
    if tag in ("joint","late","hazard"):
        return case(412,True,node_bounds={2:(.065,1.)} if tag=="late" else {1:(.065,1.)},
             regimens={"zero":[0],"one":[1]} if tag=="joint" else {"one":[1]})
    r=np.random.default_rng(90000)
    i=np.arange(96)
    a=i%2
    w=r.normal(size=len(i))
    y=r.binomial(1,np.where(a,.08,.32))
    g=i//12
    weights=np.ones(len(i))
    opts={}
    regs={"zero":[0],"one":[1]}
    b=(.03,1.)
    if tag=="none": b=None
    if tag=="constant": y[:]=0
    if tag=="one-arm": y[a==1]=0
    if tag=="zero": weights[g==7]=0
    if tag=="upper": y=1-y; b=(0.,.97)
    if tag=="units": y=10.+20.*y; b=(10.6,30.); opts.update(q_bounds=(10.,30.))
    if tag=="split": g=i//6; opts.update(n_folds=5)
    if tag=="repeat": g=i//6; opts.update(n_folds=5,repeats=2)
    if tag=="policy": g=i//8; opts.update(n_folds=5); regs=[plan]
    if tag=="tiny": b=(1.e-12,1.)
    if tag=="empty": a[g!=1]=0
    df=pd.DataFrame(dict(w=w,g=g,a=a,y=y,wt=weights))
    data=LongitudinalData.from_frame(df,baseline=["w"],treatment=["a"],
        outcome="y",id="g",weights="wt")
    est=LTMLE(regs,n_folds=opts.pop("n_folds",1),random_state=0,simultaneous=False,
        treatment_learner=LogisticRegression(),outcome_learner=LinearRegression(),
        node_bounds={1:b} if b else None,cluster_variance="jackknife",**opts)
    return est,data
def go(tag):
    try:
        x,refs,ws=run(*inputs(tag))
        m=[mark(z) for z in refs]
        folds=[(u.failure,[v.converged for v in u.folds]) for z in refs for f in z.fits.values()
               for s in f.steps if (u:=s.fluctuation) and u.folds and not u.converged]
        return (len(refs),len(list(filter(bool,m))),sum(k is None for k,v in folds),
            [w.message for w in x.fit_warnings if "Bounded variance" in w.message],
            [(e.psi,e.std_error if e.supplies_inference else None,e.inference,e.support.label,
              e.ci if e.supplies_inference else None) for e in x.estimates.values()])
    except Exception as e: return (type(e).__name__,str(e)[:85])
tags="none tiny constant one-arm zero upper units empty split repeat policy joint late hazard".split()
start=time.process_time()
base={t:go(t) for t in tags}
install()
for t in tags:
    r=go(t)
    print(t,r[-1]==base[t][-1],*(r if len(r)==2 else (*r[:-1],[(round(p,5),round(s,6) if s else i,l) for p,s,i,l,c in r[-1]])),flush=True)
print("CPU seconds",time.process_time()-start)
