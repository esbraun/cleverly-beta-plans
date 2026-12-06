import sys, time, resource, os, numpy as np, pandas as pd, warnings
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly import ATE, CausalStudy, PointTreatment
n, p = int(sys.argv[1]), int(sys.argv[2]); out = sys.argv[3]
rng = np.random.default_rng(0)
X = rng.normal(size=(n, p)).astype(float)
a = rng.binomial(1, 1/(1+np.exp(-0.5*X[:,0])))
y = X[:,0] + a + rng.normal(size=n)
frame = pd.DataFrame(X, columns=[f"x{i}" for i in range(p)]); frame["A"]=a; frame["Y"]=y
print("frame MB", frame.memory_usage().sum()/1e6)
study = CausalStudy(frame, design=PointTreatment(outcome="Y", treatment="A", adjustment=tuple(frame.columns[:p])))
t=time.time()
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    r = study.identify(ATE()).estimate(outcome_learner=LinearRegression(), treatment_learner=LogisticRegression(max_iter=200), q_bounds=(-20,20), random_state=0)
print("fit s", round(time.time()-t,1), "rss MB", resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1e3)
t=time.time(); r.save(out); print("save s", round(time.time()-t,1), "file MB", os.path.getsize(out)/1e6)
import pickle, cloudpickle
# what holds the bytes
import io
for attr in ["data", "_study", "study", "nuisance", "nuisances"]:
    v = getattr(r, attr, None)
    if v is not None:
        try: print(attr, type(v).__name__, len(cloudpickle.dumps(v))/1e6, "MB")
        except Exception as e: print(attr, "err", e)
