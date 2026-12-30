import warnings
warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
from cleverly.longitudinal import LTMLE, SDR, IPSI, DynamicRegimen, Repeated
from cleverly.interventions import Incremental
from cleverly.longitudinal import estimator as E
from cleverly.msm import MSM
from sklearn.linear_model import LinearRegression, LogisticRegression
original=E._msm_estimates
def capture(data, fits, **kw):
    global m
    m=fits[0]
    return original(data,fits,**kw)
E._msm_estimates=capture
rule=DynamicRegimen("r",(lambda h: 1.*(h["W"]>.5),),rule_kind="known")
def flags(j):
    X=m.model.design
    n,c,p=X.shape
    B=m.model.weighted_design.reshape(-1,p)
    L=abs(np.linalg.solve(m.projection.jacobian,B.T)[j])
    on=L>1e-9*L.max()
    U,g=np.unique(X.reshape(-1,p),axis=0,return_inverse=True)
    live=np.unique(g[m.model.weights.ravel()>0])
    Q=np.linalg.qr(U[live])[0]
    solo=live[np.sum(Q*Q,axis=1)>1-1e-12]
    def test(mask):
        for k,f in enumerate(m.fits):
            rows=mask[k::c].copy()
            if est!=IPSI: rows &= a==((w>.5) if m.model.cells[k].label=='r' else 0)
            yy=y if f.horizon==last else early
            for b in (0,1):
                z=yy[rows & (a==b)]
                if z.size and np.ptp(z)==0: return True
        return False
    return (test(on),any(test(on & (g==i)) for i in live) if len(U)==p else test(on),
            test(on) or any(test(on & (g==i)) for i in solo))
for case,draws in [('part',120),('part5',120),('slope',60),('SDR',40),('IPSI',40),
                   ('mixed',40),('scale',40),('weight',40),('log',40),('zero',40),
                   ('multi',40),('time',40),('tiny',40),('smooth',40),('copy',1)]:
    est={'SDR':SDR,'IPSI':IPSI}.get(case,LTMLE)
    last=2 if case=='time' else 1
    p=.05 if case=='part5' else .01
    counts=np.zeros(9,int)
    for s in range(draws):
        rng=np.random.default_rng(38500+s)
        a,v=rng.integers(2,size=(2,400))
        w=rng.random(400)
        hot=(a==1)&(v==1)&((w>.5)|(est==IPSI))
        y=np.where(hot,10/p*rng.binomial(1,p,400),rng.gamma(2,2.5,400))
        z=rng.uniform(-1,1,400)
        early=rng.gamma(2,2.5,400)
        if case=='smooth': y=early
        def design(l,t,h):
            V,Z=map(np.asarray,(h['V'],h['Z']))
            I=np.ones_like(Z)
            if case.startswith('part'): return np.c_[1-V,V]
            if case=='multi': return np.c_[I,V,I*(l!='r'),Z*(l!='r'),V*(l!='r')]
            if case=='time': return np.c_[I,V,I*(t==1),Z*(t==1),V*(t==1)]
            if case=='zero': return np.c_[I,V+(Z>.9)*2]
            if case=='tiny': return np.c_[I,V+1e-11*(1-V)]
            if case=='copy': return np.c_[I,V,V]
            if case=='smooth': return np.c_[I,Z]
            if case in ('mixed','scale','weight','log'):
                return np.c_[I,V,(1-V)*Z*(1000 if case=='scale' else 1)]
            return np.c_[I,V]
        opts={}
        if case in ('zero','weight'):
            def weights(l,t,h):
                Z=np.asarray(h['Z'])
                return 1.*(Z<=.9) if case=='zero' else 2+Z
            opts=dict(weights=weights,weights_kind='known')
        terms=tuple('abcde'[:design('r',1,dict(V=v,Z=z)).shape[1]])
        msm=MSM(design=design,terms=terms,design_kind='known',
                link='log' if case=='log' else 'identity',**opts)
        try:
            plans={'r':Incremental(2.) if est==IPSI else rule}
            if case=='multi': plans['n']=(0,)
            r=est(plans,msm=msm,n_folds=1,
                random_state=0,q_bounds=(-1 if case!='log' else 0,2000),
                outcome_learner=LinearRegression(),treatment_learner=LogisticRegression()).fit(
                pd.DataFrame(dict(A=a,V=v,W=w,Y=y,Z=z,B=early)),
                outcome='Y' if last==1 else Repeated(['B','Y']),
                treatment=['A'] if last==1 else 'A',baseline=['V','W','Z'],time_varying=[[]]*last)
        except Exception as e:
            print(case,type(e).__name__,str(e).split(" (")[0]); break
        j=int(case!='tiny')
        e=r.estimates['msm_regimen['+terms[j]+']']
        truth=7.5 if case.startswith('part') else (10/3 if est==IPSI else 2.5)
        if case=='log': truth=np.log(1.5)
        if case=='smooth': truth=0
        if case=='tiny': truth=5-2.5e-11/(1-1e-11)
        flat=np.ptp(y[hot])==0
        F=flags(j)
        shown=e.supplies_inference
        hit=shown and e.ci[0]<=truth<=e.ci[1]
        counts+=np.array([flat,flat and shown,flat and hit,*[flat and x for x in F],
            flat and flags(0)[1],not flat and F[2],hit],int)
    else: print(case,draws,*counts,flush=True)
