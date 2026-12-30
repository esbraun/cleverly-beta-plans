import warnings,numpy as np,pandas as pd
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly.interventions import FittedPolicy,ModifiedPolicy
from cleverly.longitudinal import LTMLE,DynamicRegimen
warnings.simplefilter("ignore")
p=ModifiedPolicy("one",apply=lambda a,h: np.ones(len(a)),policy_kind="known")
q=DynamicRegimen("q",(FittedPolicy("f",fit=lambda f:p,target="fold_average"),))
import cleverly.longitudinal.sequential as S
solve=S._fluctuate_node
def spy(*args,**kw):
    u=solve(*args,**kw)
    if "fold " in kw["label"]: reasons.append(u.failure)
    return u
S._fluctuate_node=spy
for controls in [{},dict(max_iter=4,step_bound=.1),dict(node_bounds={1:(.03,1.)})]:
    changed=[]
    for seed in range(393,425):
        r=np.random.default_rng(seed)
        i=np.arange(144)
        d=pd.DataFrame(dict(g=i//12,w=r.normal(size=len(i)),a=i%2,
            y=r.binomial(1,np.where(i%2,.08,.32))))
        reasons=[]
        x=LTMLE([q],n_folds=2,random_state=0,simultaneous=False,
            treatment_learner=LogisticRegression(),outcome_learner=LinearRegression(),
            **controls).fit(d,baseline=["w"],treatment=["a"],outcome="y",id="g")
        u=next(iter(x.fits.values())).steps[0].fluctuation
        if u.failure is None and any(reasons):
            changed.append((seed,reasons))
    print(controls,len(changed),changed[:1])
