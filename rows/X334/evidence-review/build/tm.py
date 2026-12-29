import numpy as np,pandas as pd,time,warnings;warnings.filterwarnings("ignore")
import cProfile,pstats
from sklearn.linear_model import LogisticRegression
from cleverly.estimators import TMLE
from cleverly.interventions import Static,Rule
n=100000;r=np.random.default_rng(0);W=r.normal(size=n);A=r.binomial(1,.5,n);Y=r.binomial(1,.02+.02*A)
f=pd.DataFrame(dict(W=W,A=A,Y=Y));lr=LogisticRegression()
p=cProfile.Profile();p.enable();t=time.time()
R=TMLE(outcome_learner=lr,treatment_learner=lr,cross_fit=False,random_state=0,interventions=[Static(1),Static(0),Rule(lambda h:(np.asarray(h["W"])>0)*1.,name="r",rule_kind="known")],estimands=None,simultaneous=False).fit(f,outcome="Y",treatment="A",covariates=["W"]).single()
print("fit",time.time()-t);str(R.summary());R.to_frame() if hasattr(R,"to_frame") else 0;print("all",time.time()-t);p.disable()
s=pstats.Stats(p);s.sort_stats("cumtime").print_stats("hidden|_mover_arms|hazard_bound")
