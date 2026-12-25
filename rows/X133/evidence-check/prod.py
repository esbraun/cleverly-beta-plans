import sys,time;sys.path.insert(0,'../../../../cleverly-tmle/src')
import numpy as np,pandas as pd,warnings;warnings.simplefilter('ignore')
import pilot,pilot_dictionary as pd2
from pilot import third_order,critical
from concurrent.futures import ProcessPoolExecutor
from scipy.stats import norm
def make(law,n,rng):
    if law=='smooth': X,A,Y,g,b1,b0=pilot.law(n,rng); return X,A,Y,g,b1,b0,(-12,12),.5
    if law=='linear':
        X=rng.random((n,10));C=X-.5;s=C[:,:5]@np.array([1.5,1.2,-1,.8,.5]);g=1/(1+np.exp(-1.5*s));A=(rng.random(n)<g)*1.;b0=s;b1=s+.5
        return X,A,np.where(A==1,b1,b0)+rng.normal(size=n),g,b1,b0,(-12,12),.5
    X=rng.random((n,10));C=X-.5   # ten covariates, interactions, stronger confounding
    s=np.sin(2*np.pi*X[:,0]*X[:,1])+4*C[:,2]*C[:,3]+1.5*C[:,4]
    g=1/(1+np.exp(-1.2*s)); b0=s+C[:,5]; b1=b0+.5
    A=(rng.random(n)<g)*1.
    if law=='hard': return X,A,np.where(A==1,b1,b0)+rng.normal(size=n),g,b1,b0,(-12,12),.5
    q1,q0=(1/(1+np.exp(-(1.2*b-.6))) for b in(b1,b0)); 
    return X,A,(rng.random(n)<np.where(A==1,q1,q0))*1.,g,q1,q0,None,None
def learners(l):
    from sklearn.ensemble import HistGradientBoostingClassifier as HC,HistGradientBoostingRegressor as HR,RandomForestClassifier as FC,RandomForestRegressor as FR
    from sklearn.linear_model import LinearRegression,LogisticRegression
    if l=='hgb':k=dict(max_iter=200,learning_rate=.05,max_leaf_nodes=15,min_samples_leaf=20,early_stopping=False);return HR(**k),HC(**k)
    if l=='rf':k=dict(n_estimators=100,min_samples_leaf=10,n_jobs=1);return FR(**k),FC(**k)
    if l=='glm':return LinearRegression(),LogisticRegression(C=np.inf,max_iter=1000)
    if l=='lasso':
        from cleverly.learners.library import default_library as d
        return d('regression',random_state=0)[2][1],d('classification',random_state=0)[2][1]
    if l=='knn':
        from sklearn.neighbors import KNeighborsClassifier as KC,KNeighborsRegressor as KR
        from sklearn.model_selection import GridSearchCV as GS
        g=dict(n_neighbors=[10,20,40,80,160,320]);return GS(KR(),g,cv=3),GS(KC(),g,cv=3,scoring='neg_log_loss')
    return None,None
def one(a):
    law,n,l,K,seed=a
    from cleverly import ATE,CausalStudy,PointTreatment
    rng=np.random.default_rng([seed,n]);X,A,Y,g,b1,b0,qb,truth=make(law,n,rng)
    if truth is None:
        _,_,_,_,q1,q0,_,_=make(law,2000000,np.random.default_rng(5)); truth=(q1-q0).mean()
    f=pd.DataFrame(X,columns=[f'W{i}' for i in range(X.shape[1])]);cv=tuple(f.columns);f['A']=A.astype(int);f['Y']=Y
    eff=CausalStudy(f,design=PointTreatment(outcome='Y',treatment='A',adjustment=cv)).identify(ATE(reference=0))
    Q,G=learners(l);kw=dict(cross_fit=True,n_folds=K,random_state=seed)
    if qb:kw['q_bounds']=qb
    if Q is not None:
        if qb is None and l!='glm':
            Q=G
        elif qb is None: Q=G
        kw.update(outcome_learner=Q,treatment_learner=G)
    r=eff.estimate(**kw);e=r['ate'];nu=r.nuisance;se=e.std_error
    P=nu.propensity.bounded(r.config.g_bounds);sc=nu.scaler;lo,rg=(qb[0],qb[1]-qb[0]) if qb else (0.,1.)
    h1,h0=(lo+rg*nu.outcome.arms[k] for k in(1.,0.));p0,p1=1/P[:,0],1/P[:,1]
    fold=nu.folds.assignment; fold=np.unique(fold,return_inverse=True)[1]
    arms=[(1,A,h1,p1,b1,g),(-1,1-A,h0,p0,b0,1-g)]
    t=s=cs=0;refused=False;thr=None;k=0;fine=True;reads=[(s_,B,m,p) for s_,B,m,p,_,_ in arms]
    for v in range(K):
        te,tr=fold==v,fold!=v;w=te.mean()
        cs+=w*sum(np.sqrt(np.mean((ge*(m-b)**2)[te])*np.mean((ge*(p-1/ge)**2)[te])) for _,_,m,p,b,ge in arms)
        Z=pd2.dictionary(X,tr,[A,1-A],te.sum(),.07,Y)
        if Z is None: refused=True;continue
        L=[(s_,B[te],(B*(m-Y))[te],(B*p)[te]-1,(Z[tr]*B[tr][:,None]).T@Z[tr]/tr.sum()) for s_,B,m,p in reads]
        T,V=third_order(Z[te],L);t+=w*T;s+=w*V**.5;k+=Z.shape[1]/K
        fine&=bool(pd2.readable(Z,te,tr,reads,Y))
    thr=.75+critical(K)*s/se
    rej=(not refused) and abs(t)/se>thr
    return (e.psi-truth)/se,cs/se,abs(t)/se if not refused else np.nan,thr if not refused else np.nan,rej and fine,refused,k
if __name__=='__main__':
    jobs=eval(sys.argv[1])
    with ProcessPoolExecutor(2,mp_context=__import__("multiprocessing").get_context("spawn")) as p:
        for law,n,l,K,R in jobs:
            t0=time.time();o=np.array(list(p.map(one,[(law,n,l,K,s) for s in range(R)],chunksize=1)),float)
            b=o[:,0];print(f"{law:6s} n{n} {l} K{K} R{R} | bias/SE {b.mean():.2f} cover {np.mean(abs(b)<1.96):.2f} CS/SE {o[:,1].mean():.2f} | |T|/SE {np.nanmean(o[:,2]):.2f} thr {np.nanmean(o[:,3]):.2f} reject {o[:,4].mean():.2f} refused {o[:,5].mean():.2f} k {o[:,6].mean():.0f} {time.time()-t0:.0f}s",flush=True)
