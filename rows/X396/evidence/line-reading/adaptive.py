from pathlib import Path
import sys
import warnings
from dataclasses import replace
import numpy as np
import pandas as pd
import cleverly
from cleverly.inference import _hidden as h
from cleverly.estimators import TMLE, AdaptiveIPTW
from cleverly.interventions import Rule, Static
from sklearn.linear_model import LogisticRegression
from sklearn.base import BaseEstimator, ClassifierMixin

assert Path(cleverly.__file__).resolve() == (Path("tmle/src/cleverly/__init__.py")).resolve()
warnings.filterwarnings("ignore", category=FutureWarning)
policies = [Static(0, name="never"),
            Rule(lambda w: np.asarray(w["S"], int), name="d", rule_kind="known")]

def fit(est, s, a, y, g, **extra):
    data = pd.DataFrame(dict(S=s, A=a, Y=y, **extra))
    f = est.fit(data, outcome="Y", treatment="A", covariates=["S", *extra],
                treatment_probabilities=np.column_stack([1-g, g])).single()
    return next(v for k,v in f.estimates.items() if k.startswith("ate"))



sys.path.insert(0, str(Path(__file__).resolve().parents[2]/"probes"))
import trial

class Risk(ClassifierMixin, BaseEstimator):
    def __init__(self, high=9e-9, low=1e-9):
        self.low = low
        self.high = high

    def fit(self, X, y, sample_weight=None):
        self.classes_ = np.array([0,1])
        return self

    def predict_proba(self,X):
        g = np.asarray(X).ravel()
        p = np.where(g>.2,.1,np.where(g>.0195,self.low,self.high))
        return np.column_stack([1-p,p])

def sample(seed):
    rng = np.random.default_rng(seed)
    s = np.repeat([1,1,0], [270,180,90])
    g = np.repeat([.02,.019,.25],[270,180,90])
    a = rng.binomial(1,g)
    y = rng.binomial(1,np.where(a*s,np.where(g>.0195,1e-9,9e-9),.1))
    return s,a,y,g

def check(seed, low, high):
    s,a,y,g = sample(seed)
    e = fit(AdaptiveIPTW(reduced_outcome_learner=Risk(high, low),form="one_step",g_bounds=(.015,.985),
            simultaneous=False,random_state=seed,cross_fit=True,n_folds=5,
            interventions=policies),s,a,y,g,G=g)
    draw = trial.draws.pop()
    assert e.supplies_inference
    print(e.name,e.psi,e.supplies_inference,e.variance,e.bounds)
    print(np.unique(trial.blocks(draw,1)[2][:450,1]))
    original = trial._cuts
    try:
        for method in (identity, snap, adjacent):
            trial._cuts = lambda w,m,y,p,b: h._cuts(w,m,y,method(p),b)
            t = trial.addition(draw,detail=True)
            v = replace(e,variance=e.variance+t,skew_interval=True)
            print(method.__name__,v.std_error,v.ci,np.diff(v.ci))
    finally:
        trial._cuts = original

def identity(p):
    return p

def snap(p):
    return np.where(p<1e-8,0,p)

def adjacent(p):
    # Equalize adjacent tie blocks for ordering only. Keep weight cuts untouched.
    i = np.argsort(p,kind="stable")
    x = p[i]
    tol = np.maximum(1e-10,1e-9*np.maximum(abs(x[:-1]),abs(x[1:])))
    starts = np.r_[True,np.diff(x)>tol]
    result = np.empty_like(p)
    result[i] = x[starts][np.cumsum(starts)-1]
    return result

# Selected for sparse followers among seeds 72851000 through 72855999.
seed = 72855952
s,a,y,g = sample(seed)
assert (sum(a[:270]),sum(a[270:450]),sum(a*s*y)) == (0,8,0)
check(seed,1e-9,9e-9)
lo = np.nextafter(1e-8,0)
check(seed,lo,lo)
check(seed,lo,1e-8)

# Isolate cut ordering at fixed weights, before credit.
obs = np.where(a[:450],y[:450],np.nan)
m = np.ones(450)
for x,z in [(0,1e-11),(-.2,-.1),(2e-8,3e-8),(1e-9,9e-9),(lo,1e-8)]:
    p = np.repeat([x,z],[270,180])
    for flip in (False,True):
        q,r = (1-p,1-obs) if flip else (p,obs)
        print(x,z,flip,[h._cuts(m/g[:450],m,r,f(q),.05)/540
                        for f in (identity,snap,adjacent)])
# Test B on the same fit. Change just the ordering input for treated rows.
def fold_test():
    e = fit(AdaptiveIPTW(reduced_outcome_learner=Risk(0,0),form="one_step",
            g_bounds=(.015,.985),simultaneous=False,random_state=seed,
            cross_fit=True,n_folds=5,interventions=policies),s,a,y,g,G=g)
    draw = trial.draws.pop()
    folds = np.asarray(draw[1].folds.assignment)[:450]
    base = trial.addition(draw)
    original = trial._cuts
    try:
        from itertools import permutations
        changes = []
        for order in permutations(range(5)):
            jitter = np.array(order)[folds]*2.5e-12
            def total(method):
                trial._cuts = lambda w,m,r,p,b: h._cuts(
                    w,m,r,method(jitter) if np.all(p==0) else p,b)
                return trial.addition(draw)
            assert total(adjacent) == base
            changes.append(total(identity)-base)
        print("fold test",base,max(changes))
        assert max(changes)>0
    finally:
        trial._cuts = original

fold_test()
# One treated design value, all its observed outcomes zero. The unpenalized
# logistic fit tends to zero there, with the other value fitted to a mixed cell.
constant_g = np.where(s,.019,.25)
a = np.random.default_rng(seed).binomial(1,constant_g)
assert not np.any(y[a*s==1])
split = 72856016
e = fit(AdaptiveIPTW(reduced_outcome_learner=LogisticRegression(C=np.inf),
    form="one_step",g_bounds=(.015,.985),simultaneous=False,
    random_state=split,cross_fit=True,n_folds=5,interventions=policies),
s,a,y,constant_g)
draw = trial.draws.pop()
print("separation",np.unique(trial.blocks(draw,1)[2][:450,1]))
for method in (identity,snap,adjacent,lambda p: np.zeros_like(p)):
    trial._cuts = lambda w,m,r,p,b: h._cuts(w,m,r,method(p),b)
    print(method.__name__,trial.addition(draw))
trial._cuts = h._cuts
