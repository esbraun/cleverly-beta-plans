"""Small deterministic regression probes. Run with the pinned editable environment and -B."""
import os
import subprocess
import sys
import warnings
from pathlib import Path
for key in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS", "NUMEXPR_NUM_THREADS",
            "LOKY_MAX_CPU_COUNT", "PYTHONDONTWRITEBYTECODE"):
    os.environ[key] = "1"
import psutil
src = Path(sys.argv[1]).resolve()
assert subprocess.check_output(["git", "-C", str(src), "rev-parse", "HEAD"], text=True).strip() == "e42b72ba6b8aea7dde178f4c02ab8eb85654a62e"
assert psutil.virtual_memory().available > 3 * 2**30
sys.path.insert(0, str(src))
sys.path.insert(0, str(src / "src"))
import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression as Lin, LogisticRegression as Log
import cleverly as cv
assert src in Path(cv.__file__).resolve().parents
np.random.seed(19)

def check(name, expected, f, *args):
    assert psutil.virtual_memory().available > 2600 * 2**20
    with warnings.catch_warnings(record=True) as ws:
        warnings.simplefilter("always")
        try:
            actual = f(*args)
        except Exception as exc:
            actual = type(exc).__name__ + " " + str(exc).replace("\n", " ")[:360]
    print(name, *args, "| expect", expected, "| observed", actual,
          "| warnings", sorted(set(w.category.__name__ for w in ws)), flush=True)

from sklearn.ensemble import HistGradientBoostingClassifier, HistGradientBoostingRegressor
from cleverly.longitudinal import StructuralNestedMean
from cleverly.estimators import TMLE

def blip(offset, exceptions, shape):
    rng = np.random.default_rng(0)
    n = 4000
    w = rng.normal(size=n)
    a = rng.binomial(1, 1/(1+np.exp(-w)))
    l = w+a+rng.normal(size=n)
    group = a if shape == "prior" else (w>0).astype(int)
    t = rng.binomial(1, 1/(1+np.exp(-.5*l)))
    t[group==1] = 1
    t[np.flatnonzero(group)[:exceptions]] = 0
    y = w+l+a+(.5+.7*group)*t+rng.normal(size=n)
    df = pd.DataFrame(dict(W=w,A1=a,L2=l,A2=t,Y=y,Z=group+offset))
    key = "A1" if shape == "prior" else "Z"
    sn = StructuralNestedMean({"a":1,"n":0}, reference="n", blip_features={1:[],2:[key]},
              outcome_learner=HistGradientBoostingRegressor(max_iter=100,random_state=0),
              treatment_learner=HistGradientBoostingClassifier(max_iter=100,random_state=0),
              n_folds=5, random_state=0)
    r = sn.fit(df,outcome="Y",treatment=["A1","A2"],baseline=["W"] if shape=="prior" else ["W","Z"],
               time_varying=[[],["L2"]],family="gaussian")
    row = r.estimates["blip[A2:1:"+key+"]"]
    return float(row.psi), float(row.std_error), row.support.label, str(row.support.reason)[:210]

for k in (0,3,200):
    for offset,shape in ((0,"prior"),(0,"baseline"),(1,"baseline")):
        check("X165-F1/F10","fit" if k==200 else "refuse for missing/weak cell",blip,offset,k,shape)
