"""Exact-law bias of the both-wrong DR control: wrong OLS Q on [1,A,W1,W2], density N(c_w, s^2) with c_w ignoring W."""
import json, sys
import numpy as np
from scipy.stats import norm
sys.path.insert(0, "/tmp/claude-0/fix9-plan")
import law
for TR in (False, True):
    bound = json.load(open("/tmp/claude-0/fix9-plan/truth.json"))[str(int(TR))][1]
    f = law.draw(2_000_000, 31, TR)
    w1, w2, a, y = (f[c].to_numpy(float) for c in ("W1", "W2", "A", "Y"))
    X = np.column_stack([np.ones(a.size), a, w1, w2])
    beta = np.linalg.lstsq(X, y, rcond=None)[0]
    qerr = law.q0(a, w1, w2) - X @ beta
    rt = law.r0(a, w1, w2, TR)
    for label, cw in (("c=E[c]", np.full(a.size, float(law.c_of(w1, w2).mean()))), ("c ignores W1", 1.0 + 0.5 * w2 + 0.0 * w1)):
        num = norm.pdf((a - law.DELTA - cw) / law.SIGMA); den = norm.pdf((a - cw) / law.SIGMA)
        rw = num / den
        if TR:
            rw = np.where((a - law.DELTA >= law.LO) & (a <= law.HI), rw, 0.0) + (a > law.HI - law.DELTA)
        rem = float(np.mean((rw - rt) * qerr))
        for n in (2000, 8000):
            print(json.dumps(dict(trunc=int(TR), wrong_g=label, n=n, bias_se=round(np.sqrt(n) * rem / bound, 2))))
