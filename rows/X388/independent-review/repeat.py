"""Rev 2: (1) strict row equality against an arm-only design with rounding; (2) the zero test close to the cut."""
import warnings; warnings.simplefilter('ignore')
import numpy as np, pandas as pd
from cleverly.estimators import TMLE
from cleverly.msm import MSM, working_model_means
from sklearn.linear_model import LinearRegression, LogisticRegression
r=np.random.default_rng(1); own=lambda X:np.all(np.ptp(X,axis=0)<=1e-12*np.max(np.abs(X),axis=0))
bad=0;tot=0
for n in (203,600,601,1203,2001):
  for k in (3,4,5,8):
    for a in (0.,1.,.7,2.3):
        M=r.normal(size=(k,k)); X=np.column_stack([np.full(n,a**j) for j in range(k)])@M
        tot+=1; bad+=not np.all(X==X[:1]); assert own(X)
print('matrix-product designs of the arm alone with unequal rows:',bad,'of',tot)
n=601; w=r.normal(size=n); a=r.integers(0,3,n); y=.3*w+.2*a+r.normal(size=n); T=r.normal(size=(3,3))
def basis(label,frame):
    x=np.full(len(frame),float(label)); return np.column_stack([np.ones_like(x),x,x*x])@T
fit=TMLE(random_state=0,cross_fit=False,simultaneous=False,msm=MSM(design=basis,terms=('b0','b1','b2'),design_kind='known'),outcome_learner=LinearRegression(),treatment_learner=LogisticRegression()).fit(pd.DataFrame(dict(Y=y,A=a,W=w)),outcome='Y',treatment='A',covariates=['W']).single()
D=np.asarray(fit.nuisance.msm.design); print('largest gap',np.max(abs(D-D[:1])),'strict rule accepts',bool(np.all(D==D[:1])),'column-relative rule accepts',bool(own(D)))
try: print('main:',np.round(np.asarray(getattr(working_model_means(fit),'means',getattr(working_model_means(fit),'estimates',0)),float),4))
except Exception as e: print('main',type(e).__name__,str(e)[:100])
for nm,v in dict(binary_1e12=1e-12*r.integers(0,2,600),cont_1e13=1e-13*r.normal(size=600),kelvin=310+.5*r.normal(size=600),far=45000+r.normal(size=600)).items():
    print(nm,'column-relative rule accepts',bool(own(np.column_stack([np.ones(600),v]))))
for m,s in [(310,.5),(20000,1),(45000,1),(49000,1),(0,1e12),(0,1e-12)]:
  for n in (600,60000):
    z=np.random.default_rng(3).normal(size=n); X=np.stack([np.column_stack([np.ones(n),np.full(n,float(k)),m+s*z]) for k in (0,1)],1); w=np.random.default_rng(4).uniform(.5,2,n)
    A=np.repeat(w[:,None],2,1); d=np.sqrt(np.einsum('ik,ikp->p',A,X*X)); B=np.einsum('ik,ikp->pi',A,X)
    R=np.linalg.qr((X/d*np.sqrt(A)[...,None]).reshape(-1,3),mode='r'); L=np.linalg.solve(R,np.linalg.solve(R.T,B/d[:,None])); print(m,s,n,np.max(abs(L),1)/np.max(abs(L)))
