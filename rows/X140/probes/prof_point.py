import cProfile,pstats,sys,time,warnings,io
import numpy as np, pandas as pd
warnings.filterwarnings("ignore")
from sklearn.linear_model import LogisticRegression, LinearRegression
from sklearn.base import BaseEstimator, ClassifierMixin
from cleverly.estimators import CTMLE
import cleverly
class L0(ClassifierMixin,BaseEstimator):
    "logistic on at most 5 columns"
    def fit(self,X,y,sample_weight=None):
        self.m_=LogisticRegression(C=1.0,max_iter=50).fit(X[:,-5:],y,sample_weight); self.classes_=self.m_.classes_; return self
    def predict_proba(self,X): return self.m_.predict_proba(X[:,-5:])
n,p,strat=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]
rng=np.random.default_rng(1); W=rng.normal(size=(n,p)); b=np.r_[.5,-.4,.3,np.zeros(p-3)]
A=rng.binomial(1,1/(1+np.exp(-W@b))); Y=rng.binomial(1,1/(1+np.exp(-(-.5+.6*A+W@b*.8))))
df=pd.DataFrame(W,columns=[f"w{i}" for i in range(p)]); df["A"]=A; df["Y"]=Y
from cleverly.data import CausalData
import inspect
data=CausalData.from_frame(df,outcome="Y",treatment="A",covariates=[f"w{i}" for i in range(p)]) if hasattr(CausalData,"from_frame") else None
e=CTMLE(strategy=strat,outcome_learner=LogisticRegression(),treatment_learner=L0(),random_state=0,estimands=["ate"])
pr=cProfile.Profile(); t=time.time(); pr.enable(); r=e.fit(data); pr.disable(); print("wall",time.time()-t)
s=io.StringIO(); ps=pstats.Stats(pr,stream=s).sort_stats("cumtime"); ps.print_stats("cleverly|_logistic.py|sum|expit",45); print(s.getvalue()[:7000])
