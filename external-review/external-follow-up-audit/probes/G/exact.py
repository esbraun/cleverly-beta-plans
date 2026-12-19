"""Exact cells, not repeated-sampling evidence. Run with python -B."""
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from cleverly.estimators import TMLE
from cleverly.sensitivity import (evalue_from_rr, marginal_sensitivity_bounds, missingness_tilt,
                                  omitted_variable_bounds, ConfounderStrengthGrid)
seed = 1776
for x, ref in [(1,1), (3.9,7.263034), (1.8,3), (.8,1.809017), (.91,1.428571), (10.73,20.9478), (8.02,15.5234)]:
    print('RR',x,'observed',evalue_from_rr(x),'reference',ref,'mutant RR alone',x)

# Each W,A cell has all ten residual ranks equally often.
w,a,k,r=np.indices((2,2,10,100)).reshape(4,-1)
frame=pd.DataFrame(dict(A=a,W=w,Y=(k < 2+4*a).astype(float)))
def model():
    return LogisticRegression(alpha=0.,tol=1e-11,max_iter=2000)
def fit(missing=False):
    df=frame.copy()
    kw={}
    op={}
    if missing:
        df['Delta']=r%2
        df.loc[r%2==0,'Y']=np.nan
        kw=dict(delta='Delta')
        op=dict(missingness_learner=model())
    return TMLE(outcome_learner=model(),treatment_learner=model(),cross_fit=False,
                estimands=('ate',), simultaneous=False, random_state=seed,**op).fit(
                df,outcome='Y',treatment='A',covariates=('W',),**kw).single()
f=fit()
print("ATE",f['ate'].psi,"expected",.4)
for cy,cd in ((0,.5),(.2,0),(.2,.1),(.2,.4),(.6,.4)):
    b=omitted_variable_bounds(f,estimand='ate',cf_y=cy,cf_d=cd)
    print('OVB',cy,cd,'observed',b.bias,'expected',np.sqrt(.8*cy*cd/(1-cd)),
          'mutant missing denominator',np.sqrt(.8*cy*cd))
for row in marginal_sensitivity_bounds(f,gamma=(1,1.25,1.5,2,3,5)).rows:
    g=row.gamma
    lo=lambda p: (p+max(p/g,1-g*(1-p)))/2
    hi=lambda p: (p+min(g*p,1-(1-p)/g))/2
    print('marginal',g,row.lower,row.upper,'expected',lo(.6)-hi(.2),hi(.6)-lo(.2),
          'same-side mutant',lo(.6)-lo(.2))
for d in (0,3):
    control=(k < (3+d*a)).astype(float)
    print('negative control expected',d/10)
    print(f.diagnostics.refute(tests=('negative_control_outcome',),negative_control_outcome=control,
                              random_state=seed).summary())
m=fit(True)
for g in (-2.,-1.,0.,1.,2.):
    t=missingness_tilt(m,[g],arm_gamma={0:0.,1:1.}).to_frame()
    expected=.1+.5*(3*np.exp(g)/(2+3*np.exp(g)))
    print('tilt',g,t['psi'].iloc[0],'expected',expected,'mutant no missingness',.4)
print('expected origin .4, planted flip reduces ATE')
from cleverly import CausalStudy, PointTreatment, ATE
identified=CausalStudy(frame,design=PointTreatment(outcome='Y', treatment='A', adjustment=('W',))).estimate(
    ATE(),outcome_learner=model(),treatment_learner=model(),cross_fit=False,random_state=seed)
print(identified.sensitivity.simulated_confounding(grid=ConfounderStrengthGrid(
      treatment=(0.,.25),outcome=(0.,)),random_state=seed).to_frame().to_string())
