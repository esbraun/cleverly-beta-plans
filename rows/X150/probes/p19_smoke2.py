"""Smoke 2: (a) CatBoost 100 iterations, binary, cross-fitted; (b) continuous outcome with
declared q_bounds, cross-fitted, linear/logistic learners; (c) three arms, logistic learners,
in sample (the registered multi-arm row is in sample)."""
import warnings, sys, json, numpy as np
warnings.filterwarnings("ignore")
from sklearn.linear_model import LogisticRegression, LinearRegression
from catboost import CatBoostClassifier
from cleverly.estimators import TMLE
from _law import *
which=sys.argv[1]; n=int(sys.argv[2]); R=int(sys.argv[3]); out=sys.argv[4]
LR=lambda: LogisticRegression(max_iter=2000)
CB=lambda: CatBoostClassifier(iterations=100,depth=4,random_seed=0,verbose=0,allow_writing_files=False,thread_count=1)
with open(out,"w") as fh:
    for rep in range(R):
        try:
            if which=="cb":
                df=draw(n,20_000+rep)
                t=TMLE(outcome_learner=CB(),treatment_learner=CB(),random_state=rep,estimands=("ate","att","rr"),simultaneous=False)
            elif which=="cont":
                df=draw(n,30_000+rep,"continuous")
                t=TMLE(outcome_learner=LinearRegression(),treatment_learner=LR(),random_state=rep,estimands=("ate","att","atc"),q_bounds=(-25.0,25.0),simultaneous=False)
            else:
                df=draw(n,40_000+rep,"binary",arms=3)
                t=TMLE(outcome_learner=LR(),treatment_learner=LR(),cross_fit=False,random_state=rep,estimands=("ate","ey","rr","att"),simultaneous=False)
            r=t.fit(df,outcome="Y",treatment="A",covariates=list(COV)).single()
            rec={k:[e.psi,e.ci[0],e.ci[1],e.std_error] for k,e in r.estimates.items()}
        except Exception as e:
            rec={"error":f"{type(e).__name__}: {e}"[:300]}
        fh.write(json.dumps({"rep":rep,**rec})+"\n"); fh.flush()
