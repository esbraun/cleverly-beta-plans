"""H1 nonpoint scale. One fresh process per family, n, p and learner."""
import os
for k in ("OMP_NUM_THREADS","MKL_NUM_THREADS","OPENBLAS_NUM_THREADS","BLIS_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[k] = "1"
import gc, json, sys, threading, time
import psutil
import numpy as np
import pandas as pd
import cleverly as cl
from cleverly.bases import Linear, Modifiers
from cleverly.interventions import Shift, Incremental
from scipy.special import expit
from sklearn.base import BaseEstimator, ClassifierMixin, RegressorMixin
from sklearn.linear_model import LinearRegression, LogisticRegression

family, n, p, level = sys.argv[1:5]
n,p = int(n),int(p)
assert level in ("L0","L1")
seed = 7319
if level == "L1":
    from catboost import CatBoostClassifier, CatBoostRegressor
    cat = dict(iterations=500, depth=6, thread_count=1, random_seed=seed,
               allow_writing_files=False, verbose=False)

def check_memory():
    if psutil.virtual_memory().available < 2*2**30 + max(600*2**20, 10*n*p*8):
        raise SystemExit("Insufficient free memory for this cell")

def meter(fn):
    def measured(*args, **kwargs):
        global learn
        t = time.perf_counter()
        try:
            return fn(*args, **kwargs)
        finally:
            learn += time.perf_counter()-t
    return measured

def design(x):
    return np.asarray(x)[:,:5] if level=="L0" else x

class G(ClassifierMixin, BaseEstimator):
    @meter
    def fit(self,x,y,sample_weight=None):
        model = LogisticRegression(max_iter=500) if level=="L0" else CatBoostClassifier(**cat)
        self.model = model.fit(design(x), y, sample_weight=sample_weight)
        self.classes_ = self.model.classes_
        counts.append(("G", *x.shape))
        return self
    @meter
    def predict_proba(self,x):
        return self.model.predict_proba(design(x), **({"thread_count":1} if level=="L1" else {}))

class Q(RegressorMixin, BaseEstimator):
    @meter
    def fit(self,x,y,sample_weight=None):
        model = LinearRegression() if level=="L0" else CatBoostRegressor(**cat)
        self.model = model.fit(design(x), y, sample_weight=sample_weight)
        counts.append(("Q", *x.shape))
        return self
    @meter
    def predict(self,x):
        return self.model.predict(design(x), **({"thread_count":1} if level=="L1" else {}))

check_memory()
rng = np.random.default_rng(seed)
cols = tuple(f"x{i}" for i in range(p))
data = pd.DataFrame(rng.uniform(-1,1,(n,p)), columns=cols)
a = rng.uniform(0,5,n) if family=="shift" else rng.binomial(1,expit(.4*data.x0))
data["a"] = a
spec = dict(outcome="y", treatment="a", adjustment=cols)
opts = dict(n_jobs=1, n_folds=2, outcome_learner=G(), treatment_learner=G(), random_state=seed)
z = rng.binomial(1,expit(-.4+a+.5*data.x0))
m = .5*a+.6*z+.3*data.x0+rng.normal(size=n)
data["y"] = rng.binomial(1,expit(-.8+.5*a+.4*z+.5*m+.3*data.x1))
if family in ("med","imed"):
    data["z"], data["m"] = z, m
    spec.update(intermediate_confounder="z", mediators=("m",))
    opts.update(intermediate_learner=G(), pseudo_learner=Q())
    target = (cl.InterventionalMediation() if family=="med" else
              cl.IncrementalMediation([Incremental(.5),Incremental(2.)]))
    cls = cl.MediatedTreatment
else:
    cls = cl.PointTreatment
    if family=="cond":
        opts["outcome_by_arm"] = True
        target = cl.ConditionalContrast(Modifiers(["x0"], domains={"x0":(-1,1)}),model=Linear(["x0"]))
    elif family=="shift":
        spec["treatment_kind"] = "continuous"
        target = cl.ModifiedTreatmentPolicyEffect((Shift(0.,cap=None),Shift(.25,cap=4.),Shift(.5,cap=4.)))
    elif family=="tilt":
        target = cl.IncrementalEffect(tuple(Incremental(d) for d in (1.,2.,.5)))
    else:
        raise ValueError(family)

def study():
    return cl.CausalStudy(data,design=cls(**spec))

def rss():
    total = 0
    for proc in [parent] + parent.children(recursive=True):
        try:
            total += proc.memory_info().rss
        except psutil.NoSuchProcess:
            pass
    return total

def track():
    while not done.wait(.01):
        samples.append(rss())

def agrees(plan,actual):
    return plan.min_fits <= actual <= plan.total_fits and (not plan.exact or actual==plan.total_fits)

parent = psutil.Process()
for i in range(4):
    check_memory()
    gc.collect()
    counts, learn = [], 0.
    t = time.perf_counter()
    plan = study().planned_fits(target,**opts)
    planning = time.perf_counter()-t
    assert not counts
    assert not agrees(plan,plan.total_fits+1)
    samples = [rss()]
    done = threading.Event()
    sampler = threading.Thread(target=track,daemon=True)
    sampler.start()
    t = time.perf_counter()
    try:
        result = study().estimate(target,**opts)
        wall = time.perf_counter()-t
    finally:
        done.set()
        sampler.join()
    samples.append(rss())
    print(json.dumps(dict(family=family,n=n,p=p,level=level,i=i,plan_s=planning,
          expected=[plan.min_fits,plan.total_fits],exact=plan.exact,actual=len(counts),
          agrees=agrees(plan,len(counts)),wall=wall,learner=learn,overhead=wall-learn,
          base=samples[0],peak=max(samples),samples=len(samples),fits=counts)),flush=True)
    del result, plan
