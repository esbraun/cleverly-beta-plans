import sys, importlib.util
import numpy as np
sys.argv = ["x", "800", "1", "rmtl"]
src = open("/tmp/claude-0/c2-review/walkcheck.py").read().split("# row-locality")[0]
exec(src)
spec = importlib.util.spec_from_file_location("x6t", "/tmp/claude-0/c2-review/x6_targeting.py"); X6 = importlib.util.module_from_spec(spec); sys.modules["x6t"] = X6; spec.loader.exec_module(X6)
K = (d0 != 0).any(axis=(0, 1, 2)) | pb.events.any(axis=(0, 1)); K[np.flatnonzero(pb.target_weights[:2].any(axis=0))] = True
v = np.random.default_rng(0).normal(size=pb.n_targets)
ev = T.evaluate(pb, d0); fd = T._direction(pb, ev, v)
rp = T.Problem(pb.arm, pb.at_risk[:, K], pb.events[:, :, K], pb.weight[:, :, K], pb.target_weights[:, K])
er = T.evaluate(rp, d0[..., K]); rd = T._direction(rp, er, v)
print("main _direction, restricted, naive gathered weights: max abs diff at K", float(np.max(np.abs(fd[..., K] - rd))), "max abs", float(np.max(np.abs(fd))))
# X6 formulation: direction with the tail W gathered from the full grid
x6p = X6.Problem(pb.arm, pb.at_risk, pb.events, pb.weight, pb.target_weights)
xe = X6.evaluate(x6p, d0); xd = X6._direction(x6p, xe, v, d0)
J, Q = x6p.n_causes, x6p.n_rows
def x6_dir_reduced(v):
    out = np.zeros((2, J, pb.n, K.sum()))
    S, F = X6.curves(d0[..., K])
    for a in (0, 1):
        own = v[a*J*Q:(a+1)*J*Q].reshape(J, Q) @ pb.target_weights
        own = np.cumsum(own[:, ::-1], axis=1)[:, ::-1][:, K]   # full-grid tail, gathered
        shared = np.zeros((pb.n, K.sum()))
        for j in range(J):
            shared += X6.conditional_risk(S[a], d0[a, j][:, K], own[j][None, :])
        for l in range(J):
            out[a, l] = pb.weight[a][:, K] * (own[l][None, :] - shared)
    return out
print("X6 _direction, restricted, full-grid tail gathered: bitwise at K", bool(np.array_equal(xd[..., K], x6_dir_reduced(v))))
