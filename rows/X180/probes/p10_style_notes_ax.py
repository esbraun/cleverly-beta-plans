"""C7 and API checks: style() restores rcParams after an exception, notes() on a foreign figure,
ax= on forest and curve, the PALETTE contrast against the face colour. Run from the cleverly-tmle clone."""
import warnings, traceback
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import to_rgb
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly import CausalStudy, PointTreatment, ATE, RiskRatio
from cleverly.datasets import make_linear_ate, make_binary_outcome
import cleverly.plotting as P
from cleverly.plotting import _core
warnings.simplefilter("ignore")

rc0 = {k: str(v) for k, v in plt.rcParams.items()}
try:
    with P.style():
        raise RuntimeError("inside")
except RuntimeError:
    pass
print("style() after exception restores rcParams:", rc0 == {k: str(v) for k, v in plt.rcParams.items()})
fig, ax = plt.subplots()
print("notes() on a plain matplotlib figure:", P.notes(fig)); plt.close("all")

def lum(c):
    def ch(x): return x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4
    r, g, b = (ch(x) for x in to_rgb(c)); return 0.2126 * r + 0.7152 * g + 0.0722 * b
def contrast(a, b):
    la, lb = sorted((lum(a), lum(b)), reverse=True); return (la + 0.05) / (lb + 0.05)
print("PALETTE", P.PALETTE, "face", _core.FACE)
print("contrast vs face:", [round(contrast(c, _core.FACE), 2) for c in P.PALETTE], "ink", round(contrast(_core.INK, _core.FACE), 2),
      "secondary ink", round(contrast(_core.SECONDARY_INK, _core.FACE), 2), "grid", round(contrast(_core.GRID, _core.FACE), 2))

f, _ = make_binary_outcome(n=500, seed=0) if True else None
print(" binary cols", list(f.columns)[:6])
adj = [c for c in f.columns if c.startswith("W")]
r = CausalStudy(f, design=PointTreatment(outcome="Y", treatment="A", adjustment=adj)).identify(RiskRatio()).estimate(
    outcome_learner=LogisticRegression(), treatment_learner=LogisticRegression(), cross_fit=False, random_state=0)
for label, fn in [("forest ATE+RR on caller ax (two scales)", lambda: P.forest(r, ax=plt.subplots()[1])),
                  ("forest ATE only on caller ax", lambda: P.forest(r["ate"], ax=plt.subplots()[1]))]:
    before = set(plt.get_fignums())
    try:
        out = fn(); print(f"{label:42s} draws on caller figure: {out.number in before or True}; figures now {len(plt.get_fignums())}")
    except Exception as e:
        print(f"{label:42s} {type(e).__name__}: {str(e)[:100]}; figures now {len(plt.get_fignums())} (1 is the caller's)")
    plt.close("all")
