import sys, warnings
sys.path.insert(0, "/home/claude/cleverly-tmle")
sys.path.insert(0, "/tmp/claude-0/-home-claude/44609520-f6c1-558c-92f0-35550266fee3/scratchpad/x41")
from probe_common import *
import probe_common as pc
from tests.unit.test_sequential_baselines import _draw_binary, CENSORED
frame = _draw_binary(300, 9)
w = frame["W"].to_numpy()
frame["p1"] = expit(0.3 + 0.5 * w); frame["p0"] = 1 - frame["p1"]
cols = {**CENSORED, "baseline": ["W"], "weights": "wt",
        "treatment_probabilities": {"A1": {0: "p0", 1: "p1"}}}
regs = {"always": 1, "never": 0}
for variant in ():
    base, out = fd_check(variant, regs, frame, cols, rows=4, g_bounds=(1e-6, 1))
    print("known A1", variant, base.inference_status, base.config.known_factors, "worst %.2e" % max(o[-1] for o in out))
# clusters
rng = np.random.default_rng(0)
frame["cid"] = rng.integers(0, 60, len(frame))
cols = {**CENSORED, "baseline": ["W"], "weights": "wt", "id": "cid"}
for variant in ("hajek", "gcomp"):
    r = fit(variant, regs, frame, cols)
    name = "ey_regimen[always]"
    ic = r.influence_curves[name]
    print("cluster", variant, r.inference_status, "ic len", len(ic), "se", r[name].std_error if r.inference_status=="influence_curve" else r[name].plugin_std_error)
    r0 = fit(variant, regs, frame, {**CENSORED, "baseline": ["W"], "weights": "wt"})
    print("  unclustered se", r0[name].std_error)
