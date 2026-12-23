import warnings; warnings.simplefilter('ignore')
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression as L
from cleverly.estimators import TMLE
from cleverly.inference.cluster import influence_variance, influence_covariance
rng=np.random.default_rng(3); J=60; sz=rng.integers(2,19,J); cl=np.repeat(np.arange(J),sz); n=cl.size
W=rng.normal(size=n)+rng.normal(size=J)[cl]*.5; Sc=(np.arange(J)%2)[cl]; b=rng.normal(size=J)
p=1/(1+np.exp(-(.6*W+.8*b[cl]))); A=(rng.random(n)<p)*1; A3=A+(rng.random(n)<.4)*1
Y=(rng.random(n)<1/(1+np.exp(-(.4*A3+.5*W+.7*b[cl]))))*1
d=pd.DataFrame(dict(Y=Y,A=A,A3=A3,W=W,Sc=Sc,cl=cl))
kw=dict(outcome_learner=L(),treatment_learner=L(),cross_fit=False,simultaneous=False)
r=TMLE(estimands=('ate','att','atc','ey1','ey0'),**kw).fit(d,outcome='Y',treatment='A',covariates=['W','Sc'],strata=['Sc'],id='cl').single()
for k,e in r.estimates.items():
    print(k,'comps',None if e.components is None else [c.name for c in e.components],'cent',None if e.centring is None else round(float(np.sum(e.centring)),1), e.inference)
names=list(r.estimates); s=[k for k in names if k.startswith('ate[')]
c=r.contrast(s[0],s[1]) if False else None
import inspect; print(inspect.signature(r.contrast))
C=r.covariance(['ate','att']); 
from cleverly.inference.results import smooth_contrast
cc=smooth_contrast(r.estimates,lambda x:x[1]-x[0],['ate','att'],n=r.data.n,cluster=np.asarray(r.data.cluster))
C=np.asarray(C); g=np.array([-1,1]); print('att-ate se',cc.std_error,'quadratic',np.sqrt(g@C@g),'(leverage)',cc.leverage and cc.leverage.multiplier)
r3=TMLE(estimands=('att','atc','ate'),**kw).fit(d,outcome='Y',treatment='A3',covariates=['W','Sc'],strata=['Sc'],id='cl').single()
a=np.asarray(r3.data.treatment); 

from cleverly.inference.cluster import influence_covariance
for k,e in r3.estimates.items():
    if not k.startswith(('att','atc')): continue
    b=k.split('[')[1].rstrip(']').split(' vs '); arm=float(b[0] if k[:3]=='att' else b[1]); m=(d.A3.values==arm)*1.
    if k.count('[')>1: m=m*(d.Sc.values==int(float(k.split('Sc=')[1][:-1])))
    print(k,'se now %.5f own %.5f'%(influence_variance(e.influence_curve,cl,e.centring)**.5,influence_variance(e.influence_curve,cl,m)**.5),float(e.centring.sum()),m.sum())
g=np.clip(p,.05,.95); d['g1']=g; d['g0']=1-g
try:
    rk=TMLE(estimands=('att','atc'),conditional_form='known_score',**{k:v for k,v in kw.items() if k!='treatment_learner'}).fit(d,outcome='Y',treatment='A',covariates=['W','Sc'],treatment_probabilities={0:'g0',1:'g1'},id='cl').single()
    for k,c in(('att',g),('atc',1-g)):
        e=rk.estimates[k]; print('KS',k,influence_variance(e.influence_curve,cl,e.centring)**.5,influence_variance(e.influence_curve,cl,c)**.5)
except Exception as x: print('KS',type(x).__name__,x)
import cleverly.inference.cluster as C2
c0=np.asarray(r.estimates['ate[Sc=0]'].influence_curve); c1=np.asarray(r.estimates['ate[Sc=1]'].influence_curve); m0=(d.Sc.values==0)*1.;m1=1-m0
q=lambda M: influence_covariance(np.column_stack([c0,c1]),cl,M)
g2=np.array([-1,1.]); C1=q(np.column_stack([m0,m1])); print('subgroup contrast: now',influence_variance(c1-c0,cl)**.5,'quadratic own',(g2@C1@g2)**.5,'first-input mass',influence_variance(c1-c0,cl,m0)**.5,'offdiag',C1[0,1],q(None)[0,1])
