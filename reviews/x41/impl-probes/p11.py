import sys, warnings
sys.path.insert(0, "/home/claude/cleverly-tmle")
sys.path.insert(0, "/tmp/claude-0/-home-claude/44609520-f6c1-558c-92f0-35550266fee3/scratchpad/x41")
from probe_common import *
from tests.unit.test_sequential_baselines import _draw_binary, CENSORED
frame = _draw_binary(400, 2); cols = {**CENSORED, "baseline": ["W"]}
frame["W"] = np.where(frame["A1"] == 1, 1.0, -1.0)
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    r = SequentialGComputation({"always": 1, "never": 0}, simultaneous=False).fit(frame, **cols)
    for what in ("summary", "diagnostics", "assess"):
        try:
            out = getattr(r, what)()
            print(what, "ok", str(out)[:300].replace("\n", " | "))
        except Exception as e:
            print(what, "ERROR", type(e).__name__, str(e)[:300])
    try:
        print(r.diagnostics().support())
    except Exception as e:
        print("support ERROR", type(e).__name__, str(e)[:300])
from cleverly.longitudinal.sequential import untargeted_recursion
print(r["ey_regimen[always]"].psi, r["ey_regimen[always]"].std_error, r.inference_status)
f = r.fits["always"]
s = f.steps[0]
print("node1 preds unique:", np.unique(np.round(s.initial,6))[:5], "followers W unique", np.unique(frame.loc[s.trained_on, "W"]))
