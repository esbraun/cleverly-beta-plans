"""Stop rule: the time of the copy against each refit inside a real refutation loop.

Run on a checkout with the prototype applied. For each setting it runs the refutation loop,
times every settings copy and every refit around it, and prints the medians over all refits.
"""
import statistics as st, sys, time, warnings
warnings.simplefilter("ignore")
import numpy as np
from sklearn.linear_model import LinearRegression, LogisticRegression, Ridge
import cleverly.learners._settled as S
from cleverly import ATE, CausalStudy, PointTreatment
from cleverly.datasets import make_linear_ate
from cleverly.estimators import TMLE
from cleverly.validation import refute

copies, fits, depth = [], [], [0]
settled = S.settled
def timed(*a, **k):
    t = time.perf_counter(); out = settled(*a, **k); copies.append(time.perf_counter() - t); return out
S.settled = timed
refit = TMLE.refit
def timed_refit(self, *a, **k):
    t = time.perf_counter(); out = refit(self, *a, **k); fits.append(time.perf_counter() - t); return out
TMLE.refit = timed_refit
W = ["W1", "W2", "W3", "W4"]
def result(n, learners, cross_fit):
    f, _ = make_linear_ate(n=n, seed=3)
    s = CausalStudy(f, design=PointTreatment(outcome="Y", treatment="A", adjustment=tuple(W)))
    kw = {} if learners is None else dict(outcome_learner=learners[0], treatment_learner=learners[1])
    return s.identify(ATE()).estimate(cross_fit=cross_fit, q_bounds=(-40.0, 40.0), random_state=0, simultaneous=False, **kw)
P = (Ridge(), LogisticRegression())
quick = [(200, "ridge+logit", P, False), (600, "ridge+logit", P, False), (600, "ols+logit", (LinearRegression(), LogisticRegression()), False),
         (600, "ridge+logit", P, True), (5000, "ridge+logit", P, False), (50000, "ridge+logit", P, False)]
if "default" in sys.argv: quick = [(600, "default library", None, False), (600, "default library", None, True)]
for n, name, learners, cf in quick:
    r = result(n, learners, cf)
    for test in ("placebo", "random_common_cause", "subset"):
        reps = 3 if learners is None else 40 if n < 5000 else 10
        shares = []
        for batch in range(1 if learners is None else 5):
            copies.clear(); fits.clear()
            t = time.perf_counter()
            refute(r, estimand="ate", tests=(test,), n_replicates=reps, random_state=batch)
            wall = time.perf_counter() - t
            shares.append((100 * st.median(copies) / (st.median(fits) - st.median(copies)), st.median(copies) * 1e3, st.median(fits) * 1e3, 100 * sum(copies) / wall, len(fits)))
        lo, mid, hi = (sorted(s[0] for s in shares)[i] for i in (0, len(shares) // 2, -1))
        c, f, w, k = (st.median(s[i] for s in shares) for i in (1, 2, 3, 4))
        print(f"n={n:6d} {name:16s} cross_fit={cf!s:5} {test:20s} refits {k:3.0f} copy {c:.3f} ms refit {f:9.2f} ms  copy/refit {mid:.2f}% [{lo:.2f}, {hi:.2f}]  of the loop's wall time {w:.2f}%", flush=True)
