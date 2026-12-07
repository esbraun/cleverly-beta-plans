"""C6/T13 scale for curve: a conditional effect curve at n = 100,000 (rug drawn per row), and a
continuous-time survival fit with many target times. Times the plot and an SVG save, and the RSS
added by the plot. Run from the cleverly-tmle clone."""
import time, io, warnings, resource
import numpy as np, pandas as pd, psutil
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.linear_model import LogisticRegression
from cleverly import CausalStudy, PointTreatment, ConditionalContrast
from cleverly.bases import Linear, Modifiers
import cleverly.plotting as P
warnings.simplefilter("ignore")
proc = psutil.Process()
def measure(label, fn):
    rss0 = proc.memory_info().rss; t = time.perf_counter(); fig = fn(); td = time.perf_counter() - t
    buf = io.BytesIO(); t = time.perf_counter(); fig.savefig(buf, format="svg"); ts = time.perf_counter() - t
    print(f"{label:45s} draw {td:.2f}s svg {ts:.2f}s {len(buf.getvalue())/1e6:.1f} MB rss+{(proc.memory_info().rss-rss0)/1e6:.0f} MB notes={[n[:70] for n in P.notes(fig) if 'ug' in n]}")
    plt.close("all")
rng = np.random.default_rng(0); n = 100_000
w, z = rng.uniform(-1, 1, n), rng.uniform(-1, 1, n); a = rng.binomial(1, 0.5, n)
y = rng.binomial(1, 0.3 + 0.2 * a * (w > 0) + 0.05 * z)
frame = pd.DataFrame({"Y": y, "A": a, "W": w, "Z": z})
q = ConditionalContrast(Modifiers(["W"], domains={"W": (-1, 1)}), model=Linear(["W"]))
t = time.perf_counter()
fit = CausalStudy(frame, design=PointTreatment(outcome="Y", treatment="A", adjustment=("W", "Z"))).identify(q).estimate(
    outcome_learner=LogisticRegression(), treatment_learner=LogisticRegression(), cross_fit=False, random_state=0)
ec = fit.effect_curve(); print(f"fit {time.perf_counter()-t:.1f}s")
measure("effect curve n=100k default rug", lambda: P.curve(ec))
measure("effect curve n=100k max_rug_points=500", lambda: P.curve(ec, max_rug_points=500))
measure("effect curve .plot()", lambda: ec.plot())
print("max RSS MB", resource.getrusage(resource.RUSAGE_SELF).ru_maxrss // 1024)
