import cProfile, pstats, sys, time, io
import numpy as np, pandas as pd
from scipy.special import expit
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly.longitudinal import LTMLE
n=int(sys.argv[1]); rng=np.random.default_rng(4715)
w=rng.normal(size=(n,2)); a=rng.binomial(1, expit(0.3*w[:,0])); y=rng.binomial(1, expit(-0.5+0.4*a+0.3*w[:,0]))
l2=rng.normal(size=n)+0.3*w[:,0]+0.3*a; a2=rng.binomial(1, expit(0.4*l2)); y2=rng.binomial(1, expit(-0.5+0.4*a2+0.3*l2+0.2*y))
panel=pd.DataFrame(dict(W=w[:,0],A1=a,Y1=y,L2=l2,A2=a2,Y2=y2))
fitted=LTMLE({"always":1,"never":0}, outcome_learner=LogisticRegression(max_iter=200), pseudo_learner=LinearRegression(), treatment_learner=LogisticRegression(max_iter=200), n_folds=2, simultaneous=False, random_state=4715).fit(panel, outcome="Y2", treatment=["A1","A2"], baseline=["W"], time_varying=[[],["Y1","L2"]])
ctl = 0.3*w[:,0]+rng.normal(size=n)
pr=cProfile.Profile(); t=time.perf_counter(); pr.enable()
from cleverly import validation as val
out=val.refute(fitted, estimand=list(fitted.estimates)[0], tests=["future_treatment"], future_treatment_control=ctl)
pr.disable(); print("wall", time.perf_counter()-t)
s=io.StringIO(); pstats.Stats(pr, stream=s).sort_stats("cumulative").print_stats(40); print(s.getvalue()[:7000])
