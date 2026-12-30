import warnings; warnings.simplefilter('ignore')
import numpy as np,pandas as pd,collections
from sklearn.dummy import DummyClassifier,DummyRegressor
from cleverly.estimators import TMLE
from cleverly.learners.crossfit import Folds
from cleverly.msm import MSM
def design(arm,data): return np.column_stack([np.ones(len(data['x'])),np.broadcast_to(arm,len(data['x']))])
model=MSM(design=design,terms=('intercept','arm'),link='identity',design_kind='known')
def fit(z,f,cols=None,**kw):
    o=dict(n_folds=5,random_state=0,simultaneous=False,n_jobs=1,q_bounds=(0.,20.),g_bounds=(.05,.95),outcome_learner=DummyRegressor(),treatment_learner=DummyClassifier(),targeting_scheme='fold')
    e=TMLE(**(o|kw)); u,l=np.unique(f,return_inverse=True)
    e._frozen_folds=(Folds(l,len(u)),); e._frozen_seeds=(0,)
    b=e.fit(z,outcome='y',treatment='a',covariates=['x'],**({'weights':'w'}|(cols or {}))); return b.single() if hasattr(b,'single') else b
def run(tag,gen,R,truth,pick=-1,**kw):
    st=collections.Counter();c=[];v=[];p=[]
    for j in range(R):
        z,f=gen(np.random.default_rng(5000+j))
        k=dict(kw)
        try: es=fit(z,f,**k).estimates; e=list(es.values())[pick]
        except Exception as x: st[type(x).__name__+': '+str(x)[:90]]+=1; continue
        st[e.inference]+=1;p.append(e.psi)
        if e.supplies_inference: c.append(e.ci[0]<=truth<=e.ci[1]);v.append(e.variance)
    print(tag,dict(st),'simvar %.4g meanvar %.4g cover %d/%d'%(np.var(p) if p else np.nan,np.mean(v) if v else np.nan,sum(c),len(c)),flush=True)
def cells(m,F,extra=0,binary=False,zero=0):
    """m rows an arm in F folds, `extra` more pairs in fold 0, `zero` weightless folds."""
    def gen(r):
        f=np.repeat(np.arange(F),2*m); f=np.r_[f,np.zeros(2*extra,int)]; f=np.r_[f,F+np.repeat(np.arange(zero),2*m)]
        n=len(f);A=np.arange(n)%2
        y=(r.random(n)<.3+.4*A)*1. if binary else 5+A+r.uniform(-3**.5,3**.5,n)
        return pd.DataFrame(dict(y=y,a=A,x=np.arange(n),w=(f<F)*1.)),f
    return gen
