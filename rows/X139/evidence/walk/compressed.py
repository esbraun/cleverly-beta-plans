"""Class-compressed node walk: rows with identical inputs share one state (exact)."""
import sys, pickle, time, numpy as np
sys.path.insert(0, "/home/user/cleverly-tmle")
from cleverly.survival import _longitudinal_targeting as TG
from cleverly.survival._targeting import MIN_STEP, _metric

def groups(problem, state):
    c = problem.size
    keys = [b"".join([state.exits[:, i].tobytes(), problem.slot_weight[i].tobytes()]
                     + ([state.continuation[:, i].tobytes()] if state.continuation is not None else []))
            for i in range(c)]
    uniq = {}
    inv = np.array([uniq.setdefault(k, len(uniq)) for k in keys])
    reps = np.array([keys.index(k) for k in uniq])  # first row of each class
    return reps, inv

def sub(problem, rows):
    return TG.NodeProblem(problem.rows[rows], problem.unit_weight[rows], problem.total_weight,
        problem.at_risk[rows], problem.events[:, rows], problem.follow[rows], problem.slot_weight[rows],
        problem.cause, problem.tau, problem.tau_bin, problem.bin_of, problem.n_bins, problem.visit_grid,
        problem.visit_at[rows], problem.next_value[rows])

def substate(state, rows):
    lam = None if state.continuation is None else state.continuation[:, rows]
    return TG.NodeState(state.exits[:, rows], lam)

class Observed:
    """Per-row observed data, read once: O(c) after construction."""
    def __init__(self, problem):
        Y = problem.at_risk
        any_ = Y.any(axis=1)
        self.lo = np.where(any_, Y.argmax(axis=1), 0)                    # first at-risk position
        self.hi = np.where(any_, Y.shape[1] - Y[:, ::-1].argmax(axis=1), 0)  # one past last
        ev = problem.events
        hit = ev.any(axis=2)                                              # (E, c)
        self.kind = np.where(hit.any(axis=0), hit.argmax(axis=0), -1)
        self.pos = np.where(self.kind >= 0, ev.reshape(-1, ev.shape[2])[
            np.maximum(self.kind, 0) * problem.size + np.arange(problem.size)].argmax(axis=1), 0)

def rows_from_classes(problem, obs, reps, inv, cstate):
    """(c, P) parts and start of every row from the class curves: O(G M (E+P) + c P)."""
    cp = sub(problem, reps)
    parts = TG.node_curves(cp, cstate)
    exits = cstate.exits
    E, G, M = exits.shape
    P = problem.n_targets
    mask = TG._mask(problem, M)
    h = cp.slot_weight                                     # (G, M), class weight (no follow)
    total = exits.sum(axis=0)
    c = problem.size
    out = np.zeros((c, P))
    g = inv
    for p in range(P):
        integrand = exits[problem.cause[p]] * mask[p][None, :]
        if problem.has_visit:
            integrand = integrand + parts.visit_value[p] * exits[-1]
        integrand = h * (integrand - parts.values[p] * total)
        C = np.concatenate([np.zeros((G, 1)), np.cumsum(integrand, axis=1)], axis=1)
        comp = C[g, obs.hi] - C[g, obs.lo]
        # the jump term at the row's observed exit
        k, pos = obs.kind, obs.pos
        has = k >= 0
        jump = np.zeros(c)
        own = np.where(k == problem.cause[p], mask[p][pos], 0.0)
        if problem.has_visit:
            own = np.where(k == E - 1, parts.visit_value[p][g, pos], own)
        jump[has] = (h[g, pos] * (own - parts.values[p][g, pos]))[has]
        out[:, p] = jump - comp
    if problem.has_visit:
        seen = np.flatnonzero(problem.visit_at >= 0)
        if seen.size:
            at = problem.visit_at[seen]
            weight = h[g[seen], problem.visit_grid[at]]
            predicted = parts.incidence[:, g[seen], at].T
            out[seen] += weight[:, None] * (problem.next_value[seen] - predicted)
    out *= problem.follow[:, None]
    return out, parts.start[g]

def walk_compressed(problem, initial, *, sigma, covariance, cutoff, norm="covariance", step=0.1,
                    max_steps=500, walk=True, n_jobs=1):
    reps, inv = groups(problem, initial)
    obs = Observed(problem)
    cp = sub(problem, reps)
    state = substate(initial, reps)
    sigma = np.where(sigma > 0, sigma, 1.0)
    metric = _metric(covariance, norm)
    parts, start = rows_from_classes(problem, obs, reps, inv, state)
    score = TG.score_of(problem, parts)
    statistic = float(np.max(np.abs(score) / sigma))
    converged = statistic <= cutoff
    steps = halvings = 0
    initial_step = step
    while walk and not converged and steps < max_steps and halvings < 2 * max_steps and step >= MIN_STEP:
        weighted = metric @ score
        length = float(np.sqrt(score @ weighted))
        if length == 0.0:
            break
        v = weighted / length
        ed, ld = TG.node_direction(cp, state, v)
        while step >= MIN_STEP and halvings < 2 * max_steps:
            with np.errstate(over="ignore", invalid="ignore", divide="ignore"):
                cand = TG.tilt(state, ed, ld, step)
                tp, ts = rows_from_classes(problem, obs, reps, inv, cand)
            trial = TG.score_of(problem, tp)
            tl = float(np.sqrt(trial @ metric @ trial))
            if np.isfinite(tl) and tl < length:
                state, parts, start, score = cand, tp, ts, trial
                steps += 1
                step = min(2.0 * step, initial_step)
                break
            step /= 2.0
            halvings += 1
        else:
            break
        converged = float(np.max(np.abs(score) / sigma)) <= cutoff
    return dict(state=state, parts=parts, start=start, steps=steps, halvings=halvings, reps=reps, inv=inv)

if __name__ == "__main__":
    rec = pickle.load(open(sys.argv[1], "rb"))
    for r in rec:
        p, s, kw = r["problem"], r["initial"], r["kw"]
        t0 = time.perf_counter()
        got = walk_compressed(p, s, **kw)
        secs = time.perf_counter() - t0
        G = got["reps"].size
        dp = np.max(np.abs(got["parts"] - r["parts"])) / max(np.max(np.abs(r["parts"])), 1e-300)
        ds = np.max(np.abs(got["start"] - r["start"]))
        fe = r["final"].exits
        de = np.max(np.abs(got["state"].exits[:, got["inv"]] - fe)) / np.max(np.abs(fe))
        dl = 0.0
        if fe is not None and r["final"].continuation is not None:
            fl = r["final"].continuation
            dl = np.max(np.abs(got["state"].continuation[:, got["inv"]] - fl)) / max(np.max(np.abs(fl)), 1e-300)
        print(f"walk={kw.get('walk', True)!s:5} c={p.size:4d} G={G:4d} steps {got['steps']}/{r['steps']} "
              f"halv {got['halvings']}/{r['halvings']} rel parts {dp:.1e} start {ds:.1e} "
              f"exits {de:.1e} lam {dl:.1e}  time {secs:.3f}s vs dense {r['secs']:.3f}s")
