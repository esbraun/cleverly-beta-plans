"""Controlled point ATE EIF and out-of-fold membership checks, independent of registered studies."""
import numpy as np,pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import PolynomialFeatures
import cleverly as cl
g=np.random.default_rng(306)
rows=[]
for w in (0,1):
    for a in (0,1):
        m=(300,700)[w] if a else (700,300)[w]
        mu=((.2,.5),(.4,.6))[w][a]
        rows.extend((w,a,int(i<round(mu*m))) for i in range(m))
g.shuffle(rows)
f=pd.DataFrame(rows,columns=['w','a','y'])
d=cl.PointTreatment(outcome='y',treatment='a',adjustment=('w',))
def glm(): return LogisticRegression(C=np.inf,tol=1e-12,max_iter=1000)
e=cl.CausalStudy(f,design=d).identify(cl.ATE(reference=0)).estimate(
    outcome_learner=make_pipeline(PolynomialFeatures(2,interaction_only=True,include_bias=False),glm()),
    treatment_learner=glm(),cross_fit=False,random_state=306)['ate']
w,a,y=f.to_numpy().T
p=np.where(w,.7,.3)
q1=np.where(w,.6,.5)
q0=np.where(w,.4,.2)
one=a*(y-q1)/p
zero=(1-a)*(y-q0)/(1-p)
truth=.25
expected=one-zero+q1-q0-truth
got=np.asarray(e.influence_curve).reshape(-1)
print('ATE expected .25', e.psi, 'score expected 0',got.mean(),
      'max EIF error expect <1e-6',max(abs(got-expected)),
      'sign mutant expect >1',max(abs(got-expected-2*zero)),
      'no standardization term mutant expect .05',max(abs(got-one+zero)))
print('unique row check')
# The first covariate is unique, in [2,3); its values cannot be treatment or binary W.
seen=[]
class Logged(LogisticRegression):
    def fit(self,X,y,**kw):
        self.ids=set(np.asarray(X)[(np.asarray(X)>=2)&(np.asarray(X)<3)])
        assert len(self.ids)==len(y)
        return super().fit(X,y,**kw)
    def predict_proba(self,X):
        v=np.asarray(X)
        ids=set(v[(v>=2)&(v<3)])
        assert ids
        seen.append((len(ids),len(ids & self.ids)))
        return super().predict_proba(X)
f['uid']=2+np.arange(len(f))/len(f)
d=cl.PointTreatment(outcome='y',treatment='a',adjustment=('uid','w'))
for split in [True,False]:
    seen.clear()
    cl.CausalStudy(f,design=d).identify(cl.ATE(reference=0)).estimate(
        outcome_learner=Logged(),treatment_learner=Logged(),cross_fit=split,n_folds=2,random_state=306)
    print('out-of-fold',split,'expect overlap',0 if split else len(f),'observed (rows, overlap)',seen)
