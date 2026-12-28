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
L,_=make_longitudinal(n=500,seed=12)
Ld=LongitudinalTreatment(outcome="Y",treatment=["A1","A2"],baseline=["W1","W2"],time_varying=[[],["L2"]],censoring=["C1","C2"])
lk=dict(outcome_learner=LogisticRegression(),pseudo_learner=LinearRegression(),treatment_learner=LogisticRegression(),censoring_learner=LogisticRegression(),random_state=5,n_folds=2,simultaneous=False)
# learners that write to y or weights, buffers
class Wr(BaseEstimator,RegressorMixin):
    def __init__(self,what="y"): self.what=what
    def fit(s,X,y,sample_weight=None):
        if s.what=="y": y-=y.mean()
        if s.what=="w" and sample_weight is not None: sample_weight/=sample_weight.sum()
        s.m_=LinearRegression().fit(X,y,sample_weight); return s
    def predict(s,X): return s.m_.predict(X)
# threads, exceptions, nested
class Nest(BaseEstimator,RegressorMixin):
    """a learner that fits a shared TMLE inside its fit"""
    log=[]
    def __init__(self,k=0): self.k=k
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
    try: des=TrialWithExternalData(outcome="Y",treatment="A",adjustment=("x1","x2"),source="S")
    except TypeError: return inspect.signature(TrialWithExternalData)
    ol=Nest(); st=CausalStudy(d,design=des); eff=st.identify(TrialATE(population="trial")); r=eff.estimate(outcome_learner=ol,treatment_learner=LogisticRegression(),random_state=0)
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

def piece(kind,fr):
    def g():
        d,_=make_shift_dose(n=300,seed=7); C=["W1","W2","W3"]
        def m(a,w):
            a+=.5; return a
        kw=dict(lower=-np.inf,upper=np.inf,map=m,inverse=lambda a,w:a-.5,derivative=lambda a,w:np.ones(len(a)))
        try: p=Piece(**kw)
        except TypeError: return __import__("inspect").signature(Piece)
        P=ModifiedPolicy(name="u",pieces=(p,),policy_kind="known"); e=TMLE(estimands=("ey_policy",),policies=[P],outcome_learner=LinearRegression(),treatment_learner=LogisticRegression(),cross_fit=False,random_state=0)
        dat=CausalData.from_arrays(outcome=d.Y.to_numpy().copy(),treatment=d.A.to_numpy().copy(),covariates=d[C].to_numpy().copy(),covariate_names=C,treatment_kind="continuous"); b=dat.treatment.copy()
        r=e.fit(dat) if fr=="arrays" else e.fit(d,outcome="Y",treatment="A",covariates=C,treatment_kind="continuous")
        return ps(r.single()),"data intact",np.array_equal(b,dat.treatment)
    return g
for fr in("frame","arrays"): go("policy function writes to its dose, "+fr,piece(0,fr))

from cleverly.learners import *
import inspect, os
def warnplace(route):
    def g():
        class NoW(BaseEstimator,RegressorMixin):
            def fit(self,X,y): self.m_=LinearRegression().fit(X,y); return self
            def predict(self,X): return self.m_.predict(X)
        ff=f.copy(); ff["wt"]=np.random.default_rng(0).uniform(.5,1.5,600)
        k=dict(outcome_learner=NoW(),treatment_learner=RandomForestClassifier(10,random_state=0),cross_fit=False,random_state=0)
        with warnings.catch_warnings(record=True) as ws:
            warnings.simplefilter("always")
            if route=="direct": r=TMLE(estimands=("ate",),**k).fit(ff,outcome="Y",treatment="A",covariates=W,weights="wt").single(); r.estimator.refit(r.data)
            elif route=="long": LTMLE({"a":[1,1]},**{**lk,"outcome_learner":RandomForestClassifier(5,random_state=0),"treatment_learner":RandomForestClassifier(5,random_state=0),"n_folds":1} if False else {**lk,"n_bootstrap":0}).fit(L,outcome="Y",treatment=["A1","A2"],baseline=["W1","W2"],time_varying=[[],["L2"]],censoring=["C1","C2"])
            else: CausalStudy(ff,design=PointTreatment(outcome="Y",treatment="A",adjustment=tuple(W),weights="wt",weights_type="sampling") if "weights" in inspect.signature(PointTreatment).parameters else D()).identify(ATE()).estimate(**k)
        return [(os.path.basename(w.filename),w.category.__name__,str(w.message)[:25]) for w in ws]
    return g
for r in("direct","study","long"): go("warning location "+r,warnplace(r))
# comparison and hashing of what the effect holds
def eq():
    rg={"a":np.array([1,1]),"n":np.array([0,0])}; q=RegimeMean(rg); s=CausalStudy(L,design=Ld); e=s.identify(q); r=e.estimate(**lk)
    out=[]
    for t,fn in (("e.estimand==q",lambda:bool(e.estimand==q)),("r.effect==e",lambda:bool(r.identified_effect==e)),("hash",lambda:hash(e.estimand)!=0)):
        try: out.append((t,fn()))
        except Exception as x: out.append((t,type(x).__name__))
    return out
go("equality with array regimens",eq)
def eq2():
    from tests.unit import _learned_rule_support as T
    q=LearnedRuleValue(LearnedRule(loss="blip",learner=RandomForestRegressor(5,random_state=0,min_samples_leaf=20))); s=CausalStudy(T.law_frame(n=403),design=PointTreatment(outcome="Y",treatment="A",adjustment=T.COVARIATES)); e=s.identify(q); r=e.estimate(outcome_learner=T.outcome_learner(),treatment_learner=T.treatment_learner(),n_folds=5,cv_evaluation=True,simultaneous=False,random_state=0)
    return "effect.estimand==question",e.estimand==q,"result.identified_effect==effect",r.identified_effect==e
go("equality with a learner in the question",eq2)
if "wt" in sys.argv[1]:
    from cleverly.learners._settled import own_copy
    import collections, types
    class Froz(dict):
        def __setitem__(s,k,v): raise TypeError("frozen")
        def __copy__(s): return s
    lr=Ridge()
    print("dict with __copy__ returning itself: caller's dict changed", (lambda d:(own_copy(d,{}) is d, d["a"] is lr))(Froz(a=lr)))
    for n,v in dict(obj=np.array([[1,2],lr,None],dtype=object),masked=np.ma.array([1.,2.],mask=[0,1]),series=pd.Series([1,2]),frame=pd.DataFrame({"a":[1]}),userdict=collections.UserDict(a=[1]),bytearr=bytearray(b"a"),simplens=types.SimpleNamespace(l=lr),partial=__import__("functools").partial(max,[1]),nested_set=frozenset([lr])).items():
        def h():
            c=own_copy(v,{}); return "same object",c is v, "inner learner shared", (c[1] is lr) if n=="obj" else None
        go("own_copy "+n,h)
