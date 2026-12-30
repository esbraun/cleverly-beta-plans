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
from cleverly.interventions import LearnedRule
for miss in [False,True]:
    if miss: f.loc[g.random(n)<.1,"Y"]=np.nan
    f["D"]=f.Y.notna()*1
    for c in (TMLE,AdaptiveIPTW):
        try:
            r=c(learned_rule=LearnedRule(),cross_fit=True,n_folds=3,random_state=23,
                outcome_learner=Lin(),treatment_learner=Log(),missingness_learner=Log(),
                q_bounds=(-6,6)).fit(f,outcome="Y",treatment="A",covariates=["W","S"],
                strata=["S"],weights="wt",delta="D" if miss else None).single()
            print(miss,c.__name__,[(k,e.inference) for k,e in r.estimates.items()])
        except Exception as err: print(miss,c.__name__,str(err)[:150])
