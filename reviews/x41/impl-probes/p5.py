import sys, warnings
sys.path.insert(0, "/home/claude/cleverly-tmle")
sys.path.insert(0, "/tmp/claude-0/-home-claude/44609520-f6c1-558c-92f0-35550266fee3/scratchpad/x41")
from probe_common import *
from tests.unit.test_sequential_baselines import _draw_survival, CENSORED
def bp1(frame):
    w = np.asarray(frame["W"], float); p = expit(0.5*w)
    return pd.DataFrame(np.column_stack([1-p, p]), columns=[0.0, 1.0])
def bp2(frame):
    l = np.nan_to_num(np.asarray(frame["L2"], float)); p = expit(-0.4*l)
    return pd.DataFrame(np.column_stack([1-p, p]), columns=[0.0, 1.0])
regs = {"pol": DynamicRegimen("pol", (Stochastic(bp1, "q1", density_kind="known"), Stochastic(bp2, "q2", density_kind="known"))), "always": (1, 1)}
for causes in (1, 2):
    frame, outcome = _draw_survival(300, 4, causes=causes)
    cols = {**CENSORED, "outcome": outcome, "weights": "wt"}
    for variant in ("gcomp", "hajek", "horvitz_thompson"):
        try:
            base, out = fd_check(variant, regs, frame, cols, rows=3, g_bounds=(1e-6, 1))
            print(causes, variant, base.inference_status, list(base.estimates)[:3], "worst %.2e" % max(o[-1] for o in out))
            for o in out:
                if o[-1] > 1e-4: print("  ", o)
        except Exception as e:
            print(causes, variant, "ERROR", type(e).__name__, str(e)[:300])
