import sys, warnings
sys.path.insert(0, "/home/claude/cleverly-tmle")
sys.path.insert(0, "/tmp/claude-0/-home-claude/44609520-f6c1-558c-92f0-35550266fee3/scratchpad/x41")
from probe_common import *
from tests.unit.test_sequential_baselines import _draw_binary, CENSORED
frame = _draw_binary(300, 9)
obs = frame["A2"].notna()
frame.loc[obs, "A2"] = np.where(frame.loc[obs, "A1"] == 1, 0.0, frame.loc[obs, "A2"])
cols = {**CENSORED, "baseline": ["W"], "weights": "wt"}
for variant in ("hajek", "horvitz_thompson", "gcomp"):
    try:
        r = fit(variant, {"always": 1, "never": 0}, frame, cols)
        print(variant, r.psi("ey_regimen[always]"), r.inference_status)
    except Exception as e:
        print(variant, type(e).__name__, str(e)[:200])
