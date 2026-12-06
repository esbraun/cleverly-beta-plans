"""C2 Monte Carlo smoke (alarm rule: coverage < 0.90 or |bias| > 4 MC SE and > 0.1 outcome SD).
Binary law of _law.py; logistic-regression learners (outcome misspecified: no A x w3 term;
treatment mechanism correct up to the 0.08/0.92 clip). Default stacked CV-TMLE and in-sample."""
import warnings, sys, json, numpy as np
warnings.filterwarnings("ignore")
from sklearn.linear_model import LogisticRegression
from cleverly.estimators import TMLE
from _law import *
rng=np.random.default_rng(123); Wt=rng.normal(size=(2_000_000,P))
q1,q0,gt=Q_bin(1,Wt),Q_bin(0,Wt),g_true(Wt)
m1,m0=q1.mean(),q0.mean()
truth={"ate":m1-m0,"rr":m1/m0,"or":(m1/(1-m1))/(m0/(1-m0)),"att":((q1-q0)*gt).mean()/gt.mean(),"atc":((q1-q0)*(1-gt)).mean()/(1-gt).mean(),"ey[0]":m0,"ey[1]":m1}
print("truth",truth)
n=int(sys.argv[1]); R=int(sys.argv[2]); cf=sys.argv[3]=="cf"; out=sys.argv[4]
LR=lambda: LogisticRegression(max_iter=2000)
with open(out,"w") as fh:
    for rep in range(R):
        df=draw(n,10_000+rep)
        try:
            r=TMLE(outcome_learner=LR(),treatment_learner=LR(),cross_fit=cf,random_state=rep,estimands=("ate","rr","or","att","atc","ey"),simultaneous=False).fit(df,outcome="Y",treatment="A",covariates=list(COV)).single()
            rec={k:[e.psi,e.ci[0],e.ci[1],e.std_error] for k,e in r.estimates.items()}
        except Exception as e:
            rec={"error":f"{type(e).__name__}: {e}"[:200]}
        fh.write(json.dumps({"rep":rep,**rec})+"\n"); fh.flush()
