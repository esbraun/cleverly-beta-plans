import warnings, sys, numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression, LinearRegression
warnings.simplefilter("ignore")
sys.path.insert(0, "/home/user/cleverly-tmle")
from cleverly.estimators import TMLE
from scipy.stats import norm
def expit(x): return 1/(1+np.exp(-x))
beta=float(sys.argv[1]); R=int(sys.argv[2]); n=int(sys.argv[3]); scale=float(sys.argv[4])
eff=0.1
def law(n,r):
    W1=r.normal(size=n); W2=r.normal(size=n)
    A=r.binomial(1, expit(0.4*W1-0.3*W2))
    Y=(beta*W1+0.5*W2+eff*A+r.normal(size=n))*scale
    return pd.DataFrame(dict(W1=W1,W2=W2,A=A,Y=Y))
ey1=eff*scale; ate=eff*scale
rows=[]
for rep in range(R):
    fr=law(n,np.random.default_rng(5000+rep))
    for name,kw in (("rel",{}),("sv",{"stopping":"scaled_var"}),("ss",{"stopping":"sample_size"}),("sv1",{"stopping":"scaled_var","targeting":"one_step"}),("ss1",{"stopping":"sample_size","targeting":"one_step"})):
        res=TMLE(outcome_learner=LinearRegression(), treatment_learner=LogisticRegression(C=1e6,max_iter=2000), cross_fit=False, simultaneous=False, random_state=0, max_iter=200, estimands=("ate","ey1"), **kw).fit(fr,outcome="Y",treatment="A",covariates=["W1","W2"]).single()
        for est,tv in (("ate",ate),("ey1",ey1)):
            e=res.estimates[est]; se=float(e.std_error); s=float(e.score); p=float(e.psi)
            rows.append(dict(cfg=name,est=est,b=abs(s)/se,err=(p-tv)/se,cv=abs(p-tv)<=1.96*se,covw=abs(p-tv)<=1.96*se+abs(s)))
d=pd.DataFrame(rows); g=d.groupby(["est","cfg"])
out=pd.DataFrame(dict(cov=g.cv.mean(),covw=g.covw.mean(),meanb=g.b.mean(),maxb=g.b.max(),share_b_gt_01=g.b.apply(lambda b:(b>0.01).mean()),bias_se=g.err.mean(),sd_err=g.err.std()))
out["printed"]=g.b.apply(lambda b:(norm.cdf(1.96-b)-norm.cdf(-1.96-b)).mean())
out["worst"]=g.b.apply(lambda b:(2*norm.cdf(1.96-b)-1).mean())
print(f"beta={beta} n={n} R={R} scale={scale}"); print(out.round(4).to_string())
