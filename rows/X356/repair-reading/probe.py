import warnings
import numpy as np
import pandas as pd
from cleverly.bases import Linear, Modifiers
from cleverly.effect_modification import EffectModification
from cleverly.estimators import DRTMLE,AdaptiveIPTW
from sklearn.linear_model import LogisticRegression,LinearRegression,Ridge
from sklearn.tree import DecisionTreeRegressor
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.ensemble import HistGradientBoostingRegressor
warnings.filterwarnings("ignore")
import cleverly.inference.influence as influence
original=influence._corrected_coefficients
def capture(beta,first_order,*args,**kwargs):
    global first
    first=first_order.copy()
    return original(beta,first_order,*args,**kwargs)
influence._corrected_coefficients=capture
out={}
def sample(seed,few=False):
    rng=np.random.default_rng(seed)
    n=500
    v,w=rng.normal(size=(2,n))
    p=.15+.7/(1+np.exp(-.65*w-.55*v))
    if few:
        p=np.where(w>0,.75,.25)
        p[:14]=.5
    a=rng.binomial(1,p)
    wt=rng.uniform(.4,2,n)
    wt[::7]=0
    if few:
        a[:14]=0
        a[:2]=1 # one treated with mass, one with zero weight
    y=.4*w+v*w+.5*v**2+a*(1+.3*v)+rng.normal(size=n)
    return pd.DataFrame(dict(v=v,w=w,p=p,a=a,y=y,wt=wt))

def fit(f,key,mode,k,kind,known=True):
    learner=dict(line=LinearRegression(),cart=DecisionTreeRegressor(min_samples_leaf=18,random_state=4),
        ridge=make_pipeline(StandardScaler(),Ridge(alpha=70)),
        hist=HistGradientBoostingRegressor(max_iter=25,max_bins=20,random_state=1))[kind]
    settings=dict(random_state=19,simultaneous=False,cross_fit=mode!='in',n_folds=k,
        treatment_learner=LogisticRegression(max_iter=500),reduced_outcome_learner=learner)
    args=dict(outcome='y',treatment='a',covariates=['v','w'],weights='wt',mechanism_law='target')
    if not known: del args['mechanism_law']
    if mode.startswith('adapt'):
        est=AdaptiveIPTW(**(settings|dict(cross_fit=mode=='adaptcf')))
    else:
        if known: args['treatment_probabilities']=f.p.to_numpy()
        if mode!='in': settings['reduced_crossfit']=mode
        est=DRTMLE(**settings,outcome_learner=LinearRegression(),q_bounds=(-50,50),
           reduced_treatment_learner=LogisticRegression(),reduced_mechanism_residual_learner=LinearRegression(),
           effect_modification=EffectModification(Linear(['v']),Modifiers(['v']),'difference',treatment=1,reference=0))
    r=est.fit(f,**args).single()
    es=list(r.estimates.values())
    vals=np.array([[e.psi,e.plugin_std_error,e.std_error if e.supplies_inference else np.nan] for e in es])
    out[key]=vals
    out[key+'ic']=np.column_stack([e.influence_curve for e in es])
    if not mode.startswith('adapt'):
        fl=r.fluctuations['effect_modification']
        out[key+'qr']=np.array(fl.reduction.reduced.qr)
    print(key,vals.T.flatten(),flush=True)
    return r

def check(f,r,key,kind):
    fl=r.fluctuations['effect_modification']
    q=fl.targeted
    w=f.wt.to_numpy()
    w=w/w.sum()
    a=f.a.to_numpy()
    g=np.array([1-f.p,f.p]).T
    n=len(w)
    x=np.column_stack([np.ones(n),f.v])
    m=x.T@(w[:,None]*x)
    y=r.nuisance.scaler.scale(f.y.to_numpy())
    u=y-np.asarray(q.observed)
    b=np.linalg.cholesky(m)
    z=np.linalg.solve(b,x.T).T
    read=np.zeros_like(g)
    tasks=[]
    misses=[]
    for train,test in r.nuisance.folds:
        for j in range(2):
            ix=train[(a[train]==j)&(w[train]>0)]
            sites=sorted(set(g[ix,j]))
            if j==1 and .5 in g[:,1] and .5 not in sites: misses.append(1)
            read[test,j]=[min(sites,key=lambda s:abs(s-t)) for t in g[test,j]]
            tasks.append((ix,test,j))
    if f.p.nunique()==3:
        assert len(misses)==1 and read[1,1]==.25
    for old in [False,True]:
        qr=np.zeros((n,2,2))
        for ix,test,j in tasks:
            h=(read if old else g)[ix,j]
            t=read[test,j]
            if kind=='line':
                d=np.column_stack([np.ones(len(ix)),h])
                dw=d.T*w[ix]
                coef=np.linalg.solve(dw@d,dw@(x[ix]*u[ix,None]))
                qr[test,j]=coef[0]+t[:,None]*coef[1]
            else:
                for l in range(2):
                    cart=DecisionTreeRegressor(min_samples_leaf=18,random_state=4)
                    cart.fit(h[:,None],u[ix]*z[ix,l],sample_weight=f.wt.to_numpy()[ix])
                    qr[test,j,l]=cart.predict(t[:,None])
        if kind=='cart': qr=qr@b.T
        c=(a-g[:,1])[:,None]*(qr[:,1]/g[:,1,None]+qr[:,0]/g[:,0,None])
        tau=np.asarray(q.arms[1.])-np.asarray(q.arms[0.])
        span=1/np.diff(r.nuisance.scaler.scale(np.array([0.,1.])))[0]
        beta=np.linalg.solve(m,w@(x*tau[:,None]-c))
        ic=(x*(tau-x@beta+(2*a-1)*u/g[np.arange(n),a])[:,None]-c)@np.linalg.inv(m)*span*w[:,None]*n

        err=lambda v:float(np.max(abs(v)))
        print('old' if old else 'own',key,'miss',len(misses),'qr,beta,first_order,se_from_reported_curve(ddof1,0)',
          err(qr-out[key+'qr']),err(span*beta-out[key][:,0]),err(ic-first),
          *[err(out[key+'ic'].std(0,ddof=d)/np.sqrt(n)-out[key][:,1]) for d in (1,0)])
f=sample(71)
for kind in ['ridge','hist','line','cart']:
    fit(f,'zero'+kind,'in',2,kind)
fit(f.assign(wt=1.),'positivehist','in',2,'hist')
for few in [True,False]:
    for k in [2,5]:
        for kind in ['line','cart']:
            f=sample(71,few)
            key=f'check{few}{k}{kind}'
            check(f,fit(f,key,'pooled',k,kind),key,kind)
for mode in ['in','pooled','foldwise','adapt','adaptcf']:
    fit(f,'control'+mode,mode,5,'line',False)
for seed in [71,72,73,74,75]:
    f=sample(seed)
    for kind in ['line','cart']:
        for mode in ['in','foldwise','pooled']:
            fit(f,f'{seed}{kind}{mode}',mode,5,kind)
np.savez(here/(tree+'.npz'),**out)



