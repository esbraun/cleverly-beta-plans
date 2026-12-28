src=__import__("pathlib").Path(__file__).with_name("user_methods.py").read_text(); exec(src[:src.index("@dataclass(frozen=True)\nclass MyMethod")])
from cleverly.interventions import *
import cleverly.interventions as I
def pol(kind,frame):
    def g():
        d,_=make_shift_dose(n=300,seed=7); C=["W1","W2","W3"]
        def m(a,w):
            if kind=="dose": a+=.5; return a
            if kind=="wloc": w.loc[w.W1>0,"W1"]=0.; return a+.5
            w["g"]=1.; return a+.5
        P=ModifiedPolicy(name="u",apply=m,policy_kind="known") 
        e=TMLE(estimands=("ey_policy",),policies=[P],outcome_learner=LinearRegression(),treatment_learner=LogisticRegression(),cross_fit=False,random_state=0)
        if frame=="arrays": dat=CausalData.from_arrays(outcome=d.Y.to_numpy().copy(),treatment=d.A.to_numpy().copy(),covariates=d[C].to_numpy().copy(),covariate_names=C,treatment_kind="continuous"); b=dat.treatment.copy(),dat.covariates.copy(); r=e.fit(dat)
        else:
            r=e.fit(d,outcome="Y",treatment="A",covariates=C,treatment_kind="continuous"); dat=None
        r=r.single(); 
        return ps(r), None if dat is None else ("data intact",np.array_equal(b[0],dat.treatment),np.array_equal(b[1],dat.covariates))
    return g
for k in("dose","wloc","wnew"):
    for fr in("frame","arrays"): go(f"policy writes {k}, {fr}",pol(k,fr))
def reg(kind,frame):
    def g():
        def rule(w):
            if kind=="loc": w.loc[w.W1>0,"W1"]=0.; return (w.W1>=0).astype(int)
            if kind=="np": x=w["W1"].to_numpy(); x[x>0]=0; return (x>=0).astype(int)
            w["g"]=1; return (w.W1>0).astype(int)
        dat=f if frame=="frame" else CausalData.from_arrays(outcome=f.Y.to_numpy().copy(),treatment=f.A.to_numpy().copy(),covariates=f[W].to_numpy().copy(),covariate_names=W)
        kw=dict(outcome="Y",treatment="A",covariates=W) if frame=="frame" else {}
        R=getattr(I,"Regime",None) or getattr(I,"DynamicRule",None) or I.Rule
        return ps(TMLE(estimands=("ey_regime",),interventions=[R(rule,name="d",rule_kind="known")],outcome_learner=LinearRegression(),**K).fit(dat,**kw).single())
    return g
for k in("loc","new","np"):
    for fr in("frame","arrays"): go(f"rule writes {k}, {fr}",reg(k,fr))
L,_=make_longitudinal(n=500,seed=12)
Ld=LongitudinalTreatment(outcome="Y",treatment=["A1","A2"],baseline=["W1","W2"],time_varying=[[],["L2"]],censoring=["C1","C2"])
lk=dict(outcome_learner=LogisticRegression(),pseudo_learner=LinearRegression(),treatment_learner=LogisticRegression(),censoring_learner=LogisticRegression(),random_state=5,n_folds=2,simultaneous=False)
def dyn(kind):
    def g():
        def r2(h):
            if kind=="loc": h.loc[h.L2>0,"L2"]=1.; return (h.L2>0).astype(int)
            h["z"]=1; return (h.L2>0).astype(int)
        return ps(LTMLE({"d":[1,I.Rule(r2,name="r2",rule_kind="known")],"n":[0,0]},**lk).fit(L,outcome="Y",treatment=["A1","A2"],baseline=["W1","W2"],time_varying=[[],["L2"]],censoring=["C1","C2"]))
    return g
for k in("loc","new"): go(f"longitudinal rule writes {k}",dyn(k))
def ser():
    rg={"always":pd.Series([1,1]),"never":pd.Series([0,0])}; e=CausalStudy(L,design=Ld).identify(RegimeMean(rg)); a=ps(e.estimate(**lk)); rg["always"].iloc[1]=0; return a,"->",ps(e.estimate(**lk))
go("study regimen as Series, second estimate",ser)
def known():
    p=np.full(600,.5); d=CausalData.from_frame(f,outcome="Y",treatment="A",covariates=W,treatment_probabilities={0:p,1:p.copy()})
    e=TMLE(estimands=("ate",),outcome_learner=LinearRegression(),cross_fit=False,random_state=0); a=ps(e.fit(d).single()); v=d.known_treatment.values; v[:300]=[.2,.8]; return a,"->",ps(e.fit(d).single())
