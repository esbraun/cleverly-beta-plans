"""Fix-18 Stage 3 probe: fitted vs true node-2 ratio of 'scale at 2' (Stage 2 config)."""
import sys, json, time, numpy as np
sys.path.insert(0, "/home/user/cleverly-beta-plans/rows/Fix-18/stage12")
import run
from tests.studies import longitudinal_mtp_common as c
n = int(sys.argv[1]); rep = int(sys.argv[2])
frame = c.sample_continuous(n, run.seed("stage3" if n == 8000 else "stage2", rep))
t = time.time(); res = run.fit("stage3" if n == 8000 else "stage2", frame)
fit = res.fits["scale at 2"]
steps = sorted(fit.steps, key=lambda s: s.time)
w, a1, l2, a2 = (frame[k].to_numpy(float) for k in ("W", "A1", "L2", "A2"))
r2 = c._node_ratio("scale at 2", 2, a2, c.mean2(w, a1, l2), a1)
out = {"n": n, "rep": rep, "sec": round(time.time() - t, 1)}
for s in steps:
    cl = np.asarray(s.clever, float); m = np.asarray(s.at_risk, bool)
    out[f"t{s.time}_clever_mean"] = float(cl[m].mean()); out[f"t{s.time}_clever_var"] = float(cl[m].var())
rh = np.asarray(steps[-1].clever, float)
out.update(true_mean=float(r2.mean()), true_var=float(r2.var()),
           slope=float(np.cov(rh, r2)[0, 1] / r2.var()), corr=float(np.corrcoef(rh, r2)[0, 1]),
           mse=float(np.mean((rh - r2) ** 2)))
for lo, hi in ((0, 2), (2, 3.5), (3.5, 4.4), (4.4, 5.5), (5.5, 6)):
    k = (a2 >= lo) & (a2 < hi)
    out[f"bin{lo}-{hi}"] = [int(k.sum()), round(float(r2[k].mean()), 3), round(float(rh[k].mean()), 3)]
print(json.dumps(out))
