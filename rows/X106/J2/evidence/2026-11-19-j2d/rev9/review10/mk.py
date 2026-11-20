"""Is history_width(T, include_current=True) the widest design? Markov order and uneven blocks."""
import numpy as np, pandas as pd
from cleverly.longitudinal import LongitudinalData
rng = np.random.default_rng(0); n = 500; T = 4
d = {"W1": rng.normal(size=n)}
order = ["W1"]; tv = []
for t in range(1, T + 1):
    names = [f"L{t}_{k}" for k in range(20 if t == 1 else 1)]
    for c in names: d[c] = rng.normal(size=n)
    d[f"A{t}"] = (rng.integers(0, 4, size=n) if t == 1 else rng.integers(0, 2, size=n)).astype(float)
    order += names + [f"A{t}"]; tv.append(names)
d["Y"] = rng.binomial(1, 0.4, size=n).astype(float); order.append("Y")
f = pd.DataFrame({c: d[c] for c in order})
data = LongitudinalData.from_frame(f, outcome="Y", treatment=[f"A{t}" for t in range(1, T + 1)], baseline=["W1"], time_varying=tv)
for k in (None, 1):
    dd = data.with_markov_order(k)
    w = [dd.history_width(t, include_current=True) for t in range(1, T + 1)]
    hd = [dd.history_design(t, include_current=True).shape[1] for t in range(1, T + 1)]
    print("markov", k, "width by t", w, "design by t", hd, "guard reads", dd.history_width(T, include_current=True), "max", max(w))
