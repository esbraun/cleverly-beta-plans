"""Weight-0 rows move a dose-response curve. In sample, nothing in the library patched unless named."""
import numpy as np,pandas as pd,warnings; warnings.simplefilter('ignore')
from scipy.special import expit
from cleverly.estimators.dose_response import DoseResponse,DoseResponseTMLE
from sklearn.linear_model import LogisticRegression as LR
import cleverly.learners.density as D
T=[]; on=[0]; oe=D._equal_mass_edges
def edges(a,k,name):
    return oe(a[~np.isin(a,T)] if on[0] else a,k,name)
D._equal_mass_edges=edges
def data(seed,n=500):
    r=np.random.default_rng(seed); w=r.normal(size=n); a=r.normal(2.5+.6*w,1.2)
    y=r.binomial(1,expit(-1+.5*a-.08*a*a+.4*w)); return pd.DataFrame(dict(Y=y,A=a,W=w,wt=1.))
def fit(d,**k):
    lr=LR(C=np.inf,max_iter=5000,tol=1e-10)
    return DoseResponseTMLE(DoseResponse.spanning((1.,4.),3,fractions=(.25,)),outcome_learner=lr,treatment_learner=lr,random_state=0,cross_fit=False,density_bins=20,**k).fit(d,outcome='Y',treatment='A',covariates=['W'],weights='wt')
G=[]
for seed in range(8):
    d=data(seed); e=d[(d.A>d.A.quantile(.1))&(d.A<d.A.quantile(.9))].sample(60,random_state=1).copy(); e['wt']=0.; e['A']+=1e-7; T[:]=e.A
    a=fit(d); row=[seed]
    for s in (0,1):
        on[0]=s; b=fit(pd.concat([d,e],ignore_index=True)); on[0]=0
        row+=[max(abs(a.estimates[k].psi-b.estimates[k].psi)/a.estimates[k].std_error for k in a.estimates),max(abs(b.estimates[k].std_error/a.estimates[k].std_error-1) for k in a.estimates)]
    print('seed %d shipped: psi gap %.3g SE, SE change %.1f%% | edges from weighted rows only: %.3g, %.2f%%'%(row[0],row[1],100*row[2],row[3],100*row[4]),a.estimates[list(a.estimates)[0]].inference,flush=True)
