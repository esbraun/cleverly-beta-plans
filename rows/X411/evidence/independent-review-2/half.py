import numpy as np,pandas as pd,warnings
from cleverly.estimators import TMLE
from sklearn.linear_model import LogisticRegression
warnings.simplefilter("ignore")
def run(i,lo):
 r=np.random.default_rng([41138,i]); n=4000
 x=r.binomial(1,.021,n); g=np.where(x,.015,.5)
 a=r.binomial(1,g); y=r.binomial(1,.02+.83*x*a)
 f=TMLE(cross_fit=False,estimands=('ey1',),outcome_learner=LogisticRegression(C=1e6),
        g_bounds=(lo,1-lo),random_state=1).fit(pd.DataFrame(dict(X=x,A=a,Y=y)),
        treatment='A',outcome='Y',covariates=['X'],treatment_probabilities=g).single()
 e=f['ey1']; l,u=e.plugin_interval
 h=np.sort(np.maximum(g,5/(np.sqrt(n)*np.log(n)))); v=(1/h).cumsum()
 count=h[:v.searchsorted(v[-1]/2)+1].sum()
 scale=np.maximum(1-g/lo,0).mean()/np.sqrt(e.variance)
 return l<=.02+.83*.021<=u,count,scale*y.std(),scale,(a*x).sum(),np.bincount(2*a+y,minlength=4).min()
for lo in [.005,.016]:
 z=np.array([run(i,lo) for i in range(400)])
 hit,c,s,b,t,m=z.T
 print(lo,'cover, count flags, SD flags, range flags, min cell',hit.sum(),sum(c<20),sum(s>.25),sum(b>.25),m.min())
 for q in [(c>=20)&(s<=.25),t==0]:
  print('hits/n',hit[q].sum(),sum(q),'medians',np.median(z[q],axis=0))
