import numpy as np,pandas as pd,warnings
from cleverly.estimators import TMLE
from sklearn.linear_model import LogisticRegression
warnings.simplefilter('ignore')
def run(i,known):
 r=np.random.default_rng([41140,i]); n=6000
 x=r.binomial(1,.004,n); g=np.where(x,.003,.5)
 a=r.binomial(1,g); y=r.binomial(1,.015+.835*x*a)
 lr=LogisticRegression(C=1e6); lo=.005 if known else .05
 e=TMLE(cross_fit=False,estimands=('ey1',),outcome_learner=lr,treatment_learner=lr,
   g_bounds=(lo,1-lo),random_state=1).fit(pd.DataFrame(dict(X=x,A=a,Y=y)),
   treatment='A',outcome='Y',covariates=['X'],**({'treatment_probabilities':g} if known else {})).single()['ey1']
 l,u=e.plugin_interval
 raw=g if known else lr.fit(x[:,None],a).predict_proba(x[:,None])[:,1]
 h=np.sort(np.maximum(raw,5/(np.sqrt(n)*np.log(n)))); v=(1/h).cumsum()
 count=h[:v.searchsorted(v[-1]/2)+1].sum()
 scale=np.maximum(1-raw/lo,0).mean()/np.sqrt(e.variance)
 w=a/np.maximum(raw,lo)
 return l<=.01834<=u,count,scale*y.std(),scale,(a*x).sum(),np.bincount(2*a+y,minlength=4).min(),w.sum()**2/(w@w),e.support.label=='supported'
for known in [False]:
 z=np.array([run(i,known) for i in range(400)])
 hit,c,s,b,t,m,k,supp=z.T
 print(known,'cover, count flags, SD flags, range flags, min cell, min ESS, supported',hit.sum(),sum(c<20),sum(s>.25),sum(b>.25),m.min(),k.min(),sum(supp))
 for q in [(c>=20)&(s<=.25),t==0,(c>=20)&(s<=.25)&(k>=160),(c>=20)&(b<=.25)]:
  if sum(q): print('hits/n',hit[q].sum(),sum(q),'medians',np.median(z[q],axis=0).round(3))

