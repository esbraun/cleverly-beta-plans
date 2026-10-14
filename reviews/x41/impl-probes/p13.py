import sys
sys.path.insert(0, "/tmp/claude-0/-home-claude/44609520-f6c1-558c-92f0-35550266fee3/scratchpad/x41")
from probe_common import *
frame = draw3(300, 5)
for lr in (GLM(family="binomial"), GLM(family="gaussian")):
    for variant in ("hajek",):
        try:
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                r = SequentialIPW(regimens3("static"), treatment_learner=lr, simultaneous=False).fit(frame, **COLS3)
            print(lr, "FIT", r.psi("ey_regimen[bc]"), r.inference_status)
        except Exception as e:
            print(lr, type(e).__name__, str(e)[:200])
import numpy as np
m = GLM(family="binomial").fit(np.random.default_rng(0).normal(size=(30,1)), np.arange(30) % 3)
print(m.classes_, m.predict_proba(np.zeros((2,1))))
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    r = SequentialIPW(regimens3("static"), treatment_learner=GLM(family="binomial"), simultaneous=False).fit(frame, **COLS3)
    r2 = SequentialIPW(regimens3("static"), simultaneous=False).fit(frame, **COLS3)
for res in (r, r2):
    to = res.mechanism.treatment_observed[0]
    print(to[:3], to.sum(1)[:3], res.psi("ey_regimen[bc]"), res.psi("ey_regimen[aa]"))
