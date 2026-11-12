import warnings, sys, numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
warnings.simplefilter("ignore")
sys.path.insert(0, "/home/user/cleverly-tmle")
from cleverly.estimators import TMLE
from scipy.stats import norm
def expit(x): return 1/(1+np.exp(-x))
def law(n, r, prog):
    W1 = r.normal(size=n); W2 = r.normal(size=n); W3 = r.binomial(1,0.5,size=n)
    g = expit(0.3*W1 - 0.3*W2 + 0.2*W3)
    A = r.binomial(1, g)
    lin = lambda a: -0.2 + 0.15*a + prog*W1 + 0.5*W2*W2*0.5 + 0.4*W3 - 0.6*W1*W3
    Y = r.binomial(1, expit(lin(A)))
    return pd.DataFrame(dict(W1=W1,W2=W2,W3=W3,A=A,Y=Y)), lin
def truth(prog):
    r=np.random.default_rng(99); n=4_000_000
    W1 = r.normal(size=n); W2 = r.normal(size=n); W3 = r.binomial(1,0.5,size=n)
    lin = lambda a: -0.2 + 0.15*a + prog*W1 + 0.5*W2*W2*0.5 + 0.4*W3 - 0.6*W1*W3
    e1=expit(lin(1)).mean(); e0=expit(lin(0)).mean(); return e1, e1-e0
def lr(): return LogisticRegression(C=1e6, max_iter=2000)
prog=float(sys.argv[1]); R=int(sys.argv[2]); n=int(sys.argv[3])
e1, ate = truth(prog)
rows=[]
import pickle
for rep in range(R):
    fr,_ = law(n, np.random.default_rng(1000+rep), prog)
    for name, kw in (("rel",{}),("sv",{"stopping":"scaled_var"}),("sv1",{"stopping":"scaled_var","targeting":"one_step"}),("ss",{"stopping":"sample_size"})):
        res = TMLE(outcome_learner=lr(), treatment_learner=lr(), cross_fit=False, simultaneous=False, random_state=0, max_iter=200, estimands=("ate","ey1"), **kw).fit(fr, outcome="Y", treatment="A", covariates=["W1","W2","W3"]).single()
        for est, tv in (("ate",ate),("ey1",e1)):
            e=res.estimates[est]; se=float(e.std_error); s=float(e.score)
            rows.append(dict(rep=rep, cfg=name, est=est, psi=float(e.psi), se=se, b=abs(s)/se, err=(float(e.psi)-tv)/se, cv=abs(float(e.psi)-tv)<=1.96*se, covw=abs(float(e.psi)-tv)<=1.96*se+abs(s)))
d=pd.DataFrame(rows); d.to_csv(f"/tmp/claude-0/fix8-plan/pilot_a_{prog}_{n}.csv")
g=d.groupby(["est","cfg"])
out=pd.DataFrame(dict(cov=g.cv.mean(), covw=g.covw.mean(), meanb=g.b.mean(), maxb=g.b.max(), q90b=g.b.quantile(0.9), bias_se=g.err.mean(), sd_err=g.err.std()))
out["printed_bound_mean"]=g.b.apply(lambda b: (norm.cdf(1.96-b)-norm.cdf(-1.96-b)).mean())
out["worst_bound_mean"]=g.b.apply(lambda b: (2*norm.cdf(1.96-b)-1).mean())
print(f"prog={prog} n={n} R={R}"); print(out.round(4).to_string())
