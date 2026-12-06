import warnings, numpy as np
warnings.filterwarnings("ignore")
from cleverly import CausalStudy, PointTreatment, CounterfactualMean
from _law import *
df=draw(4000,21,"binary",arms=3)
W=df[list(COV)].to_numpy()
class SpyG(OracleG):
    def fit(self,X,y,sample_weight=None):
        print("g.fit y uniques",np.unique(y), "X shape",np.asarray(X).shape); return super().fit(X,y,sample_weight)
    def predict_proba(self,X):
        p=super().predict_proba(X); print("predict_proba shape",p.shape); return p
st=CausalStudy(df,design=PointTreatment(outcome="Y",treatment="A",adjustment=COV))
r=st.identify(CounterfactualMean()).estimate(outcome_learner=OracleQ(),treatment_learner=SpyG(arms=3),random_state=3,cross_fit=False)
print(r.summary()[:1500])
nu=r.nuisances; print(type(nu), len(nu)); 
for x in nu: print(type(x), [a for a in dir(x) if not a.startswith('_')][:40])
N=nu[0]
print("propensity type",type(N.propensity)); pr=N.propensity
print([a for a in dir(pr) if not a.startswith('_')])
G=g_multi(W)
for name in dir(pr):
    if name.startswith('_'): continue
    v=getattr(pr,name)
    if isinstance(v,np.ndarray): print(name,v.shape, v[:3])
    if isinstance(v,dict): print(name,{k:(np.asarray(x)[:3]) for k,x in v.items()})
print("true G[:3]",G[:3])
print("outcome",type(N.outcome)); o=N.outcome
for name in dir(o):
    if name.startswith('_'): continue
    v=getattr(o,name)
    if isinstance(v,np.ndarray): print(name,v.shape,v[:3])
    if isinstance(v,dict): print(name,{k:(np.asarray(x)[:3]) for k,x in v.items()})
print("true Q",[Q_bin(a,W)[:3] for a in range(3)], "A",df.A.values[:3])
fl=r.fluctuations; print(fl.keys()); 
for k,f in fl.items(): print(k,f.epsilon,f.names,f.converged)
