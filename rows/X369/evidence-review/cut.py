import numpy as np,pandas as pd,warnings
from sklearn.linear_model import LinearRegression,LogisticRegression
from cleverly.interventions import ModifiedPolicy,FittedPolicy
from cleverly.longitudinal import LTMLE,DynamicRegimen
warnings.simplefilter("ignore")
r=np.random.default_rng(0)
g=np.repeat(np.arange(60),10)
d=pd.DataFrame(dict(id=g,W=r.normal(size=600),A1=r.integers(2,size=600),A2=r.integers(2,size=600)))
d["Y"]=.5*(d.W+d.A2)+.3*r.normal(size=60)[g]+r.normal(size=600)
def choose(f):
    x=f.Y[f.A2==1].mean()-f.Y[f.A2==0].mean()
    calls.append(x)
    return ModifiedPolicy("set",apply=lambda a,h:np.full(len(a),float(x>cut)),policy_kind="known")
p=DynamicRegimen("q",(ModifiedPolicy("same",apply=lambda a,h:np.asarray(a),policy_kind="known"),
    FittedPolicy("use",fit=choose,target="fold_average")))
cut=-9
for method in ["influence_curve","jackknife"]:
    calls=[]
    fit=LTMLE([p],n_folds=4,outcome_learner=LinearRegression(),pseudo_learner=LinearRegression(),
        treatment_learner=LogisticRegression(),random_state=0,simultaneous=False,
        q_bounds=(-6.,7.),cluster_variance=method).fit(d,id="id",outcome="Y",baseline=["W"],treatment=["A1","A2"])
    e=next(iter(fit.estimates.values()))
    a=np.array(calls).reshape(-1,4)>cut
    print(cut,len(calls),a[0],(a!=a[0]).any(1).sum(),e.psi,e.std_error,e.reference_df,flush=True)
    cut=sorted(calls[:4])[1]-.001
