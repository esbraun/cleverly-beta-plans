import numpy as np
from tests.discrete_law_point_survival import PointLaw, static
from cleverly.survival.cox import StratifiedNelsonAalen
from cleverly.survival._targeting import Problem, evaluate, walk

law = PointLaw("survival", 3, 2, False, False)
fr = law.long_frame([1.0, 2.0, 3.0])
keep = fr["A"].to_numpy() != 2
first_all = law.first_row_of()
support_A = np.array([p[law.columns.index("A")] for p in law.support])
fr = fr[keep].reset_index(drop=True)
W = fr["W"].to_numpy().astype(float); A = fr["A"].to_numpy().astype(int)
T = fr["time"].to_numpy().astype(float); D = fr["event"].to_numpy().astype(int)
n = len(fr); X = np.column_stack([A, W])
u = np.unique(T); M = u.size; J = 2
# map support points of arms 0/1 to first rows in the subset
rowmap = np.cumsum(keep) - 1
pts = np.flatnonzero(support_A != 2); first = rowmap[first_all[pts]]
base = law.probs * (support_A != 2); base = base / base.sum()

def func(probs, a, h, j):
    tot = sum(law._mass(probs, {"A": b}) for b in (0, 1))
    return sum((law._mass(probs, {"W": w, "A": 0}) + law._mass(probs, {"W": w, "A": 1})) / tot
               * law._regression(probs, {"W": w, "A": a}, 1, h, j, None) for w in (0, 1))

def gateaux(a, horizon, cause):
    out = []
    for i in pts:
        mass = np.zeros_like(base, dtype=complex); mass[i] = 1
        pert = (1 - 1e-30j) * base + 1e-30j * mass
        out.append(np.imag(func(pert, a, horizon, cause)) / 1e-30)
    return np.array(out)

def truth(a, h, j): return float(np.real(func(base.astype(float), a, h, j)))

def jumps(learner_for, X, time, ev, arms):
    out = np.zeros((2, n, M))
    for a in arms:
        Xa = X.copy(); Xa[:, 0] = a
        cum = learner_for.cumulative_hazard(Xa, u)
        out[a] = np.diff(np.concatenate([np.zeros((n, 1)), cum], axis=1), axis=1)
    return out

def build(hazard_by=(0, 1), cens_shift=True):
    dlam = np.zeros((2, J, n, M))
    for l in range(J):
        m = StratifiedNelsonAalen(by=hazard_by).fit(X, T, (D == l + 1).astype(float))
        dlam[:, l] = jumps(m, X, T, D, (0, 1))
    tc = T - 0.25 * (D > 0) if cens_shift else T
    cm = StratifiedNelsonAalen(by=(0, 1)).fit(X, tc, (D == 0).astype(float))
    dg = jumps(cm, X, tc, D, (0, 1))
    sc = np.cumprod(1 - dg, axis=-1); scm = np.concatenate([np.ones((2, n, 1)), sc[..., :-1]], -1)
    pi = np.zeros((2, n))
    for w in (0, 1):
        s = W == w; p1 = np.mean(A[s] == 1); pi[1, s] = p1; pi[0, s] = 1 - p1
    weight = 1.0 / (pi[:, :, None] * scm)
    Y = (T[:, None] >= u[None, :]).astype(float)
    N = np.stack([((T[:, None] == u[None, :]) & (D[:, None] == l + 1)).astype(float) for l in range(J)])
    tidx = np.searchsorted(u, [1.0, 2.0, 3.0], side="right") - 1
    return Problem(A, Y, N, weight, tidx), dlam

targets = [(a, j, h) for a in (0, 1) for j in (1, 2) for h in (1, 2, 3)]
for shift in (True, False):
    prob, dlam = build(cens_shift=shift)
    ev = evaluate(prob, dlam)
    worst = max(np.max(np.abs(ev.influence[first, p] - gateaux(a, h, j))) for p, (a, j, h) in enumerate(targets))
    est = max(abs(ev.psi[p] - truth(a, h, j)) for p, (a, j, h) in enumerate(targets))
    print(f"saturated, censoring shift={shift}: IC vs Gateaux {worst:.2e}; psi vs truth {est:.2e}; score {np.abs(ev.score).max():.1e}")

prob, dlam = build(hazard_by=(0,))
for tilt in ("all", "factual"):
    for norm in ("covariance", "variance", "euclidean"):
        r = walk(prob, dlam, cutoff=1e-12, norm=norm, max_steps=20000, tilt=tilt)
        init = [r.initial.psi[p] - truth(a, h, j) for p, (a, j, h) in enumerate(targets)]
        fin = [r.evaluation.psi[p] - truth(a, h, j) for p, (a, j, h) in enumerate(targets)]
        print(tilt, norm, ["%.1e"%x for x in r.history[-3:]], r.steps, r.halvings, r.converged, f"max init bias {np.max(np.abs(init)):.2e} final {np.max(np.abs(fin)):.2e}")
