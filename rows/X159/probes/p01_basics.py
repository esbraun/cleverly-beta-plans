"""X159 p01: default projection fit, EP, heterogeneity test, curve surface on one law."""
import sys, warnings, tempfile, os
import numpy as np
from sklearn.linear_model import LinearRegression, LogisticRegression
import cleverly
from cleverly import CausalStudy, ConditionalContrast, PointTreatment
from cleverly.bases import Linear, Modifiers, Cosine, Sieve
sys.path.insert(0, os.path.dirname(__file__))
from _law import make, blp

frame, tr = make(4000, seed=1)
study = CausalStudy(frame, design=PointTreatment(outcome="Y", treatment="A", adjustment=("x1", "x2", "x3")))
mods = Modifiers(["x1"], domains={"x1": (-1, 1)})
eff = study.identify(ConditionalContrast(mods, model=Linear(["x1"])))
kw = dict(outcome_learner=LinearRegression(), treatment_learner=LogisticRegression(), outcome_by_arm=True, random_state=0, q_bounds=(-8, 8))
fit = eff.estimate(**kw)
print(fit.to_frame())
print("truth blp", blp(frame.x1, tr["tau"], [np.ones(len(frame)), frame.x1]))
print(fit.summary())
ht = fit.heterogeneity_test(); print(ht)
curve = fit.effect_curve(grid={"x1": [-0.5, 0, 0.5]}, random_state=0)
print(curve.predict({"x1": [-0.5, 0.0, 0.5]}, interval=True))
print(curve.summary())
print(curve.to_frame().head())
print("outside_share", curve.outside_share, "pred col", curve.prediction_column)
d = tempfile.mkdtemp(); p = os.path.join(d, "c.pkl"); curve.save(p); c2 = cleverly.load(p)
print("roundtrip equal", np.allclose(c2.predict({"x1": [0.3]}, interval=True).to_numpy(dtype=float) if hasattr(c2.predict({"x1":[0.3]}), "to_numpy") else 0, curve.predict({"x1": [0.3]}, interval=True).to_numpy(dtype=float)))
fig = curve.plot(modifier="x1")
import matplotlib.pyplot as plt
print("open figs after plot", plt.get_fignums())
# EP
eff2 = study.identify(ConditionalContrast(mods))
ep = eff2.estimate("ep", sieve=Sieve(Cosine(["x1"], 6), size=lambda n: 3 if n < 2000 else 5), **kw)
print(ep.summary())
print(ep.predict({"x1": [-0.5, 0.0, 0.5]}))
try:
    ep.predict({"x1": [0.0]}, interval=True)
except Exception as e:
    print("EP interval refusal:", type(e).__name__, str(e)[:200])
