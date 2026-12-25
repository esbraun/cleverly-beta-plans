from proto import *
from cleverly.interventions._rule_learners import inner_seed
S=lambda *a: int(np.random.SeedSequence(list(a)).generate_state(1,dtype=np.uint32)[0])
print("seed(7,3) == seed(7,3,0):",S(7,3)==S(7,3,0),"; inner_seed(7,3) == ",inner_seed(7,3)==S(7,3,0), "; pair (3,0) vs (0,3):",S(7,3,0),S(7,0,3))
from sklearn.base import BaseEstimator,ClassifierMixin
N=[]; ST=[]
class L(LogisticRegression):
    def fit(self,X,y,sample_weight=None): N.append(len(y)); return super().fit(X,y,sample_weight)
from sklearn.linear_model import LinearRegression
from cleverly.effect_modification import Modifiers
class R(LinearRegression):
    def fit(self,X,y,sample_weight=None): N.append(len(y)); return super().fit(X,y,sample_weight)
import time
d,g=law(1000,0)
for nm,rule in (("plug-in",LearnedRule()),("blip",LearnedRule(loss="blip",learner=R())),("EP, size by cv",LearnedRule(loss="ep",modifiers=Modifiers(["W1","W2"],domains={"W1":(-1.,1.)},levels={"W2":(0.,1.)})))):
  for V in (3,5,10):
    N.clear(); t=time.time(); e=TMLE(learned_rule=rule,outcome_learner=L(C=1e6,max_iter=1000),treatment_learner=L(C=1e6),n_folds=V,random_state=0)
    e.fit(d,outcome="Y",treatment="A",covariates=["W1","W2"],treatment_probabilities=np.column_stack([1-g,g])); T=time.time()-t
    own=N.count(N[0]); print(nm,"folds",V,"learner fits",len(N),"rule fits per fold",(len(N)-V)/V if "plug" not in nm else 1,"pair fits to add",V*(V-1)//2,"-> pair learner fits",(V*(V-1)//2)*((len(N)-V)//V if "plug" not in nm else 1),"sec %.1f"%T)
