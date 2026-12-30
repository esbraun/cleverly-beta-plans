import warnings, numpy as np, pandas as pd, proto
from cleverly.longitudinal import LTMLE, DynamicRegimen
from sklearn.linear_model import LinearRegression as Lin, LogisticRegression as Log
warnings.filterwarnings("ignore")
from cleverly.estimators import TMLE, AdaptiveIPTW
from cleverly.interventions import Rule, Stochastic, Static, ModifiedPolicy, Incremental
n=600
g=np.random.default_rng(154)
a=g.integers(2,size=n)
w=g.random(n)
s=g.integers(2,size=n)
on=(w>.7)&(a==1)&(s==0)
f=pd.DataFrame(dict(W=w,S=s,A=a,Y=np.where(on,0,g.normal(1,1,n)),wt=g.uniform(.5,1.5,n)))
i,j=np.where(on)[0][:2]
f.loc[i,"wt"]=0
f.loc[i,"Y"]=4
def d(h): return 1.*(h["W"]>.7)
sets=[dict(interventions=[Rule(d,name="r",rule_kind="known"),Static(0)]),
    dict(interventions=[Stochastic(lambda h: np.column_stack((1-.2*d(h),.2*d(h))),"st",density_kind="known"),Static(0)]),
    dict(policies=[ModifiedPolicy("p",apply=lambda a,h:a*d(h),policy_kind="known")]),
    dict(incremental=[Incremental(1.),Incremental(1.000000001)])]
for miss in (False,True):
    if miss:
        f.loc[j,"Y"]=np.nan
        f.loc[g.random(n)<.1,"Y"]=np.nan
    f["D"]=f.Y.notna()*1
    for c in [TMLE,AdaptiveIPTW]:
        for b,settings in enumerate(sets):
            try:
                r=c(**settings,outcome_learner=Lin(),cross_fit=False,random_state=1,
                    missingness_learner=Log()).fit(f,outcome="Y",treatment="A",covariates=["W","S"],
                    weights="wt",mechanism_law="target",delta="D" if miss else None,strata=["S"],treatment_probabilities=np.full((n,2),.5)).single()
                print(miss,c.__name__,b,[(k,e.inference,round(e.plugin_std_error,4)) for k,e in r.estimates.items() if "vs" not in k][:6])
            except Exception as err: print(miss,c.__name__,b,str(err)[:95])
