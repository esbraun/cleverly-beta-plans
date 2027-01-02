from sklearn.linear_model import LinearRegression
from replay import *
from replay import _mar_fit
from cleverly.estimators.serialize import loads,dumps
from cleverly.inference.results import smooth_contrast
from cleverly.estimators import DRTMLE,TMLE
from tests.unit.test_policy_ratio_interval import _ix,_lr
np.set_printoptions(precision=9)
d,Q,p,t=data(3,0)
f=_mar_fit(d)
print('saved',len(dumps(f)),len(dumps(loads(dumps(f)))))
for g in ([1,0],[1,.01],[1,-1],[1,-.99],[.5,.5],[1,-1,.01]):
    a=hand(f,g)
    print(g,a.std_error,a.ci)
    compare(f,d,Q,g,a,True)
for j,i in [(3,0),(2,1),(2,0)]:
    d,Q,p,t=data(j,i)
    d['wt']=np.where(np.arange(len(d))%13,1.,0.)
    for c in [None,'Z']:
        for x in [d,d[::-1].assign(wt=d.wt*37).reset_index(drop=True)]:
            f=loads(dumps(_mar_fit(x,weights='wt',id=c)))
            print('weighted',j,i,c,calc(f,[1,-.99],Q,x.W.values),calc(f,[1,-1],Q,x.W.values)[0],f['ate']._added)
    for n in (2,3):
        f=_mar_fit(d,repeats=n)
        a=[]
        for r in f._repeats:
            v=r.estimates
            h=smooth_contrast(v,lambda x:x.mean(),names[:2],n=len(d))
            a.append([h.psi,h.variance,calc(v,[.5,.5],Q,d.W.values)[0]])
        h,b,u=np.array(a).T
        b=b+(h-np.median(h))**2
        print('split',j,i,n,h,b,b+u,np.median(b),np.median(b+u))
for mode,cls in [('one_step',TMLE),('iterative',DRTMLE)]:
    try:
        f=cls(**(dict(reduced_outcome_learner=LinearRegression(),reduced_mechanism_residual_learner=LinearRegression()) if cls==DRTMLE else {}),outcome_learner=_ix(),treatment_learner=_lr(),missingness_learner=_ix(),targeting=mode,cross_fit=False,estimands=tuple(names[:2]),simultaneous=False,random_state=1).fit(d,delta='R',outcome='Y',treatment='A',covariates=['W']).single()
        print(mode, f['ey1']._mar is not None,hand(f,[.5,.5])._added)
    except Exception as err: print(type(err),str(err)[:120])
for i in range(6):
    d,Q,p,t=data(3,i)
    d.loc[(d.A==0)&(np.arange(len(d))%2==0),'A']=2
    keys=['ey[1.0]','ey[0.0]','ey[2.0]']
    f=_mar_fit(d,('ey',))
    g=[1,-.5,-.5]
    a=f.contrast(lambda x:x@g,keys)
    B=calc(f,g,np.vstack([Q,Q[0]]),d.W.values,keys=keys)[0]
    T=sum(abs(b)*f[n]._added**.5 for b,n in zip(g,keys))**2
    print('three',i,a.variance,T,B,[np.ptp(replace(a,_mar=replace(f[keys[0]]._mar,gross=v)).ci) for v in (T,B)])
for i in range(6):
    d,Q,p,t=data(2,i)
    d.loc[(d.A==1)&(np.arange(len(d))%2==0),'A']=2
    f=_mar_fit(d,('ey',))
    g=[.5,0,.5]
    a=f.contrast(lambda x:x@g,keys)
    B=calc(f,g,np.vstack([Q,Q[1]]),d.W.values,keys=keys)[0]
    T=sum(abs(b)*f[n]._added**.5 for b,n in zip(g,keys))**2
    print('distinct',i,a.variance,T,B,[np.ptp(replace(a,_mar=replace(f[keys[0]]._mar,gross=v)).ci) for v in (T,B)])
