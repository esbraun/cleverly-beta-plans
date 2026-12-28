"""Small checks: the credit factor leaves one-node fits bit-identical (plan == credit), major 1's reference values, minor 1's ratios,
minor 2's equality tolerance, and a fractional outcome in the point estimator."""
from pathlib import Path
import sys,warnings;warnings.filterwarnings("ignore");H_=Path(__file__).resolve().parent;sys.path[:0]=[str(H_),str(H_.parent/"evidence")]
import numpy as np,pandas as pd
from scipy.stats import norm
from nodes_search import parts
from hidden_variance import group,Z
rng=np.random.default_rng(0);same=0
for i in range(400):
    g=rng.uniform(.05,.95,1);N=rng.multinomial(2000,[1-g[0],g[0]],50).astype(float);E=rng.binomial(N.astype(int),rng.choice([.001,.003,.05],2)).astype(float);p,c,_=parts(2000,g,rng.uniform(0,1,1),rng.uniform(0,1,1),N,E);same+=np.array_equal(p,c)
print("one node, 400 laws x 50 draws, plan == credit bit for bit:",same)
a=np.ones(100);print("constant .3: reference",group(a,a,np.full(100,.3),np.zeros(100),100),"plan",(.7*(1-.025**.01)/Z)**2)
for al in(.05,.1,.2): print("alpha",al,"99%% reach share %.4f"%(norm.ppf(.995)/norm.isf(al/2)*np.log(al/2)/np.log(.005)))
print("isclose(1e-9, 9e-9, rtol=1e-9):",np.isclose(1e-9,9e-9,rtol=1e-9))
from cleverly.estimators import TMLE
from sklearn.linear_model import LinearRegression,LogisticRegression
n=1000;W=rng.normal(size=n);A=rng.binomial(1,.5,n);f=pd.DataFrame(dict(W=W,A=A,Y=rng.beta(2,5,n)))
r=TMLE(outcome_learner=LinearRegression(),treatment_learner=LogisticRegression(),cross_fit=False,simultaneous=False,random_state=0,q_bounds=(0,1)).fit(f,outcome="Y",treatment="A",covariates=["W"]).single()["ate"];print("fractional outcome:",r.interval_scale,r.bounds,r.outcome_family)
import inspect;print("alpha default",inspect.signature(TMLE.__init__).parameters.get("alpha"))