go("prepared data: known_treatment.values written",known)
# nested fit in an undecorated route / threads / exceptions
# learners that write to y or weights, buffers
class Wr(BaseEstimator,RegressorMixin):
    def __init__(s,what="y"): s.what=what
    def fit(s,X,y,sample_weight=None):
        if s.what=="y": y-=y.mean()
        if s.what=="w" and sample_weight is not None: sample_weight/=sample_weight.sum()
        s.m_=LinearRegression().fit(X,y,sample_weight); return s
    def predict(s,X): return s.m_.predict(X)
rng=np.random.default_rng(0); w=rng.uniform(.5,1.5,600); w/=w.mean()
fw=f.copy(); fw["wt"]=w
def ar(): return CausalData.from_arrays(outcome=f.Y.to_numpy().copy(),treatment=f.A.to_numpy().copy(),covariates=f[W].to_numpy().copy(),covariate_names=W,weights=w.copy())
def wr(l,how,cf):
    def g():
        k=dict(outcome_learner=l,treatment_learner=LogisticRegression(),cross_fit=cf,random_state=0); e=TMLE(estimands=("ate",),**k)
        return ps((e.fit(ar()) if how=="arrays" else e.fit(fw,outcome="Y",treatment="A",covariates=W,weights="wt")).single())
    return g
from sklearn.svm import SVR
from sklearn.neural_network import MLPRegressor
for l in (Wr("y"),Wr("w"),Ridge(solver="sag"),SGDRegressor(random_state=0),SVR(),GradientBoostingRegressor(n_estimators=5,random_state=0),HistGradientBoostingRegressor(max_iter=5),ElasticNet(copy_X=False)):
    for how in("frame","arrays"): go(f"{l} {how}",wr(l,how,False))
# threads, exceptions, nested
class Nest(BaseEstimator,RegressorMixin):
    """a learner that fits a shared TMLE inside its fit"""
    log=[]
    def __init__(s,k=0): s.k=k
    def fit(s,X,y,sample_weight=None):
        inner=Ridge(2.); e=TMLE(estimands=("ate",),outcome_learner=inner,**K); r=e.fit(f,outcome="Y",treatment="A",covariates=W).single(); Nest.log.append(r.estimator.outcome_learner is inner)
        s.m_=LinearRegression().fit(X,y); return s
    def predict(s,X): return s.m_.predict(X)
def nest():
    Nest.log=[]; CausalStudy(f,design=D()).identify(ATE()).estimate(outcome_learner=Nest(),**K); return "inner result shares the caller's learner",set(Nest.log)
go("nested fit in a learner, TMLE",nest)
from cleverly import *
import cleverly
def trial():
    import tests.unit._capability_sweep_support as S
    from cleverly import TrialWithExternalData, TrialATE
    Nest.log=[]; g=np.random.default_rng(1); n=500; x=g.normal(size=(n,2)); s=(g.random(n)<.5).astype(int); a=np.where(s==1,g.integers(0,2,n),0 if False else g.integers(0,2,n)); y=x[:,0]+a+g.normal(size=n)
    d=pd.DataFrame(dict(x1=x[:,0],x2=x[:,1],S=s,A=a,Y=y))
    import inspect
    try: des=TrialWithExternalData(outcome="Y",treatment="A",adjustment=("x1","x2"),trial="S",treatment_probability=.5)
    except TypeError: return inspect.signature(TrialWithExternalData)
    ol=Nest(); st=CausalStudy(d,design=des); eff=st.identify(TrialATE()); r=eff.estimate(outcome_learner=ol,treatment_learner=LogisticRegression(),random_state=0)
    return ps(r),"caller's learner in result",any(v is ol for v in r.learners.values()),"nested shares",set(Nest.log)
go("nested fit in a learner, trial",trial)
if "wt" in sys.argv[1]:
    from cleverly.learners._settled import _HELD
    class Boom(LinearRegression):
        def fit(s,*a,**k): raise ValueError("boom")
    def exc():
        try: CausalStudy(f,design=D()).identify(ATE()).estimate(outcome_learner=Boom(),**K)
        except ValueError: pass
        ol=Ridge(); r=TMLE(estimands=("ate",),outcome_learner=ol,**K).fit(f,outcome="Y",treatment="A",covariates=W).single()
        return "flag",_HELD.get(),"shared after",r.estimator.outcome_learner is ol
    go("after an exception",exc)
