"""X146, X147, X149. Fixed-data comparisons, no estimated coverage. Run with -B."""
import sys
import warnings
from pathlib import Path
import numpy as np
import pandas as pd
import cleverly as cv
from cleverly.estimators import TMLE
from cleverly.datasets import make_longitudinal
from sklearn.linear_model import LogisticRegression as LR
from sklearn.dummy import DummyClassifier as Prior
from scipy.special import expit

def see(case, expected, fn):
    with warnings.catch_warnings(record=True) as alerts:
        warnings.simplefilter("always")
        try:
            x = fn()
            result = str(x)[:650]
        except Exception as err:
            x = None
            result = f"{type(err).__name__} {str(err)[:350]}"
        print(case, "| expect", expected, "| observed", result,
              "| warnings", sorted({a.category.__name__ for a in alerts}), flush=True)
        return x

def law(n=600, seed=0):
    # X147/probes/_common.py, four-column case
    rng = np.random.default_rng(seed)
    w = rng.normal(size=(n, 4))
    a = (rng.random(n) < expit(.4*w[:,0]-.3*w[:,1])).astype(float)
    y = (rng.random(n) < expit(.5*a+.5*w[:,0]-.4*w[:,2])).astype(float)
    return pd.DataFrame(w, columns=list(W)).assign(A=a,Y=y)

W = ("W1","W2","W3","W4")
def study(frame, adjustment=W, **kw):
    return cv.CausalStudy(frame, design=cv.PointTreatment(outcome="Y", treatment="A",
                                                          adjustment=adjustment, **kw))

def pipeline():
    from sklearn.compose import ColumnTransformer
    from sklearn.pipeline import Pipeline
    from sklearn.preprocessing import StandardScaler, OneHotEncoder
    from sklearn.model_selection import GridSearchCV
    frame = law(2000,4)
    frame = frame.assign(region=np.resize(["n","s","e"],2000), wt=np.where(frame.W1>0,2.,1.),
                         cl=np.arange(2000)%200)
    for opts in [{},{"weights":"wt"},{"cluster":"cl"}]:
        s = study(frame,("W1","region","W2"),**opts)
        print("X146-F1 encoded", s.data.covariate_names)
        for role in ["outcome_learner","treatment_learner"]:
            for kind in ["named","grid","indices"]:
                named = kind != "indices"
                prep = ColumnTransformer([
                    ("num",StandardScaler(),["W1","W2"] if named else [0,1]),
                    ("cat",OneHotEncoder(handle_unknown="ignore"),["region"] if named else [2,3])
                ],remainder="passthrough")
                learner = Pipeline([("prep",prep),("fit",LR())])
                if kind == "grid":
                    learner = GridSearchCV(learner,{"fit__C":[1.]},cv=2)
                args = dict(outcome_learner=LR(),treatment_learner=LR(),random_state=1)
                args[role] = learner
                see(f"X146-F1 {opts} {role} {kind}", "MethodConfigurationError by name" if named
                    else "numeric fit", lambda: s.estimate(cv.ATE(),**args).to_frame().psi.tolist())

def learners():
    from sklearn.tree import DecisionTreeClassifier
    from cleverly.learners import GLM, screen_by_outcome
    from cleverly.learners._fitting import predict_probabilities
    from cleverly.estimators._nuisance import fit_mixed_density
    from cleverly.learners.crossfit import Folds
    from cleverly.interventions import Shift
    rng = np.random.default_rng(146)
    x = rng.normal(size=(2000,4))
    a = rng.binomial(1,.5,len(x))
    y = rng.binomial(1,expit(x[:,2]+x[:,0]))
    for missing in ["clean","nan","1%","inf"]:
        z = x.copy()
        if missing == "1%":
            z[rng.random(x.shape)<.01] = np.nan
        elif missing != "clean":
            z[5,2] = float(missing)
        for name, fn in [("glm",lambda: GLM().fit(z,y).active_),
                         ("screen",lambda: screen_by_outcome(z,a,y))]:
            see(f"X146-F3 {name} {missing}", "DataError naming column(s)" if missing!="clean"
                else "mask", fn)
    x = np.random.default_rng(0).normal(size=(4000,2))
    p = expit(1.2+x[:,0])
    t = (np.random.default_rng(1).random(len(x))<p).astype(int)
    def sl():
        return cv.SuperLearner(library=[("lr",LR()),("tree",DecisionTreeClassifier(
            max_depth=3,random_state=0)),("prior",Prior(strategy="prior"))],
            task="classification",n_folds=3,random_state=0)
    base = sl().fit(x,t)
    for lo, hi in [(1,2),(1,3),(0,2),("no","yes")]:
        labels = np.where(t,hi,lo)
        def compare():
            fit = sl().fit(x,labels)
            deltas = [np.max(np.abs(np.asarray(getattr(fit,k))-np.asarray(getattr(base,k))))
                      for k in ("coef_","cv_risk_")]
            prob, ref = fit.predict_proba(x), base.predict_proba(x)
            return fit.classes_, deltas, np.max(abs(prob-ref)), np.max(abs(prob[:,::-1]-ref))
        see(f"X146-F2 {lo},{hi}","DataError numeric target" if isinstance(lo,str)
            else "classes retained, max gaps <=1e-10, swapped gap >0.1",compare)
        if isinstance(lo,str):
            continue
        m = LR().fit(x,labels)
        see(f"X146-F8 {lo},{hi}","positive then negative correlation",lambda:
            np.corrcoef(np.column_stack([p,predict_probabilities(m,x,[lo,hi])[:,::-1]]).T)[0,1:])
    for hi in [5.,1.]:
        for learner in [LR(),sl()]:
            def atoms():
                d,_ = fit_mixed_density(learner,x,t*hi,np.ones(len(t)),
                                         Folds(np.arange(len(t))%3,3),atoms=(0.,hi))
                q = np.asarray(d.atom_probabilities)
                return t.mean(),q.mean(0),np.corrcoef(np.column_stack([p,q]).T)[0,1:]
            see(f"X146-F8 atoms {hi} {type(learner).__name__}",
                "last mass near observed, correlations negative then positive",atoms)
    df = pd.DataFrame(dict(W=x[:,0],A=t,Y=rng.binomial(1,expit(x[:,0]+.5*t))))
    for model in [LR(),sl()]:
        see(f"X146-F8 public shift {type(model).__name__}","finite estimate, inspect status",
            lambda: TMLE(policies=[Shift(1,cap=1)],ratio="density",treatment_learner=model,
                         outcome_learner=LR(),random_state=0).fit(df,outcome="Y",treatment="A",
                         covariates=["W"],dose_atoms=(0.,1.)).to_frame().to_dict("records"))

