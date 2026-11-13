"""Prototype of the exact slope of the hazard walk loss and the bracketed root step.

Usage (from the cleverly-tmle root, PYTHONPATH=.): proto_step_hazard.py <survival|small> <causes> <old|new> <max_iter>
Environment: HORIZONS="1 2 3" (default), TOL=1e-10 (default).
"""
import sys, time, warnings
import numpy as np
from scipy.optimize import brentq
from scipy.special import expit
from cleverly.longitudinal import LTMLE, hazard as H
from tests.discrete_law_point_survival import CellMeans, CellProbabilities, survival_law, PointLaw
from tests.unit.test_hazard_survival_law import ArmOnly, _internals

EPS = np.finfo(float).eps

def clip_tangent(z, m, bounds, bounded):
    """Right derivative in t of clip_logits(z + t m) at t = 0 (z unclipped, finite or -inf)."""
    low, high = bounds
    finite = np.isfinite(z)
    zf = np.where(finite, z, -np.inf)
    top = np.max(zf, axis=-1)
    # top index: largest z, ties toward the largest m (the one that stays top for t > 0)
    key_m = np.where(finite & (zf == top[..., None]), m, -np.inf)
    k = np.argmax(key_m, axis=-1)
    mtop = np.take_along_axis(m, k[..., None], axis=-1)[..., 0]
    over = np.isfinite(top) & ((top > high) | ((top == high) & (mtop > 0)))
    if bounded is not None:
        over = over & ~bounded[None, :]
    with np.errstate(invalid="ignore"):
        shifted = np.where(over[..., None], (z - top[..., None]) + high, z)
    slope = np.where(over[..., None], m - mtop[..., None], m)
    inside = (shifted > low) & (shifted < high)
    at_low = (shifted == low) & (slope > 0)
    at_high = (shifted == high) & (slope < 0)
    tau = np.where(inside | at_low | at_high, slope, 0.0)
    return np.where(finite, tau, 0.0)

def slope(state, move, inputs, t):
    """d/dt walk_loss(state.moved(t move)) / total, right-sided."""
    bounds = inputs.bounds
    rows, levels = inputs.rows, inputs.observed
    nb = state.node_bounds
    bounded = nb.bounded if nb is not None and nb.active else None
    moved = state.moved(t * move, bounds)
    z = state.logits[rows, :, levels] + t * move[rows, :, levels]
    z = np.where(np.isneginf(state.logits[rows, :, levels]), -np.inf, z)
    tau = clip_tangent(z, move[rows, :, levels], bounds, bounded)
    h = moved.hazards[rows, :, levels]
    G = inputs.events - h
    if bounded is not None:
        k = bounded
        y = (inputs.events[:, k] - nb.lower[k][None]) / nb.scale[k][None]
        G[:, k] = y - expit(moved.logits[rows, :, levels][:, k])
    counted = inputs.at_risk & (inputs.weights != 0.0)[:, None]
    wt = np.where(counted, inputs.weights[:, None], 0.0)
    return -float(np.sum(wt[..., None] * G * tau)) / float(np.sum(inputs.weights))

log = []
def new_step(state, inputs, basis, score, step_bound, step_search):
    cur = score.reshape(-1); norm = float(np.linalg.norm(cur))
    if norm == 0.0: return None
    move = np.tensordot(cur / norm, np.asarray(basis), axes=1)
    g = lambda t: slope(state, move, inputs, t)
    g0 = g(0.0)
    if not g0 < 0.0:
        log.append(("nodescent", g0, -norm)); return None
    gd = g(step_bound)
    if gd <= 0.0:
        t = step_bound; nf = 2
    else:
        t, r = brentq(g, 0.0, step_bound, xtol=1e-300, rtol=4 * EPS, maxiter=200, full_output=True, disp=False)
        nf = r.function_calls + 2
    total = float(np.sum(inputs.weights))
    L0 = H.walk_loss(state, inputs) / total; Lt = H.walk_loss(state.moved(t * move, inputs.bounds), inputs) / total
    log.append((t, g0, -norm, nf, Lt - L0))
    return state.moved(t * move, inputs.bounds)

def check_slope(state0, inputs, horizon, targets):
    score, scale = H.scores(state0, inputs, (horizon,))
    size = inputs.n_regimens * inputs.n_causes; shape = (inputs.n_regimens, inputs.n_causes, 1)
    basis = [H.direction(state0, inputs, (horizon,), np.eye(size)[m].reshape(shape)) for m in range(size)]
    cur = score.reshape(-1); move = np.tensordot(cur / np.linalg.norm(cur), np.asarray(basis), axes=1)
    total = float(np.sum(inputs.weights))
    f = lambda t: H.walk_loss(state0.moved(t * move, inputs.bounds), inputs) / total
    print("  g(0) =", slope(state0, move, inputs, 0.0), " -|s| =", -np.linalg.norm(cur))
    for t in (0.013, 0.21, 0.37):
        e = 1e-6
        print(f"  t={t}: slope {slope(state0, move, inputs, t):.10e} central {(f(t+e)-f(t-e))/(2*e):.10e}")

law_name, causes, mode, max_iter = sys.argv[1], int(sys.argv[2]), sys.argv[3], int(sys.argv[4])
law = survival_law(causes=causes) if law_name == "survival" else PointLaw("survival", 2, causes)
t0 = time.time()
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    r = LTMLE({"a0": 0, "a1": 1, "a2": 2}, n_folds=1, survival_model="hazard", outcome_learner=ArmOnly(),
              treatment_learner=CellProbabilities(), censoring_learner=CellMeans(), targeting="iterative").fit(law.frame(), **law.fit_columns())
inputs, state0 = _internals(r)
print("n", inputs.n, "T", inputs.n_times, "J", inputs.n_causes, "fit s", round(time.time() - t0, 1))
if mode == "new":
    H._bounded_hazard_step = new_step
import os
for t in [int(x) for x in os.environ.get("HORIZONS", "1 2 3").split()]:
    targets = tuple((p, None, t) for p in ("a0", "a1", "a2") for _ in range(causes))
    if mode == "new" and t == 1:
        check_slope(state0, inputs, t, targets)
    log.clear(); t1 = time.time()
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        st, fit = H.solve_per_horizon(state0, inputs, t, targets, max_iter=max_iter, tol=float(os.environ.get("TOL", "1e-10")), step_bound=0.5)
    tr = np.array(fit.trace)
    print(f"h={t} conv={fit.converged} n_iter={fit.n_iter} final={tr[-1]:.2e} secs={time.time()-t1:.1f}")
    print("   trace", " ".join(f"{v:.1e}" for v in tr))
    if log and mode == "new":
        nfs = [e[3] for e in log if e[0] != "nodescent"]
        print("   evals/step", np.mean(nfs) if nfs else None, "max dL", max((e[4] for e in log if e[0] != "nodescent"), default=None), "nodescent", sum(e[0] == "nodescent" for e in log))
