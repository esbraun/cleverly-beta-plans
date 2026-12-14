"""X182 A7 rest: survival C-TMLE points only; continuous grid takes the default method only."""
import sys, warnings
import numpy as np, pandas as pd
warnings.simplefilter("ignore")
import cleverly
from cleverly import CausalStudy, RegimeContrast, TimeToEvent
print([m for m in dir(cleverly) if m.endswith("Method")])

rng = np.random.default_rng(0)
n = 800
x = rng.normal(size=n)
a = rng.binomial(1, 1 / (1 + np.exp(-x)))
rate = np.exp(-1.5 + 0.5 * x - a)
t = rng.exponential(1 / rate)
c = rng.exponential(1 / 0.15, size=n)
exact = pd.DataFrame({"time": np.minimum(t, c), "event": (t <= c).astype(int), "a": a, "x": x})
rows = []
q = RegimeContrast({"t": 1, "c": 0}, reference="c", horizons=(1.0, 2.0))
for name in [m for m in dir(cleverly) if m.endswith("Method")]:
    M = getattr(cleverly, name)
    try:
        meth = M()
    except Exception as e:
        rows.append(("continuous", name, "construct-fail", type(e).__name__, str(e)[:150])); continue
    try:
        r = CausalStudy(exact, design=TimeToEvent(time="time", event="event", treatment="a",
                        baseline=("x",), grid="continuous")).estimate(q, method=meth, random_state=0)
        rows.append(("continuous", name, "fit", "", ""))
    except Exception as e:
        code = getattr(e, "code", "")
        rows.append(("continuous", name, "refused", f"{type(e).__name__}:{code}", str(e)[:200]))
# C-TMLE on a grid
grid = exact.copy(); grid["time"] = np.minimum(np.ceil(grid["time"]), 6).astype(int)
grid.loc[grid["time"] >= 6, "event"] = 0
try:
    r = CausalStudy(grid, design=TimeToEvent(time="time", event="event", treatment="a",
                    baseline=("x",))).estimate(RegimeContrast({"t": 1, "c": 0}, reference="c", horizons=(2, 4)),
                    method=cleverly.CollaborativeTMLEMethod(), random_state=0)
    for k in r.keys() if hasattr(r, "keys") else []:
        e = r[k]
        rows.append(("ctmle_grid", k, e.support.label, f"se={getattr(e,'se',None)}", f"ci={getattr(e,'ci',None)}"))
except Exception as e:
    rows.append(("ctmle_grid", "-", "error", type(e).__name__, str(e)[:200]))
df = pd.DataFrame(rows, columns=["probe", "case", "outcome", "detail", "message"])
df.to_csv(sys.argv[1] if len(sys.argv) > 1 else "/tmp/x182/p18.csv", index=False)
print(df.to_string())
