"""X159 p10: global state after a projection fit, an EP fit, the curve, its band and plot (C7).

Checks NumPy's global RNG state, the warnings filters, matplotlib rcParams and open figures,
and threadpool limits before and after.
"""
import os, sys, warnings
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from threadpoolctl import threadpool_info
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly import CausalStudy, ConditionalContrast, PointTreatment
from cleverly.bases import Cosine, Linear, Modifiers, Sieve
from _law import make

frame, _ = make(1500, seed=2)
np.random.seed(123)
state = np.random.get_state()[1].copy()
filters = list(warnings.filters)
rc = dict(matplotlib.rcParams)
pools = [(p["internal_api"], p["num_threads"]) for p in threadpool_info()]
st = CausalStudy(frame, design=PointTreatment(outcome="Y", treatment="A", adjustment=("x1", "x2", "x3")))
mods = Modifiers(["x1"], domains={"x1": (-1, 1)})
kw = dict(outcome_learner=LinearRegression(), treatment_learner=LogisticRegression(), outcome_by_arm=True, random_state=0, q_bounds=(-8, 8))
fit = st.identify(ConditionalContrast(mods, model=Linear(["x1"]))).estimate(**kw)
fit.heterogeneity_test()
curve = fit.effect_curve(grid={"x1": [-0.5, 0.0, 0.5]}, random_state=0)
curve.summary(); curve.to_frame(); curve.predict({"x1": [0.1]}, interval=True)
ep = st.identify(ConditionalContrast(mods)).estimate("ep", sieve=Sieve(Cosine(["x1"], 6), size=3), **kw)
ep.summary()
figs_before_plot = plt.get_fignums()
curve.plot(modifier="x1"); ep.plot(modifier="x1")
print("global RNG untouched:", np.array_equal(np.random.get_state()[1], state))
print("warnings filters untouched:", list(warnings.filters) == filters)
print("rcParams changed:", {k for k in rc if str(matplotlib.rcParams.get(k)) != str(rc[k])} or "none")
print("thread pools:", pools == [(p["internal_api"], p["num_threads"]) for p in threadpool_info()])
print("open figures before plot:", figs_before_plot, "after two plots:", plt.get_fignums())
