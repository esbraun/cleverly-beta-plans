import sys, warnings
sys.path.insert(0, "/home/claude/cleverly-tmle")
sys.path.insert(0, "/tmp/claude-0/-home-claude/44609520-f6c1-558c-92f0-35550266fee3/scratchpad/x41")
from probe_common import *
from tests.unit.test_sequential_baselines import _draw_binary, CENSORED
frame = _draw_binary(300, 2); cols = {**CENSORED, "baseline": ["W"]}
def dens(f):
    return pd.DataFrame({0.0: np.full(len(f), .5), 1.0: np.full(len(f), .5)})
est = Stochastic(dens, "est", density_kind="estimated") if True else None
for variant in ("gcomp", "hajek"):
    for label, reg in (("estimated stochastic", {"s": DynamicRegimen("s", (est, est))}),
                       ("unknown rule", {"r": DynamicRegimen("r", (lambda h: h["W"] > 0, 1))})):
        try:
            fit(variant, reg, frame, cols)
            print(variant, label, "FIT (not refused)")
        except Exception as e:
            print(variant, label, type(e).__name__, str(e)[:120])
