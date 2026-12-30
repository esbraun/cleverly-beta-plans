"""D1. Every number of default fits, for a comparison of two source trees. Usage: screen.py out first last"""
import sys,json,time,warnings
import numpy as np,pandas as pd
from scipy.special import expit
from sklearn.linear_model import LogisticRegression,LinearRegression
import cleverly
from cleverly import ReplicateDesign
from cleverly.data import CausalData
from cleverly.estimators import TMLE
from cleverly.longitudinal import LTMLE,LongitudinalData
from cleverly.msm import MSM
warnings.filterwarnings('ignore')
def design(a,v):
    v=np.asarray(v,dtype=float).reshape(-1)
    return np.column_stack([np.ones(len(v)),np.full(len(v),float(a)),v])
LR=lambda:LogisticRegression(max_iter=1000)

def jk(d,J):
    names=[f'r{i}' for i in range(J)]
    for i,k in enumerate(names): d[k]=d.wt*(d.g!=i)*J/(J-1)
    return ReplicateDesign(tuple(names),'JK1')

def point(seed,J,m,rare,arms=2):
    r=np.random.default_rng(seed); n=J*m; g=np.repeat(np.arange(J),m); W=r.normal(size=n)+.4*r.normal(size=J)[g]
    A=r.binomial(1,expit(.5*W)) if arms==2 else r.integers(arms,size=n)
    p=expit((-.2,-3.,-4.5)[rare]+.5*W+.5*A); Y=r.binomial(1,p)
    return pd.DataFrame(dict(g=g,W=W,A=A,Y=Y,C=np.clip(p+r.normal(0,.15,n),0,1),wt=r.uniform(.5,2,n)))

def panel(seed,J,m,rare):
    r=np.random.default_rng(seed); n=J*m; g=np.repeat(np.arange(J),m); w=r.normal(size=n)+.4*r.normal(size=J)[g]
    a1=r.binomial(1,expit(.4*w)).astype(float); b=(-1.,-3.,-4.5)[rare]
    y1=r.binomial(1,expit(b+.4*w+.4*a1)).astype(float)
    l1=r.binomial(1,expit(.2+.5*a1+.3*w)).astype(float); a2=r.binomial(1,expit(-.2+a1+.4*l1)).astype(float)
    y2=np.maximum(y1,r.binomial(1,expit(b+.4*w+.5*l1+.4*a2)))
    return pd.DataFrame(dict(g=g,w=w,a1=a1,l1=l1,a2=a2,y1=y1,y2=y2,wt=r.uniform(.5,2,n)))

def fit(cell,seed,rare,**opts):
    kind,route=cell.split('-'); J=40; m=24 if kind.startswith('p') and route=='R' else 8
    kw=dict(random_state=0,simultaneous=False,**opts)
    kw|=dict(cluster_variance='jackknife') if route=='J' else dict(replicate_variance='refit')
    if kind.startswith('p'):
        d=point(seed,J,m,rare,3 if kind=='p3' else 2)
        kw|=dict(cross_fit=True,n_folds=2) if route=='J' else dict(cross_fit=False)
        kw|=dict(outcome_learner=LinearRegression() if kind=='pc' else LR(),treatment_learner=LR())
        kw['estimands']=('ey','ate') if kind in('pc','p3') else ('ate','rr','or','att')
        if kind=='pc': kw['q_bounds']=(0.,1.)
        if kind=='pone': kw|=dict(targeting='one_step',estimands=('ey','ate'))
        if kind=='pmsm': kw|=dict(estimands=('msm',),msm=MSM(design=design,design_kind='known',terms=('one','a','w')))
        args=dict(outcome='C' if kind=='pc' else 'Y',treatment='A',covariates=['W'],weights='wt')
        args|=dict(id='g') if route=='J' else dict(replicates=jk(d,J))
        x=TMLE(**kw).fit(CausalData.from_frame(d,**args))
        return x.single() if hasattr(x,'single') else x
    d=panel(seed,J,m,rare)
    kw['n_folds']=2 if route=='J' else 1
    kw|=dict(outcome_learner=LR(),treatment_learner=LR(),pseudo_learner=LinearRegression())
    args=dict(treatment=['a1','a2'],baseline=['w'],weights='wt')
    if kind=='surv': d.loc[d.y1==1,['l1','a2']]=np.nan
    if kind in('haz','haz1'): del kw['pseudo_learner']
    if kind=='l2': args|=dict(outcome='y2',time_varying=[[],['l1']])
    else:
        args|=dict(outcome=['y1','y2'],time_varying=[[],['l1']])
        if kind in('haz','haz1'):
            args|=dict(treatment='a1',time_varying=None)
            kw|=dict(survival_model='hazard',targeting='one_step' if kind=='haz1' else 'iterative')
    regs={'one':[1],'zero':[0]} if kind in('haz','haz1') else {'one':[1,1],'zero':[0,0]}
    args|=dict(id='g') if route=='J' else dict(replicates=jk(d,J))
    if args['time_varying'] is None: del args['time_varying']
    return LTMLE(regs,**kw).fit(LongitudinalData.from_frame(d,**args))

CELLS=[f'{k}-{r}' for k in('p','pc','p3','pone','pmsm','l2','surv','haz','haz1') for r in 'JR']

def record(cell,seed,rare,**o):
    t=time.process_time()
    try:
        x=fit(cell,seed,rare,**o)
        out={k:[float(e.psi),str(e.inference),float(e.variance) if e.variance is not None else None,
                list(map(float,e.ci)) if e.supplies_inference else None,
                [str(v[1]) for v in getattr((e.jackknife or e.replicate),'failures',())] if (e.jackknife or e.replicate) else None] for k,e in x.estimates.items()}
        full=bool(x.converged) if hasattr(x,'converged') else all(f.converged for f in x.repeats[0].fluctuations.values())
    except Exception as err: out={'error':f'{type(err).__name__} {str(err)[:200]}'}; full=None
    return dict(cell=cell,seed=seed,rare=rare,opts={k:str(v) for k,v in o.items()},full=full,out=out,cpu=round(time.process_time()-t,2))

if __name__=='__main__':
    with open(sys.argv[1],'w') as f:
        for seed in range(int(sys.argv[2]),int(sys.argv[3])):
            for cell in CELLS:
                for rare in (0,1,2):
                    print(json.dumps(record(cell,seed,rare)),file=f,flush=True)
