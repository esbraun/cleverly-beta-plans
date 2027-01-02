import sys
if "trial" in sys.argv:
    import trial
from reach import *
from cleverly.estimators import TMLE
from cleverly.interventions import Rule,Static
from sklearn.linear_model import LogisticRegression
import pandas as pd
warnings.simplefilter("ignore")
for tag in ["plain","level","zero","reverse","cluster","folds","repeat","one"]:
    i=np.arange(1200)
    w,a=i%2,i//2%2
    y=((i//4*37+w*7+a*5)%101<30+10*w+20*a).astype(float)
    if tag!="plain":
        y[(a==1)&(w==1)]=0
    if tag=="one":
        y[:]=0
    frame=pd.DataFrame(dict(W=w,A=a,V=i//4%7,Y=y,wt=1+i%3,cl=i//8))
    if tag=="zero":
        frame.loc[0,"wt"]=0
    if tag=="reverse":
        frame=frame.iloc[::-1].reset_index(drop=True)
    est=TMLE(interventions=[Static(0),Rule(lambda h:h["W"],"r",rule_kind="known")],
             estimands=["ey_regime"],cross_fit=tag in ("folds","repeat"),n_folds=5,
             repeats=3 if tag=="repeat" else 1,n_bootstrap=0,
             outcome_learner=LogisticRegression(),treatment_learner=LogisticRegression(),
             simultaneous=False,random_state=6137)
    try:
        r=est.fit(frame,outcome="Y",treatment="A",covariates=["W","V"],weights="wt",
                  **({"id":"cl"} if tag=="cluster" else {})).single()
    except ValueError as exc:
        print(tag,type(exc).__name__,str(exc)[:120])
        continue
    keys=["ey_regime[r]","ey_regime[always 0]"]
    for d in [.5,1e-150]:
        p=linear_functional(r.estimates,dict(zip(keys,[d,-d])),n=r.n,cluster=r.data.cluster,name="x",scale="difference")
        print(tag,d,summary(p))
