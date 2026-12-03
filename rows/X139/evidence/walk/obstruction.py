"""Numerical rank of the row x time curves of a node with continuous covariates, and
the window / active-grid fractions of every node."""
import sys, pickle, numpy as np
sys.path.insert(0, "/home/user/cleverly-tmle")
from cleverly.survival import _longitudinal_targeting as TG
rec = pickle.load(open(sys.argv[1], "rb"))
walked = [r for r in rec if r["kw"].get("walk", True)]

def erank(A, tol):
    s = np.linalg.svd(A, compute_uv=False)
    return int(np.sum(s > tol * s[0])), s

print("== windows and active grid ==")
tot_cells = tot_window = tot_active = 0
for r in walked:
    p, s = r["problem"], r["initial"]
    E, c, M = s.exits.shape
    nz = (s.exits != 0).any(axis=0) | (p.slot_weight != 0)
    lo = np.where(nz.any(axis=1), nz.argmax(axis=1), M)
    tau = int(p.tau.max()) + 1
    window = np.sum(tau - np.minimum(lo, tau))
    active = (s.exits != 0).any(axis=(0, 1))
    act_in_window = sum(int(active[l:tau].sum()) for l in lo)
    tot_cells += c * M; tot_window += window; tot_active += act_in_window
    print(f"c={c:5d} M={M} window/cM={window/(c*M):.3f} active-times={active.sum()} ({active.mean():.3f}) active-in-window/cM={act_in_window/(c*M):.3f}")
print(f"all nodes: window {tot_window/tot_cells:.3f}, active in window {tot_active/tot_cells:.3f}")

print("== numerical rank, largest node (continuous covariates) ==")
r = max(walked, key=lambda r: r["problem"].size)
p, s0, s1 = r["problem"], r["initial"], r["final"]
c = p.size
for name, st in (("initial", s0), ("targeted", s1)):
    parts = TG.node_curves(p, st)
    surv = np.log(np.maximum(parts.survival, 1e-300))
    Z = parts.values[0]
    lam = st.continuation[0, :, :, 1] if st.continuation is not None else None
    for label, A in (("log S", surv), ("Z^0", Z), ("lam cause0 bin1", lam)):
        if A is None: continue
        r12, s = erank(A, 1e-12); r15, _ = erank(A, 1e-15)
        print(f"{name:8s} {label:16s} (c={c}, cols={A.shape[1]}): rank@1e-12={r12:4d} rank@1e-15={r15:4d}")
# the log-odds increment of the walk: log(odds_final / odds_initial) of death cause 0
with np.errstate(divide="ignore", invalid="ignore"):
    def lo(st, e):
        x = st.exits; none = 1 - x.sum(axis=0)
        return np.log(x[e]) - np.log(none)
    X = lo(s1, 0) - lo(s0, 0)
X = np.where(np.isfinite(X), X, 0.0)
r12, s = erank(X, 1e-12); r15, _ = erank(X, 1e-15)
print(f"tilt log-odds increment, cause 0: rank@1e-12={r12} rank@1e-15={r15}; sv[0..10]/sv0 =", np.array2string(s[:10]/s[0], precision=1))
# same for the discrete-design node 0 (should be <= #classes)
