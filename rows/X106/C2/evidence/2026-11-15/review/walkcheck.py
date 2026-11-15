import sys, json
import numpy as np, pandas as pd
from scipy.special import expit
from cleverly.survival import ContinuousSurvivalTMLE
from cleverly.survival import engine as E, _targeting as T

def law(n, seed, J):
    rng = np.random.default_rng(seed)
    w = rng.normal(size=(n, 4))
    a = rng.binomial(1, expit(0.2 * w[:, 0] - 0.2 * w[:, 1]))
    et = rng.exponential(1 / np.exp(-1 + 0.3 * w[:, 0] - 0.4 * a))
    drop = rng.exponential(1 / 0.15, size=n)
    t = np.minimum(et, drop); d = (et <= drop).astype(int)
    if J > 1:
        d = np.where(d > 0, rng.integers(1, J + 1, size=n), 0)
    return pd.DataFrame(dict(t=t, d=d, a=a, **{f"w{k}": w[:, k] for k in range(4)}))

n, J = int(sys.argv[1]), int(sys.argv[2])
restricted = sys.argv[3] == "rmtl" if len(sys.argv) > 3 else False
force_freeze = "freeze" in sys.argv
cap = {}
orig = E.walk
def grab(problem, dlam, **kw):
    cap.update(problem=problem, dlam=np.array(dlam, copy=True), kw=kw)
    return orig(problem, dlam, **kw)
E.walk = grab
if force_freeze:
    T.WALK_SURVIVAL_FLOOR = 1.0
est = ContinuousSurvivalTMLE([1.0, 2.0], restricted_horizons=[2.0] if restricted else (), n_folds=3, learner_folds=3, random_state=20261114)
df = law(n, 1, J)
res = est.fit(df, time="t", event="d", treatment="a", baseline=[f"w{k}" for k in range(4)])
pb, d0, kw = cap["problem"], cap["dlam"], cap["kw"]
M = d0.shape[-1]
out = {"n": n, "J": J, "M": M, "restricted": restricted, "freeze": force_freeze}
# row-locality of evaluate parts/plugins, direction, tilt with the real kernels
def rows_parts(problem, dlam):
    survival, incidence = T.curves(dlam)
    Jc, Q = problem.n_causes, problem.n_rows
    rows = problem.target_weights.T
    parts = np.zeros((problem.n, 2 * Jc * Q)); plugins = np.zeros_like(parts)
    for a in (0, 1):
        mask = (problem.arm == a).astype(float)[:, None]
        weighted = problem.at_risk[None] * dlam[a]
        np.subtract(problem.events, weighted, out=weighted)
        weighted *= problem.weight[a][None]; weighted *= mask[None]
        total = weighted.sum(axis=0); ratio = total / survival[a]; cum_ratio = np.cumsum(ratio, axis=1)
        for j in range(Jc):
            cum_own = np.cumsum(weighted[j], axis=1)
            cum_own -= incidence[a, j] * cum_ratio
            cum_own += np.cumsum(incidence[a, j] * ratio, axis=1)
            b = slice((a * Jc + j) * Q, (a * Jc + j + 1) * Q)
            parts[:, b] = cum_own @ rows; plugins[:, b] = incidence[a, j] @ rows
    return parts, plugins
def sub(problem, r, cols=slice(None), tw=None):
    return T.Problem(problem.arm[r], problem.at_risk[r][:, cols], problem.events[:, r][:, :, cols],
                     problem.weight[:, r][:, :, cols], problem.target_weights[:, cols] if tw is None else tw)
fp, fq = rows_parts(pb, d0)
ev = T.evaluate(pb, d0)
v = np.random.default_rng(0).normal(size=pb.n_targets)
fd = T._direction(pb, ev, v)
ft = T.tilt_jumps(d0, 0.1 * fd)
ok = True
for c in (1, 7, 97):
    for s in range(0, n, c):
        r = slice(s, min(n, s + c)); sp = sub(pb, r)
        p, q = rows_parts(sp, d0[:, :, r])
        sv = T.evaluate(sp, d0[:, :, r])
        dd = T._direction(sp, sv, v)
        if not (np.array_equal(p, fp[r]) and np.array_equal(q, fq[r]) and np.array_equal(dd, fd[:, :, r])
                and np.array_equal(T.tilt_jumps(d0[:, :, r], 0.1 * dd), ft[:, :, r])):
            ok = False
out["row-local parts/plugins/direction/tilt bitwise (chunks 1,7,97)"] = ok
# C2b: event-support grid
K = (d0 != 0).any(axis=(0, 1, 2)) | pb.events.any(axis=(0, 1))
K[np.flatnonzero(pb.target_weights[:len(est.horizons)].any(axis=0))] = True
out["M_K"] = int(K.sum()); out["last column kept"] = bool(K[-1])
out["any negative initial jump"] = bool((d0 < 0).any())
if restricted:
    tw = pb.target_weights[:, K]  # naive gather of the restricted weights at kept columns
else:
    tw = None
rp = sub(pb, slice(None), K, tw)
def run(problem, dlam):
    return orig(problem, dlam.copy(), **kw)
a = run(pb, d0); b = run(rp, d0[..., K])
out["steps/halvings full"] = [a.steps, a.halvings, a.converged, a.frozen_share]
out["steps/halvings reduced"] = [b.steps, b.halvings, b.converged, b.frozen_share]
out["psi bitwise"] = bool(np.array_equal(a.evaluation.psi, b.evaluation.psi))
out["influence bitwise"] = bool(np.array_equal(a.evaluation.influence, b.evaluation.influence))
out["history bitwise"] = a.history == b.history
out["final jumps at K bitwise"] = bool(np.array_equal(a.dlam[..., K], b.dlam))
out["final jumps off K all zero"] = bool((a.dlam[..., ~K] == 0).all())
out["max rel psi diff"] = float(np.max(np.abs(a.evaluation.psi - b.evaluation.psi) / np.abs(a.evaluation.psi)))
# off-grid diagnostic on the reduced grid with the last-kept-column mapping
if not restricted:
    grid = np.arange(M, dtype=float)  # positions stand in for times
    rng = np.random.default_rng(5)
    draws = np.sort(rng.integers(0, M, 100)).astype(float)
    idx = np.searchsorted(grid, draws, side="right") - 1
    kept = np.flatnonzero(K)
    pos = np.searchsorted(kept, idx, side="right") - 1  # last kept column at or before
    full_pw = T.point_weights(idx, M)
    red_pw = np.zeros((idx.size, K.sum()))
    red_pw[np.flatnonzero(pos >= 0), pos[pos >= 0]] = 1.0
    ef = T.evaluate(T.Problem(pb.arm, pb.at_risk, pb.events, pb.weight, full_pw), a.dlam)
    er = T.evaluate(T.Problem(pb.arm, pb.at_risk[:, K], pb.events[:, :, K], pb.weight[:, :, K], red_pw), b.dlam)
    out["off-grid score/sigma bitwise"] = bool(np.array_equal(ef.score, er.score) and np.array_equal(ef.sigma, er.sigma))
    out["off-grid draws before first kept col"] = int((pos < 0).sum())
print(json.dumps(out, default=lambda o: o.item() if hasattr(o, "item") else str(o)))
