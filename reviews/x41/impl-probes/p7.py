import sys, warnings
sys.path.insert(0, "/home/claude/cleverly-tmle")
sys.path.insert(0, "/tmp/claude-0/-home-claude/44609520-f6c1-558c-92f0-35550266fee3/scratchpad/x41")
from probe_common import *
from tests.unit.test_sequential_baselines import _draw_gaussian, CENSORED
frame = _draw_gaussian(500, 3)
cols = {**CENSORED, "baseline": ["W", "V"], "weights": "wt"}
regs = {"always": 1, "never": 0}
name = "ey_regimen[always]"
for variant in ("horvitz_thompson", "hajek"):
    a = fit(variant, regs, frame, cols)
    # move one never-follower's outcome far down: changes sample min only
    f = a.fits["always"]
    nonf = np.flatnonzero(~f.steps[-1].trained_on & frame["Y"].notna().to_numpy())
    moved = frame.copy(); moved.loc[moved.index[nonf[0]], "Y"] = -50.0
    b = fit(variant, regs, moved, cols)
    qb = fit(variant, regs, frame, cols, q_bounds=(-60.0, 10.0))
    print(variant, "psi", a.psi(name), "after moving a non-follower's Y to -50:", b.psi(name), "with q_bounds:", qb.psi(name))
    print("   lambda mass P_n[w lambda R] =", np.mean(f.obs_weights * f.steps[-1].clever))
