"""n = 40,000, 1% events off the rule and none among the followers of A = W; hazard walk and point fit of the same rule."""
from common import *
from cleverly.longitudinal import LTMLE, DynamicRegimen
from cleverly.estimators import TMLE
from cleverly.interventions import Rule, Static
from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier
n=40000; r=np.random.default_rng(0); w=r.binomial(1,.5,n); a=r.binomial(1,.35+.3*w); y=np.where(a!=w,r.random(n)<.01,0).astype(int)
d=pd.DataFrame(dict(W=w,A=a,Y1=y))
for al in ("iterative",):
    x=LTMLE({"rule":DynamicRegimen("rule",(lambda h: np.asarray(h["W"]).astype(int),),rule_kind="known"),"ctl":0},reference="ctl",horizons=[1],simultaneous=False,random_state=0,n_folds=2,survival_model="hazard",targeting=al,outcome_learner=DecisionTreeClassifier(max_depth=2),treatment_learner=LogisticRegression(),**({"step_size":.01,"max_steps":500} if False else ({"step_size":.05} if al=="one_step" else {}))).fit(d,outcome=["Y1"],treatment="A",baseline=["W"])
    show(al,x); f=next(iter(x.fits.values())).hazard; print("   conv",f.converged,f.failure,getattr(getattr(f,"outcome_floor",None),"lower",None))
p=TMLE(outcome_learner=DecisionTreeClassifier(max_depth=2),treatment_learner=LogisticRegression(),n_folds=2,random_state=0,interventions=(Rule(lambda f: np.asarray(f["W"]).astype(int),name="rule"),Static(0,name="ctl")),estimands=["ey_regime"]).fit(d,outcome="Y1",treatment="A",covariates=["W"]).single()
show("point",p); info(p)
