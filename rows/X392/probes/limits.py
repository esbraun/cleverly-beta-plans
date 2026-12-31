from routes import *
import routes as test
from cleverly.estimators import TMLE
from cleverly.effect_modification import EffectModification
from cleverly import ControlledDirectEffect
from sklearn.dummy import DummyClassifier
from trial import scope
d=sample(2,1200)
d["p1"]=expit(.4*d.S)
d["p0"]=1-d.p1
cv=dict(cross_fit=True,n_folds=5)
for label,extra in [("stack",{}),("fold",dict(targeting_scheme="fold")),("byarm",dict(outcome_by_arm=True))]:
    trial(label,d,{},cv|extra)
trial("strata",d.assign(V=d.index%2),dict(strata=("V",)),cv)
trial("weighted_fold",d.assign(w=np.where(d.index%6,.5+expit(d.S),0),c=d.index//4),dict(weights="w",mechanism_law="target",cluster="c"),cv|dict(targeting_scheme="fold"))
trial("fixed_sample",d.assign(w=1.),dict(weights="w",mechanism_law="sample"))
for u in [1e-3,1,1e3]:
    trial(f"fixed{u}",d.assign(S=u*d.S),{},dict(outcome_learner=DummyClassifier()))
for seed in [5076,5135]:
    trial(str(seed),scope(seed,40),{},dict(outcome_learner=Fixed()))
trial("failed",scope(392,60),{},dict(outcome_learner=Fixed()))
for test.enabled in (False,True):
    history.clear()
    spec=EffectModification(Linear(["S"]),Modifiers(["S"]),"log_ratio")
    p={0:"p0",1:"p1"}
    m=TMLE(effect_modification=spec,outcome_learner=LogisticRegression(),cross_fit=False,random_state=392)
    z=m.fit(d,outcome="Y",treatment="A",covariates=["S"],treatment_probabilities=p).single()
    def show(label,estimates):
        print(test.enabled,label,[(x.psi,x.plugin_std_error) for x in estimates.values()],history)
        history.clear()
    show("direct",z.estimates)
    show("refit",m.refit(z.data).estimates)
    for bounds in (None,(.4,.6)):
        try:show("retarget"+str(bounds),m.retarget(z.data,z.nuisance,estimands=("log_crr_projection",),g_bounds=bounds)[0])
        except Exception as err:print("retarget",type(err).__name__,str(err)[:120])
    study=CausalStudy(d.assign(Z=d.index%2),design=PointTreatment(treatment="A",outcome="Y",adjustment=("S",),intermediate="Z",treatment_probabilities=p))
    what=ControlledDirectEffect(intermediate=0.,contrast=ConditionalContrast(Modifiers(["S"]),scale="log_ratio",model=Linear(["S"])))
    try:show("CDE",study.identify(what).estimate(outcome_learner=LogisticRegression(),intermediate_learner=LogisticRegression(),cross_fit=False,random_state=392).estimates)
    except Exception as err:print("CDE",type(err).__name__,str(err)[:120])
# isolate matrix transport and floor at an exact tie and after a change of coordinates
w=np.array([1.,1,1,1,0])
X=np.c_[np.ones(5),[-1,-1,1,1,100]]
e=np.full(5,.5)
B=.25*np.eye(2)
for total in [.500001,.5,.499999,-3.,-100.]:
    for L in [np.eye(2),np.diag([1,1e-10]),np.array([[1.,3],[0.,-2.]])]:
        J=blend(L.T@B@L,X@L,e,w,np.array([1,1,total,total,-1e20]))
        print(total,history[-1],eigvalsh(J,L.T@B@L))
trial("ruled",d,{},dict(stopping="sample_size"))
trial("linear",d,{},dict(fluctuation="linear"))
trial("indicator",d.assign(M=1),dict(missingness="M"))
trial("missingA",d.assign(R=(d.index%7!=0).astype(int),A=d.A.where(d.index%7!=0)),dict(treatment_missingness="R"))
trial("joint",d.assign(V=d.index%2),dict(strata=("V",)),cv|dict(targeting_scheme="fold"))
trial("separated",d.assign(Y=(d.S>0).astype(int)),{},dict(outcome_learner=DummyClassifier(),max_iter=1,tol=1e-14))
from cleverly.bases import Constant
for test.enabled in (False,True):
    history.clear()
    spec=EffectModification(Constant(),Modifiers(["S"]),"log_ratio")
    m=TMLE(effect_modification=spec,outcome_learner=LogisticRegression(),target_weights=True,cross_fit=False,random_state=392)
    try:show("one-column",m.fit(d,outcome="Y",treatment="A",covariates=["S"],treatment_probabilities=p).single().estimates)
    except Exception as err:print(type(err).__name__,str(err)[:115])
