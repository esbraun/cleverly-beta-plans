"""X415 follow-up witnesses on BASE. Use the library root and src on PYTHONPATH."""

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression

from cleverly.estimators import DRTMLE
from cleverly.riesz import DirectRiesz
from tests.unit import _capability_sweep_support as s
from tests.unit import test_riesz_direct as r


def learner():
    return LogisticRegression(C=np.inf, tol=1e-11, max_iter=5000)


def padded(x):
    x = x.assign(wt=1.05 + 0.3 * (np.arange(len(x)) % 3))
    extra = x.sample(60, random_state=1).assign(wt=0.0)
    return x, pd.concat([x, extra], ignore_index=True)


def shift():
    x = s._linear_frame()

    def value(y):
        fit = s._iptw(tol=1e-12, max_iter=1000)
        return fit.fit(x.assign(Y=y), outcome="Y", treatment="A").single()["ate"].psi

    a = value(x.Y)
    for offset in (7,):
        b = value(offset + 4 * x.Y) / 4
        print("X422",b-a); assert abs(b-a)<=1e-8


def drift():
    values=[]
    for x in padded(s.make_binary_outcome(n=240, seed=11)[0]):
        opts = s.linear_drtmle(
            cross_fit=False, estimands=("ate",), treatment_learner=learner(),
            reduced_treatment_learner=learner(),
        )
        e = DRTMLE(**opts).fit(x, outcome="Y", treatment="A", weights="wt").single()["ate"]
        values.append(e.psi)
    print("X423 DR",np.diff(values)); assert abs(np.diff(values)[0])<=1e-6*e.std_error


def direct():
    x, z = padded(r._arm_law(400, 3)[0])

    def fit(frame, penalty, dictionary=None):
        return r._fit(
            frame, learner=learner(), design={"weights": "wt"},
            representer=DirectRiesz(penalty=penalty, dictionary=dictionary),
        )

    def folds(result):
        return np.asarray(result.split_plan.to_folds()[0].assignment)

    f, g = folds(fit(x, 0.75)), folds(fit(z, 0.75))
    p, q = np.arange(400), np.empty(460, dtype=int)
    for ix in x.assign(f=f).groupby(["A", "Y", "f"]).indices.values():
        p[ix] = ix[::-1]
    for j in range(5):
        q[g == j] = np.r_[np.flatnonzero(f == j), 400 + 12 * j + np.arange(12)]
    assert np.array_equal(np.sort(q), np.arange(460))

    e=fit(x,.75)['ate']
    f=fit(z.iloc[q].reset_index(drop=True),.75*np.sqrt(368/320))['ate']
    print('X423 direct',(f.psi-e.psi)/e.std_error)
    assert abs(f.psi-e.psi)<=1e-6*e.std_error

from tests.discrete_law_longitudinal import CellMeans
import cleverly.longitudinal as l
from scipy.special import expit
from cleverly.estimators.dose_response import DoseResponse,DoseResponseTMLE
LR=LogisticRegression
def node(groups,h,extra=0,order=None,model='iterated_mean',scale=1):
    rows=[(g%2,a,j%2 if j else np.nan,float(j==0),float(j==0 or (a==0 and j==1)),
           scale*(h if j in (2,4) else 1.))
          for g in range(groups) for a in (0,1) for j in range(6)]
    rows += [(i%2,1,1,0.,1.,0.) for i in range(extra)]
    d=pd.DataFrame(rows,columns='W A B Y1 Y2 wt'.split())
    if order: d=d.sample(frac=1,random_state=order).reset_index(drop=True)
    kw=dict(pseudo_learner=CellMeans()) if model=='iterated_mean' else {}
    return l.LTMLE({'a':1,'b':0},reference='b',horizons=[2],n_folds=1,random_state=31,
        simultaneous=False,survival_model=model,outcome_learner=CellMeans(),
        treatment_learner=CellMeans(),**kw).fit(d,outcome=['Y1','Y2'],treatment=['A','B'],
                                              baseline=['W'],weights='wt')

def data(seed,n=500):
    r=np.random.default_rng(seed); w=r.normal(size=n); a=r.normal(2.5+.6*w,1.2)
    y=r.binomial(1,expit(-1+.5*a-.08*a*a+.4*w)); return pd.DataFrame(dict(Y=y,A=a,W=w,wt=1.))
def fit(d,**k):
    lr=LR(C=np.inf,max_iter=5000,tol=1e-10)
    return DoseResponseTMLE(DoseResponse.spanning((1.,4.),3,fractions=(.25,)),outcome_learner=lr,treatment_learner=lr,random_state=0,cross_fit=False,density_bins=20,**k).fit(d,outcome='Y',treatment='A',covariates=['W'],weights='wt')

def dose():
    d=data(4).assign(wt=1.05+.3*(np.arange(500)%3))
    e=d[(d.A>d.A.quantile(.1))&(d.A<d.A.quantile(.9))].sample(60,random_state=1).copy()
    e['wt']=0.
    e['A']+=1e-7
    a,b=fit(d),fit(pd.concat([d,e],ignore_index=True))
    gaps=[(b.estimates[k].psi-v.psi)/v.std_error for k,v in a.estimates.items()]
    print('X421',gaps)
    assert max(map(abs,gaps))<=1e-6

def tie():
    gaps=[]
    for m in ('iterated_mean','hazard'):
        for i in range(1,5):
            a,b=[node(32,1.000000000468753,order=o,model=m)['risk_regimen[a @ t=2]'] for o in (None,i)]
            gaps.append(b.std_error/a.std_error-1)
    print('X410',gaps)
    assert max(map(abs,gaps))<=1e-6

for test in (shift,drift,direct,dose,tie):
    try: test()
    except AssertionError: print(test.__name__,'RED')
    else: raise RuntimeError(test.__name__)
