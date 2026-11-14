"""Both-wrong DR control at the TMLE limit (linear fluctuation): Q* = Q_ols + eps* r_w,
eps* = E[r_w (Q0 - Q_ols)] / E[r_w^2]; bias = E[(r_w - r0)(Q0 - Q*)], in SE units of SD(D0).
Also the one-step remainder E[(r_w - r0)(Q0 - Q_ols)] for comparison."""
import json, sys
import numpy as np
sys.path.insert(0, "/tmp/claude-0/fix9-plan")
import laws
TR = json.load(open("/tmp/claude-0/fix9-plan/truth2.json"))
for law in ("G", "T", "C"):
    bound = TR[law][1]
    f = laws.draw(law, 2_000_000, 31)
    w1, w2, a, y = (f[c].to_numpy(float) for c in ("W1", "W2", "A", "Y"))
    X = np.column_stack([np.ones(a.size), a, w1, w2])
    beta = np.linalg.lstsq(X, y, rcond=None)[0]
    q0 = laws.q0(a, w1, w2); qols = X @ beta
    rt = laws.r0(law, a, w1, w2)
    cw = 1.0 + 0.5 * w2                                   # density ignoring W1
    pdfw = lambda v: laws.pdf("G" if law == "C" else law, v, cw) if law != "C" else \
        (1 - laws.EPS) * laws.pdf("G", v, cw) + laws.EPS * laws.pdf("G", v, np.full_like(cw, laws.FAR))
    rw = laws.ratio_from(law, pdfw, a)
    eps = np.mean(rw * (q0 - qols)) / np.mean(rw ** 2)
    qstar = qols + eps * rw
    for n in (2000, 8000):
        print(json.dumps(dict(law=law, n=n, onestep_bias_se=round(float(np.sqrt(n) * np.mean((rw - rt) * (q0 - qols)) / bound), 2),
                              tmle_bias_se=round(float(np.sqrt(n) * np.mean((rw - rt) * (q0 - qstar)) / bound), 2))))
