"""X159 p08: the simultaneous band's critical value against the Gaussian max-t quantile (C2, T5).

For a projection fit the curve at grid points is Phi beta; its joint law is N(Phi beta, Phi S Phi').
The 95% max-|t| quantile is computed by 2e6 Gaussian draws from the fit's own covariance() and
compared with the band's multiplier critical value (Rademacher and normal, 20,000 draws).
Also: a grid of one point (c = 1.96), duplicated grid points, and the band against the
pointwise intervals of predict(interval=True).
"""
import os, sys, warnings
import numpy as np
warnings.simplefilter("ignore")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly import CausalStudy, ConditionalContrast, PointTreatment
from cleverly.bases import Cosine, Linear, Modifiers
from _law import make

frame, _ = make(3000, seed=11, curve=0.5)
st = CausalStudy(frame, design=PointTreatment(outcome="Y", treatment="A", adjustment=("x1", "x2", "x3")))
mods = Modifiers(["x1"], domains={"x1": (-1, 1)})
fit = st.identify(ConditionalContrast(mods, model=Cosine(["x1"], 3))).estimate(
    outcome_learner=LinearRegression(), treatment_learner=LogisticRegression(), outcome_by_arm=True,
    random_state=0, q_bounds=(-8, 8))
names = list(fit.to_frame()["estimand"])
S = np.asarray(fit.covariance(names))
grid = {"x1": np.linspace(-0.9, 0.9, 7)}
curve = fit.effect_curve(grid=grid, random_state=0)
Phi = curve.model.design(grid)
C = Phi @ S @ Phi.T
sd = np.sqrt(np.diag(C))
rng = np.random.default_rng(0)
Z = rng.multivariate_normal(np.zeros(len(sd)), C, size=2_000_000) / sd
exact = float(np.quantile(np.abs(Z).max(axis=1), 0.95))
print(f"Gaussian max-t 0.95 quantile: {exact:.4f}")
for kind in ("rademacher", "normal", "mammen"):
    b = curve.model.band(grid, n_replicates=20000, kind=kind, random_state=1)
    print(f"band {kind:10s} 20,000 draws: c = {b.critical_value:.4f} (diff {b.critical_value - exact:+.4f})")
b = curve.band
print(f"default band: c = {b.critical_value:.4f}, n = {b.n_replicates}, kind = {b.kind}, support = {getattr(b.support, 'status', b.support)}")
pw = curve.predict(grid, interval=True)
half_pw = (pw["ci_upper"] - pw["ci_lower"]).to_numpy() / 2
half_b = (b.upper - b.lower) / 2
print("band wider than pointwise at every grid point:", bool(np.all(half_b > half_pw)))
print("band centre equals predict:", np.allclose(b.estimate, pw["estimate"].to_numpy()))
one = fit.effect_curve(grid={"x1": [0.2]}, random_state=0).band
print(f"one grid point: c = {one.critical_value:.4f}")
dup = fit.effect_curve(grid={"x1": [0.2, 0.2, 0.2]}, random_state=0).band
print(f"three copies of one point: c = {dup.critical_value:.4f}")
