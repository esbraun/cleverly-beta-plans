"""Full-size B1, two core fits. Post-fit refit campaign belongs to the pilot."""
import os
import threading
import psutil
for k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS"):
    os.environ[k]="1"
os.environ["MPLBACKEND"]="Agg"

# Stop before the shared host drops to the two GiB reserve.
def monitor():
    import time
    while True:
        if psutil.virtual_memory().available < 3200 * 1024**2:
            print("Auditor stopped this probe to preserve available RAM.", flush=True)
            os._exit(77)
        time.sleep(.1)
threading.Thread(target=monitor,daemon=True).start()
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'C'))
from follow import cl, look, inspect_result
import pandas as pd
import numpy as np
from sklearn.linear_model import LogisticRegression

n,p = 200000,150
rng = np.random.default_rng(419)
pr = 1/np.arange(1,121)**.85
h = rng.choice(120,n,p=pr/pr.sum())
a = rng.binomial(1,np.where(h % 13 == 0,.04,.5))
z = rng.normal(size=n)
y = rng.binomial(1, .019+.012*a+.006*(z>0)).astype(float)
m = rng.binomial(1,.9-.1*(z>0))
y[m==0] = np.nan
cols = [f'x.{i}' for i in range(p-2)]
f = pd.DataFrame(rng.normal(size=(n,p-2)),columns=cols,index=rng.permutation(n)+50)
f = f.assign(z=z,code=pd.Categorical(rng.integers(40,size=n).astype(str)),a=a,
             y=y,w=1+(h%4)/4,h=h,m=m)
before = pd.util.hash_pandas_object(f)
model = LogisticRegression(max_iter=300)
opts = dict(outcome_learner=model, treatment_learner=model,
            missingness_learner=model, random_state=419, cross_fit=False)
s = cl.CausalStudy(f,design=cl.PointTreatment(outcome='y', treatment='a',
    adjustment=('z','code',*cols), weights='w',cluster='h',missingness='m'))
for target,truth in [(cl.ATE(reference=0),.012),(cl.RiskRatio(reference=0),.034/.022)]:
    q = look('identify',lambda:s.identify(target))
    r = look('population target '+str(truth), lambda:q.estimate(**opts))
    if r is None: continue
    look('positivity', lambda:r.diagnostics.support())
    look('report',lambda:r.to_frame())
    del r, q
print('unchanged expected True',before.equals(pd.util.hash_pandas_object(f)))
