import sys,warnings
sys.path.append('plans/rows/X359/evidence')
import measure as m,numpy as np
from sklearn.base import BaseEstimator,RegressorMixin
class Wrong(RegressorMixin,BaseEstimator):
    def fit(self,X,y,sample_weight=None):return self
    def predict(self,X):return .5+.3*np.asarray(X)[:,-1]
rng=np.random.default_rng(359);n=4000
w=rng.choice([-1.,1.],n);a=rng.binomial(1,.5+.25*w)
f=m.pd.DataFrame(dict(v=rng.normal(size=n),w=w,a=a,y=.5+.2*w+rng.uniform(-.04,.04,n),p=.5,b=.5))
for gd in [(),('Q',),('g',),('Q','g')]:
    est=m.DRTMLE(outcome_learner=Wrong(),guard=gd,**m.reduced('linear'),cross_fit=False,fluctuation='linear',simultaneous=False,random_state=359,q_bounds=(0.,1.),effect_modification=m.EffectModification(m.Linear(['v']),m.Modifiers(['v']),'difference'))
    with warnings.catch_warnings(record=True) as logs:
        r=est.fit(f,outcome='y',treatment='a',covariates=['v','w'],treatment_probabilities={0:'b',1:'p'}).single()
    e=next(iter(r.estimates.values()))
    print(gd,e.psi,e.plugin_std_error,e.inference,len(logs),flush=True)
    if not gd:
        q=next(iter(r.fluctuations.values())).targeted.observed
        print('constant C',sum((2*a-1)*(np.mean((f.y-q)[a==1])+np.mean((f.y-q)[a==0])))/n)
