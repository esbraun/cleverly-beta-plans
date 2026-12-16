"""X142 part 3 pilot: what is live at the traced peak of X136's binned-density point shift fit.

usage: python peak_binned.py <n> <p> [bins] [ratio]
X136 B4's cell (fitted_probe.py fixed): continuous A = W0 + noise, binary Y, policies
Shift(1.0, cap=median) and Shift(0.0), 3 folds, LogisticRegression(max_iter=200) for both
learners, n_jobs=1.  A profile hook snapshots tracemalloc each time the traced memory passes
its last high by 5% (on Python returns, so a peak inside a C call reads at its caller's
return).  Prints the largest allocations at the peak, with their cleverly frames, in designs
(one design = n p 8 bytes, as X136 counted).
"""
import sys, time, tracemalloc, warnings
warnings.simplefilter("ignore")
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
from cleverly.estimators import TMLE
from cleverly.interventions import Shift

n, p = int(sys.argv[1]), int(sys.argv[2])
bins = int(sys.argv[3]) if len(sys.argv) > 3 else 10
ratio = sys.argv[4] if len(sys.argv) > 4 else None
rng = np.random.default_rng(0)
W = rng.normal(size=(n, p)); A = W[:, 0] + rng.normal(size=n)
Y = (rng.random(n) < 1 / (1 + np.exp(-(0.3 * A + W[:, 1])))).astype(float)
frame = pd.DataFrame(W, columns=[f"W{j}" for j in range(p)]); frame["A"] = A; frame["Y"] = Y
D = W.nbytes
extra = {} if ratio is None else {"ratio": ratio}
eng = TMLE(outcome_learner=LogisticRegression(max_iter=200), treatment_learner=LogisticRegression(max_iter=200),
           policies=[Shift(1.0, cap=float(np.median(A))), Shift(0.0, cap=None)], **({} if ratio == "classifier" or bins == 0 else {"density_bins": bins}),
           n_folds=3, random_state=0, simultaneous=False, **extra)
state = {"best": 0, "snap": None, "where": None}
def hook(f, event, arg):
    if event != "return":
        return
    cur = tracemalloc.get_traced_memory()[0]
    if cur > state["best"] * 1.05 and cur - base > 0.5 * D:
        state["best"] = cur
        state["snap"] = tracemalloc.take_snapshot()
        state["where"] = f"{f.f_code.co_filename}:{f.f_lineno} {f.f_code.co_name}"
tracemalloc.start(30); base = tracemalloc.get_traced_memory()[0]; start = tracemalloc.take_snapshot()
t = time.time(); sys.setprofile(hook)
eng.fit(frame, outcome="Y", treatment="A", covariates=[f"W{j}" for j in range(p)], treatment_kind="continuous")
sys.setprofile(None)
peak = tracemalloc.get_traced_memory()[1]
print(f"n={n} p={p} bins={bins} ratio={ratio}: true traced peak {(peak - base) / D:.2f} designs; hook peak {(state['best'] - base) / D:.2f} at the return of {state['where']}; {time.time() - t:.0f} s")
for st in state["snap"].compare_to(start, "traceback")[:8]:
    if st.size_diff < 0.1 * D: break
    print(f"{st.size_diff / D:.2f} designs")
    for line in st.traceback.format():
        if ("cleverly/" in line or "sklearn/" in line) and "File" in line: print("   ", line.strip())
