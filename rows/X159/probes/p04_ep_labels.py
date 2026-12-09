"""X159 p04: EP support labels against the outcome type each EP study measured (C5).

ep-cate measured model=None at a schedule on continuous outcomes only (normal noise);
its fixed-size cell measured model=Linear on conditional-projection's binary-outcome law;
ep-crr measured the log-ratio schedule on binary outcomes only. The projection TMLE's
labels key the outcome type ("differs in the outcome type"); this checks the EP label.
"""
import os, sys, warnings
import numpy as np
warnings.simplefilter("ignore")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly import CausalStudy, ConditionalContrast, PointTreatment
from cleverly.bases import Cosine, Linear, Modifiers, Sieve
from _law import make

mods = Modifiers(["x1"], domains={"x1": (-1, 1)})
sched = Sieve(Cosine(["x1"], 6), size=lambda n: 3 + int(np.log2(n / 1000)))
def run(frame, binary, ce, **extra):
    st = CausalStudy(frame, design=PointTreatment(outcome="Y", treatment="A", adjustment=("x1", "x2", "x3")))
    kw = dict(outcome_learner=LogisticRegression(max_iter=1000) if binary else LinearRegression(),
              treatment_learner=LogisticRegression(max_iter=1000), outcome_by_arm=True, random_state=0, **extra)
    if not binary and "q_bounds" not in kw:
        kw["q_bounds"] = (-8, 8)
    r = st.identify(ce).estimate("ep", **kw)
    return r.status
fc, _ = make(2000, seed=1)
fb, _ = make(2000, seed=2, binary=True)
fpos = fc.copy(); fpos["Y"] = np.clip(fpos["Y"] + 6, 0, 16)
rows = [
  ("difference, schedule, model=None", "binary (never measured)", run(fb, True, ConditionalContrast(mods), sieve=sched)),
  ("difference, schedule, model=None", "continuous (measured)", run(fc, False, ConditionalContrast(mods), sieve=sched)),
  ("difference, fixed, model=Linear", "binary (measured)", run(fb, True, ConditionalContrast(mods, model=Linear(["x1"])))),
  ("difference, fixed, model=Linear", "continuous (never measured)", run(fc, False, ConditionalContrast(mods, model=Linear(["x1"])))),
  ("log_ratio, schedule, model=None", "binary (measured)", run(fb, True, ConditionalContrast(mods, scale="log_ratio"), sieve=sched)),
  ("log_ratio, schedule, model=None", "nonnegative continuous (never measured)", run(fpos, False, ConditionalContrast(mods, scale="log_ratio"), sieve=sched, q_bounds=(0, 16))),
]
for comp, outcome, status in rows:
    print(f"| {comp} | {outcome} | {status} |")
