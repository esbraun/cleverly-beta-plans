"""X181 p09: targeting() views on a curve with compare=: labels, notes, score handling."""
import warnings; warnings.simplefilter("ignore")
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
import numpy as np, pandas as pd
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly import CausalStudy, ConditionalContrast, PointTreatment
from cleverly.bases import Modifiers
from cleverly.plotting import targeting, notes
rng = np.random.default_rng(0); n = 1500
w1, w2 = rng.uniform(-1, 1, n), rng.uniform(-1, 1, n)
a = rng.binomial(1, 0.5, n); y = w2 + a * (1 + w1) + rng.normal(0, 0.5, n)
frame = pd.DataFrame({"Y": y, "A": a, "W1": w1, "W2": w2, "S": w1, "R": rng.normal(size=n)})
eff = CausalStudy(frame, design=PointTreatment(outcome="Y", treatment="A", adjustment=("W1", "W2"))).identify(ConditionalContrast(Modifiers(["W1"])))
c = eff.targeting_curve("S", computed_from=["W1"], score_kind="external", compare="R", compare_computed_from=[], n_half_samples=200, random_state=0,
    outcome_learner=LinearRegression(), treatment_learner=LogisticRegression(), outcome_by_arm=True, q_bounds=(-5.0, 6.0))
print(c.to_frame().head(12).to_string())
for kw in [dict(view="toc"), dict(view="gain"), dict(view="difference"), dict(view="toc", score="R"), dict(view="difference", score="R"), dict(view="gain", score="R")]:
    plt.close("all")
    try:
        f = targeting(c, **kw); ax = f.axes[0]
        print(kw, "| ylabel:", ax.get_ylabel()); print("   notes:", notes(f))
    except Exception as ex:
        print(kw, type(ex).__name__, ex)
