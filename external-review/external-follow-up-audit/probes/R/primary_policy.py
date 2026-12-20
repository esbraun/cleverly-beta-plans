"""Fixed-input X156 replays on the X182/X156-repros and X156-F6 law. Pass quick, map or shift."""
import sys
import warnings
import numpy as np
import pandas as pd
from scipy.special import expit
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import HistGradientBoostingClassifier as HGB
from sklearn.linear_model import LogisticRegression as LR, LinearRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import PolynomialFeatures
from cleverly import CausalStudy, PointTreatment, ModifiedTreatmentPolicy, ModifiedTreatmentPolicyEffect
from cleverly.interventions import Shift, Scale, Piecewise, ModifiedPolicy, Piece

class Counting(LR):
    calls = 0
    def fit(self,X,y,sample_weight=None):
        Counting.calls += 1
        return super().fit(X,y,sample_weight=sample_weight)

def draw(n,seed):
    r = np.random.default_rng(seed)
    w,v = r.standard_normal(n),r.standard_normal(n)
    a = .5*w-.3*v+r.standard_normal(n)
    y = (r.uniform(size=n)<expit(-.2+.4*a+.5*w-.4*v)).astype(float)
    return pd.DataFrame(dict(W1=w,W2=v,A=a,Y=y))

def check(case,expected,f,question,learn,**kw):
    Counting.calls = 0
    with warnings.catch_warnings(record=True) as seen:
        warnings.simplefilter("always")
        try:
            study = CausalStudy(f,design=PointTreatment(outcome="Y",treatment="A",
                adjustment=["W1","W2"],treatment_kind="continuous"))
            result = study.estimate(question(),**learn,**kw)
            e = next(iter(result.estimates.values()))
            value = (e.psi,e.support.label,e.support.row,str(e.support.reason)[:180],e.std_error)
        except Exception as err:
            value = (type(err).__name__,str(err)[:280])
        print(case,"expect",expected,"observed",value,"counted LR",Counting.calls,
              sorted({w.category.__name__+":"+str(w.message)[:80] for w in seen})[:4],flush=True)

def quick():
    f = draw(1500,3)
    def lr():
        return Counting(C=1e6,max_iter=2000)
    a,b = Shift(0.,cap=None),Shift(.5,cap=None)
    for policies,opts in [([b],{}),([b],dict(reference="+0.5")),([Scale(1.2,cap=None)],{}),([a,b],{})]:
        check("X156-F1 "+str((policies,opts)),"refuse zero fits" if len(policies)==1 else "fit",
              f,lambda: ModifiedTreatmentPolicyEffect(policies,**opts),
              dict(outcome_learner=lr(),treatment_learner=lr()),random_state=1)
    for seed,cf in [(21,False),(21,True),(1,True),(2,True),(3,True)]:
        frame = draw(1500 if seed==21 else 4000,seed)
        for lab in ["binary","bounded","pipeline"]:
            dead = seed!=21
            model = make_pipeline(PolynomialFeatures(1),lr()) if lab=="pipeline" else lr()
            data = frame if lab=="binary" else frame.assign(Y=.3+.4*frame.Y)
            check(f"X156-F6 {seed} cf={cf} dead={dead} {lab}",
                  "fit" if lab=="binary" else "classifier refusal before fits",data,
                  lambda: ModifiedTreatmentPolicyEffect([a,b]),
                  dict(outcome_learner=model,treatment_learner=DummyClassifier(strategy="prior")
                       if dead else lr()),random_state=4,cross_fit=cf,
                  **({} if lab=="binary" else dict(q_bounds=(.3,.7))))

def policy(mode):
    f = draw(3000,8)
    f["Y"] = .4*f.A + .3*f.A**2/4 + .5*f.W1 + np.random.default_rng(8).standard_normal(len(f))
    bounds = (float(f.Y.min())-1,float(f.Y.max())+1)
    learn = dict(outcome_learner=make_pipeline(PolynomialFeatures(2),LinearRegression()),
        treatment_learner=HGB(max_depth=2,learning_rate=.05,max_iter=200,l2_regularization=1.,
                              random_state=4))
    double = ModifiedPolicy("double",pieces=(Piece(-np.inf,np.inf,lambda a,h:2*a,
        lambda b,h:b/2,lambda b,h:.5),),policy_kind="known")
    core = dict(ratio="density",density_bins=40)
    if mode=="map":
        cases = [(key,pol,core) for key,pol in [
            ("uncapped",Shift(.5,cap=None)),("negative",Shift(-.5,cap=None)),
            ("scale",Scale(1.2,cap=None)),("piecewise",Piecewise(((-np.inf,0.,Shift(.5,cap=None)),
            (0.,np.inf,Scale(1.1,cap=None))))),("double",double)]]
        cases += [("20bins",Shift(.5,cap=None),dict(ratio="density",density_bins=20)),
                  ("in-sample",Shift(.5,cap=None),dict(core,cross_fit=False)),
                  ("classifier",Shift(.5,cap=None),{})]
    else:
        cases = [(str((d,cap,folds)),Shift(d,cap=cap),dict(core,n_folds=folds))
                 for d,cap,folds in [(.5,1.5,10),(1.,None,10),(.5,None,3),(-.5,None,3),
                                     (3.,None,3)]]
    for key,pol,opts in cases:
        check(f"X156-F8 {mode} {key}","learned row only for measured shifts/settings",f,
              lambda: ModifiedTreatmentPolicy([pol]),learn,q_bounds=bounds,random_state=4,**opts)

if __name__=="__main__":
    np.random.seed(156)
    for mode in sys.argv[1:] or ["quick","map","shift"]:
        if mode=="quick":
            quick()
        else:
            assert mode in ("map","shift")
            policy(mode)
