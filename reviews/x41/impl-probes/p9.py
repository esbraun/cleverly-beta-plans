import sys, warnings
sys.path.insert(0, "/home/claude/cleverly-tmle")
sys.path.insert(0, "/tmp/claude-0/-home-claude/44609520-f6c1-558c-92f0-35550266fee3/scratchpad/x41")
from probe_common import *
from cleverly.interventions import Shift, ModifiedPolicy, Piece, Randomizer
import tests.longitudinal_mtp as mtp
print([k for k in dir(mtp) if not k.startswith("__")])
n = 300
rng = np.random.default_rng(2)
w = rng.normal(size=n)
a1 = 0.5 * w + rng.uniform(-1, 1, n)
c1 = rng.binomial(1, expit(2 + 0.3 * w))
l2 = 0.4 * w + 0.3 * a1 + rng.normal(size=n)
a2 = 0.5 * l2 + rng.uniform(-1, 1, n)
y = rng.binomial(1, expit(-0.2 + 0.4 * w + 0.4 * l2 - 0.5 * a2 + 0.2 * a1))
frame = pd.DataFrame({"W": w, "A1": a1, "C1": c1.astype(float), "L2": np.where(c1 == 1, l2, np.nan),
                      "A2": np.where(c1 == 1, a2, np.nan), "Y": np.where(c1 == 1, y, np.nan),
                      "wt": rng.uniform(0.5, 2, n)})
cols = dict(outcome="Y", treatment=["A1", "A2"], baseline=["W"], time_varying=[[], ["L2"]],
            censoring=["C1"] if False else None, continuous_treatment=["A1", "A2"], weights="wt")
frame = frame.drop(columns=["C1"]); frame.loc[frame["Y"].isna(), ["L2","A2","Y"]] = np.nan
frame = frame.dropna().reset_index(drop=True)
cols.pop("censoring")
regs = {"down": Shift(-0.3, cap=None), "nat": Shift(0.0, cap=None)}
base, out = fd_check("gcomp", regs, frame, cols, rows=4, density_bins=5)
print("shift", base.inference_status, "worst %.2e" % max(o[-1] for o in out))
for o in out:
    if o[-1] > 1e-4: print("  ", o)
print(mtp.RANDOM)
regs = {"random": DynamicRegimen("random", (mtp.RANDOM, mtp.RANDOM)) if not isinstance(mtp.RANDOM, DynamicRegimen) else mtp.RANDOM, "nat": Shift(0.0, cap=None)}
base, out = fd_check("gcomp", regs, frame, cols, rows=4, density_bins=5)
print("random", base.inference_status, "worst %.2e" % max(o[-1] for o in out))
