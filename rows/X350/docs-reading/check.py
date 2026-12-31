from pathlib import Path
import cleverly
assert Path(cleverly.__file__).resolve() == Path("tmle/src/cleverly/__init__.py").resolve()
print("import verified",Path(cleverly.__file__).resolve().relative_to(Path.cwd()))
import numpy as np, pandas as pd, warnings
from sklearn.linear_model import LogisticRegression, LinearRegression
from sklearn.tree import DecisionTreeClassifier
from cleverly.longitudinal import LTMLE, DynamicRegimen
g=np.random.default_rng(4)
n=900
w=np.repeat([0,1],n//2)
a=g.integers(0,3,n)
rule=a==w
static=a==2
kind=g.integers(0,2,n)
first=g.random(n)<.4
last=first|static|rule|(g.random(n)<.2)
zero=np.flatnonzero(rule & ~first)[:5]
last[zero]=False
d=pd.DataFrame(dict(W=w,A=a,wt=1.,E1=first*1,E2=last*1))
d.loc[zero,"wt"]=0
for j,c in enumerate("PQ"):
    for k in [1,2]: d[f"{c}{k}"]=d[f"E{k}"]*(kind==j)
reg={"rule":DynamicRegimen("rule",(lambda h:np.asarray(h["W"]).astype(int),),rule_kind="known"),"static":2,"ctl":0}
for lab,f in [("rule",rule),("static",static)]:
    print(lab,"survivors",sum(f&~last),"positive",sum(f&~last&(d.wt>0)),"final events",np.bincount(kind[f&~first&last]))
def show(label,e):
    try: ci=tuple(round(float(x),8) for x in e.ci)
    except Exception as exc: ci=type(exc).__name__
    print(label, "%.9g %.4g"%(e.psi,e.plugin_std_error),e.inference,e.support.label,ci)
for model,out in [("hazard",{c:[c+"1",c+"2"] for c in "PQ"}),("iterated_mean",["E1","E2"])]:
    with warnings.catch_warnings(record=True) as msgs:
        r=LTMLE(reg,reference="ctl",horizons=[1,2],n_folds=1,random_state=4,
            treatment_learner=LogisticRegression(),outcome_learner=DecisionTreeClassifier(max_depth=3,min_samples_leaf=5,random_state=4),
            survival_model=model,**({} if model=="hazard" else dict(pseudo_learner=LinearRegression()))).fit(d,outcome=out,treatment="A",baseline=["W"],weights="wt")
    print(model,"converged",r.converged,sorted(set(type(m.message).__name__ for m in msgs)))
    if model=="hazard": print(r.incidence_total().to_string(index=False))
    for lab in ["rule","static"]:
        if model=="hazard":
            names=[f"cif_regimen[{lab}, {c} @ t=2]" for c in "PQ"]
            for name in names: show(name,r.estimates[name])
            show(lab+" sum",r.contrast(lambda x:x[0]+x[1],names,scale="level"))
            show(lab+" diff",r.contrast(lambda x:x[0]+x[1],[f"ate_regimen[{lab} vs ctl, {c} @ t=2]" for c in "PQ"]))
        else: show(lab+" any",r.estimates[f"risk_regimen[{lab} @ t=2]"])
        show(lab+" rmst",r.rmst(lab,3))