def gformula():
    # Retain the original evidence's GLM, LR, RF/SL learners, weights, draws and seeds.
    from cleverly.longitudinal import ParametricGFormula
    from sklearn.ensemble import RandomForestClassifier
    rng = np.random.default_rng(1)
    f,_ = make_longitudinal(n=4000,seed=0)
    obs = f.L2.notna().to_numpy()
    cat = np.where(rng.uniform(size=len(f))<expit(1.5+1.5*f.W1.fillna(0).to_numpy()),2,1)
    cat[:40] = 0
    f["wt"] = np.where(np.arange(len(f))<40,0.,1.)
    for k,c in enumerate(["La","Lb","Lc"]):
        f[c] = np.where(obs,(cat==k).astype(float),np.nan)
    f.loc[obs,"Y"] = np.where(f.loc[obs,"Y"].notna(),
        rng.binomial(1,np.where(cat[obs]==2,.85,.25)).astype(float),np.nan)
    cols = dict(outcome="Y",treatment=["A1","A2"],baseline=["W1","W2"],
                time_varying=[[],["La","Lb","Lc"]],censoring=["C1","C2"],weights="wt")
    for mode in ["zero","positive","swap"]:
        frame = f.copy()
        if mode == "positive":
            frame["wt"] = 1.
        if mode == "swap":
            frame.loc[obs,"Y"] = 1-frame.loc[obs,"Y"]
        lib = [("lr",LR()),("rf",RandomForestClassifier(n_estimators=50,min_samples_leaf=20,
                                                         random_state=0))]
        for key, learner in [("glm",None),("lr",LR()),
            ("sl",cv.SuperLearner(library=lib,task="classification",n_folds=3,random_state=0)),
            ("untasked",cv.SuperLearner(library=lib,n_folds=3,random_state=0))]:
            def fit():
                r = ParametricGFormula({"always":1,"never":0},reference="never",
                    covariate_types={("La","Lb","Lc"):"categorical"},covariate_learner=learner,
                    n_draws=50,random_state=0).fit(frame,**cols)
                return {k:float(v.psi) for k,v in r.estimates.items()}, getattr(learner,"task",None)
            see(f"X146-F8/F9 {mode} {key}", ("means ~0.31" if mode=="swap" else "means ~0.69")
                + ", untasked matches classification and remains unset",fit)

def duplicates():
    rng = np.random.default_rng(0)
    n = 20000
    w, v = rng.normal(size=n),rng.normal(size=n)
    a = (rng.random(n)<expit(1.5*w)).astype(float)
    y = (rng.random(n)<expit(.5*a+1.5*w+.3*v)).astype(float)
    f = pd.DataFrame(dict(W1=w,W2=v,K=w,A=a,Y=y))
    for ta in [("W1",),("K",),(),("W1","W2"),("K","W2"),("W2",)]:
        def fit():
            s = study(f,("W1","W2","K"),treatment_adjustment=ta)
            r = s.estimate(cv.ATE(),outcome_learner=Prior(strategy="prior"),
                           treatment_learner=LR(),random_state=1)
            return s.data.treatment_covariate_names,r.to_frame()[["psi","std_err","support"]].values
        see(f"X147-F1 {ta}","twins identical, removing W1 raises psi",fit)

