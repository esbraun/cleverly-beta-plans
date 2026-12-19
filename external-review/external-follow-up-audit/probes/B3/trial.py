"""Trial effect 0.75. External controls differ only by a constant."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'C'))
from follow import cl, look, inspect_result
import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression, LogisticRegression

rng = np.random.default_rng(19)
n = 2200
t = np.arange(n) < 200
a = rng.binomial(1, .5, n) * t
w = rng.normal(size=(n, 3))
y = w[:, 0] - .25*w[:, 1] + .75*a + .5*(1-t) + rng.normal(size=n)
frame = pd.DataFrame(w, columns=['risk', 'age', 'visits'], index=rng.permutation(n)+2200)
frame = frame.assign(score=y, program=a, trial=t.astype(int))
before = frame.copy()
design = dict(outcome='score', treatment='program', adjustment=('risk','age','visits'))
models = cl.ModelSpec(outcome_learner=LinearRegression(),
                      treatment_learner=LogisticRegression(max_iter=1000))
s = cl.CausalStudy(frame, design=cl.TrialWithExternalData(**design, source='trial'))
m = cl.AdaptiveTMLEMethod(models=models, runtime=cl.Runtime(random_state=19))
trial = cl.CausalStudy(frame[t], design=cl.PointTreatment(**design))
alone = trial.identify(cl.ATE()).estimate(method=cl.TMLEMethod(
    models=models, cross_fitting=cl.CrossFitting(enabled=False), runtime=cl.Runtime(random_state=19)))
print('Trial only, target 0.75', alone.estimate, flush=True)
r = look('adaptive, target 0.75 experimental', lambda: s.identify(
    cl.TrialATE(population='trial')).estimate(method=m))
inspect_result(r, 'overlap')
print('unchanged expected True', before.equals(frame))
