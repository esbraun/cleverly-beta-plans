"""X164 q05b: does LTMLE/SDR warn about cumulative truncation on the A1 law (n=32k, 12 seeds)?

Result (2026-12-09, tmle 828bb2c7): the >5% truncation warning fired in 10 of 12 fits for each
estimator, on regimen never at t=5 (SDR seed 220000: 6.8% of scored rows clipped)."""
import sys, warnings, collections
sys.path.insert(0, __import__("os").path.dirname(__file__))
import _law5
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly import Repeated
from cleverly.longitudinal import LTMLE, SDR
cnt = collections.Counter()
for seed in range(220000, 220012):
    frame = _law5.draw(32000, seed)
    for est in (LTMLE, SDR):
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always")
            r = est({"always": 1, "never": 0}, reference="never", n_folds=1,
                    outcome_learner=LogisticRegression(max_iter=1000), pseudo_learner=LinearRegression(),
                    treatment_learner=LogisticRegression(max_iter=1000), censoring_learner=LogisticRegression(max_iter=1000),
                    random_state=seed, simultaneous=False).fit(frame, outcome=Repeated([f"Y{t}" for t in range(1, 6)]), **_law5.roles())
        msgs = [str(w.message) for w in caught if "truncation" in str(w.message).lower()]
        cnt[(est.__name__, bool(msgs))] += 1
        if msgs and seed == 220000: print(est.__name__, msgs[0][:300])
        if seed == 220000:
            for lab, f in r.fits.items() if hasattr(r, "fits") else []:
                print(est.__name__, lab, r._max_truncated(f))
print(cnt)