def ctmle():
    s = study(law())
    args = dict(outcome_learner=LR(),treatment_learner=LR(),random_state=1)
    for e,sel in [(cv.RiskRatio(),"rr"),(cv.OddsRatio(),"or"),(cv.CounterfactualMean(),"ey"),
                  (cv.CounterfactualMean(0),"ey0"),(cv.CounterfactualMean(1),"ey1")]:
        eff = s.identify(e)
        print("X147-F2",sel,"listed",any(m.name=="collaborative_tmle" and m.available
                                        for m in eff.available_methods()))
        for key in [None,sel,"ate"]:
            method = "collaborative_tmle" if key is None else cv.CollaborativeTMLEMethod(
                selection_estimand=key)
            for name,fn in [("plan",lambda: str(eff.planned_fits(method,**args))[:130]),
                            ("fit",lambda: eff.estimate(method,**args).to_frame().psi.tolist())]:
                see(f"X147-F2 {sel} {key} {name}",
                    "mismatch refused" if key=="ate" else "default = explicit",fn)

def clusters():
    from cleverly.data import CausalData
    f = law(2000,4)
    for n in [0,20,600]:
        for dtype in ["float64","Int64"]:
            g = f.assign(c=pd.Series(np.arange(2000)%200,dtype=dtype))
            g.loc[g.index[:n],"c"] = np.nan
            def fit():
                s = study(g,cluster="c")
                r = s.estimate(cv.ATE(),outcome_learner=LR(max_iter=1000),
                               treatment_learner=LR(max_iter=1000),random_state=3)
                return s.data.n_clusters,r.to_frame()[["psi","std_err","support"]].values
            see(f"X147-F3 point {n} {dtype}","missing IDs refused" if n else "200 clusters",fit)
    for missing in [False,True]:
        f,_ = make_longitudinal(n=400,seed=11)
        f["c"] = (np.arange(400)%40).astype(float)
        ids = (np.arange(200)%20).astype(float)
        if missing:
            f.loc[:9,"c"] = np.nan
            ids[:5] = np.nan
        rng = np.random.default_rng(0)
        see(f"X147-F3 arrays {missing}","refuse" if missing else "20 clusters",
            lambda: CausalData.from_arrays(rng.normal(size=200),rng.integers(0,2,200),
                                          rng.normal(size=(200,2)),id=ids).n_clusters)
        see(f"X147-F3 longitudinal {missing}","refuse" if missing else "container",
            lambda: type(cv.CausalStudy(f,design=cv.LongitudinalTreatment(
                outcome="Y",treatment=("A1","A2"),baseline=("W1","W2"),
                time_varying=((),("L2",)),censoring=("C1","C2"),cluster="c")).data).__name__)

def bands():
    from cleverly.inference.multiplier import simultaneous_bands, median_bands, multiplier_critical_value
    rng = np.random.default_rng(149)
    c = np.repeat(np.arange(60),40)
    w = rng.normal(size=len(c))
    a = rng.binomial(1,expit(.4*w))
    y = rng.binomial(1,expit(2.5*rng.normal(size=60)[c]+.5*a+.2*w))
    f = pd.DataFrame(dict(W=w,A=a,Y=y,cl=c))
    fit = TMLE(outcome_learner=LR(),treatment_learner=LR(),estimands=["ey","ate"],
               random_state=0,n_multiplier=10000,multiplier_kind="mammen").fit(
                   f,outcome="Y",treatment="A",covariates=["W"],id="cl").single()
    fam = {k:fit.estimates[k] for k in fit.simultaneous.bands}
    print("X149-F1 fitted",list(fam),getattr(fit.simultaneous,"critical_value",None))
    for name,codes in [("none",None),("collapsed",c//2),("rows",np.arange(len(c))),("valid",c)]:
        for method,fn in [("direct",lambda: simultaneous_bands(fam,cluster=codes,random_state=0)),
                ("median",lambda: median_bands([fam,fam],fam,cluster=codes,random_state=0))]:
            see(f"X149-F1 {name} {method}","match fitted" if name=="valid" else "CapabilityError",
                lambda: fn().critical_value)
    see("X149-F1 row multiplier mutation","smaller critical value",lambda: multiplier_critical_value(
        np.column_stack([p.influence_curve for p in fam.values()]),
        np.array([p.std_error for p in fam.values()]),n=len(c),n_replicates=10000,
        kind="mammen",random_state=0))

if __name__=="__main__":
    np.random.seed(146)
    print("source",Path(cv.__file__).resolve().parts[-3:])
    if sys.argv[1:]==["--bands-only"]:
        bands()
        raise SystemExit(0)
    if sys.argv[1:]:
        raise ValueError(sys.argv[1:])
    for part in (pipeline,learners,duplicates,ctmle,clusters,bands,gformula):
        see(part.__name__,"section complete (None)",part)
