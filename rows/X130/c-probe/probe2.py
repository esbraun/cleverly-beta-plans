"""Part C plan probe 2: blind-spot controls of the residual test, and the calibration slope on a
g2 that omits L2. Not study code."""
import sys
import numpy as np
from scipy.special import expit
sys.path.insert(0, "/home/user/ctmle-main/src"); sys.path.insert(0, "/home/user/ctmle-main")
sys.path.insert(0, ".")
from probe import basis, oof, residual_test, draw_end_of_study

def slope_rejects(a, p):
    lp = np.log(p / (1 - p)); x = np.column_stack([np.ones_like(lp), lp]); b = np.zeros(2)
    for _ in range(50):
        mu = expit(x @ b); w = mu * (1 - mu)
        info = x.T @ (x * w[:, None]); b = b + np.linalg.solve(info, x.T @ (a - mu))
    se = np.sqrt(np.linalg.inv(info)[1, 1])
    return abs(b[1] - 1) / se > 1.96

N = int(sys.argv[1])
c = dict(drop_full=0, drop_ownbasis=0, drop_intercept=0, drop_slope=0, dropw1_full=0, ok_slope=0)
for k in range(N):
    f = draw_end_of_study(1000, 9000 + k)
    rng = np.random.default_rng(88000 + k)
    h = f[["W1", "W2", "A1", "L2"]].to_numpy(); a = f["A2"].to_numpy()
    p_ok = oof(h, a, k); p_drop = oof(h[:, :3], a, k); p_dw1 = oof(h[:, 1:], a, k)
    c["drop_full"] += residual_test(a, p_drop, basis(h), rng) <= 0.05
    c["drop_ownbasis"] += residual_test(a, p_drop, basis(h[:, :3]), rng) <= 0.05
    c["drop_intercept"] += residual_test(a, p_drop, np.ones((len(a), 1)), rng) <= 0.05
    c["drop_slope"] += slope_rejects(a, p_drop)
    c["ok_slope"] += slope_rejects(a, p_ok)
    c["dropw1_full"] += residual_test(a, p_dw1, basis(h), rng) <= 0.05
print(N, c)
