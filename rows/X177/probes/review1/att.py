import warnings, numpy as np, pandas as pd
warnings.simplefilter("ignore")
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly.estimators import TMLE
from cleverly.sensitivity import covariate_balance
rng=np.random.default_rng(7); n=3000
w1,w2=rng.normal(size=(2,n)); g=1/(1+np.exp(-(-0.5+1.8*w1))); a=(rng.random(n)<g).astype(float)
wt=rng.exponential(size=n)+0.1
f=pd.DataFrame({"W1":w1,"W2":w2,"A":a,"Y":a+w1+rng.normal(size=n),"wt":wt})
def wvar(x,w):
    t=w.sum(); m=(w*x).sum()/t; return (w*(x-m)**2).sum()/(t-(w**2).sum()/t)
for est_ in ("att","atc"):
  for weights in (None,"wt"):
    res=TMLE(outcome_learner=LinearRegression(),treatment_learner=LogisticRegression(max_iter=3000),n_folds=3,random_state=0,q_bounds=(-30.,30.)).fit(f,outcome="Y",treatment="A",**({"weights":weights} if weights else {})).single()
    gh=res.nuisance.propensity.arm(1.0); lo,hi=res.config.g_bounds_conditional; gc=np.clip(gh,lo,hi)
    base=wt if weights else np.ones(n)
    t,c=a==1,a==0
    if est_=="att": om=np.where(t,base,base*gc/(1-gc)); spd=lambda x: np.sqrt(wvar(x[t],base[t]))
    else: om=np.where(c,base,base*(1-gc)/gc); spd=lambda x: np.sqrt(wvar(x[c],base[c]))
    b=covariate_balance(res,estimand=est_,draws=0).to_frame().set_index("covariate")
    for col in ("W1","W2"):
        x=f[col].to_numpy(); sp=spd(x)
        h=(np.average(x[t],weights=om[t])-np.average(x[c],weights=om[c]))/sp
        print(est_, weights, col, f"lib={b.loc[col,'smd_weighted']:.10f} hand={h:.10f} spread lib={b.loc[col,'spread']:.8f} hand={sp:.8f}", b.loc[col,'contrast'])
    bb=covariate_balance(res,estimand=est_,random_state=0)
    fr=bb.to_frame(); print("  band", fr[["smd_weighted","smd_null_low","smd_null_high","smd_weighted_p"]].round(4).values.tolist(), bb.draws)
