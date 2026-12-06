"""Label honesty around 40 clusters, in sample, with an unmarked (adaptive-reading) learner."""
import warnings; warnings.simplefilter("ignore")
import numpy as np
from sklearn.linear_model import LogisticRegression
from cleverly import ATE, CausalStudy, PointTreatment
from cleverly.datasets import make_binary_outcome
LR = lambda: LogisticRegression(max_iter=1000)
f, _ = make_binary_outcome(n=1200, seed=9)
for J, cf, w in ((39, False, False), (40, False, False), (9, False, False), (39, True, False), (10, False, True), (2000, False, False)):
    d = f.copy(); d["cl"] = np.arange(len(d)) % J; d["w"] = 1.0
    st = CausalStudy(d, design=PointTreatment(outcome="Y", treatment="A", adjustment=("W1", "W2", "W3"), cluster="cl", weights="w" if w else None))
    r = st.estimate(ATE(), outcome_learner=LR(), treatment_learner=LR(), cross_fit=cf, random_state=0)
    s = r["ate"].support
    print(f"J={J} cf={cf} weights={w}: {s.label} row={s.row} reason={s.reason} limits={[l[:200] for l in s.limits]}\n")
