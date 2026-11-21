"""K2d stage 1: show each witness control firing on the port (plan rev 3.1, Gates, "Controls fire").

Run from the cleverly-tmle K2d worktree, threads 1: python controls.py. Prints one JSON line per
control with its counts.
"""
import os
for v in ("OMP", "OPENBLAS", "MKL", "VECLIB_MAXIMUM", "NUMEXPR"):
    os.environ[f"{v}_NUM_THREADS"] = "1"
import json, sys
import numpy as np
from scipy.special import expit, softmax
from cleverly.learners import _l1_logistic as L

sys.path.insert(0, os.path.join(os.path.dirname(L.__file__), "..", "..", "..", "tests", "unit"))
import _l1_reference as R  # noqa: E402


def problem_of(x, y, w=None):
    labels = np.asarray(y)
    order = np.unique(labels)
    codes = np.searchsorted(order, labels).astype(np.int64)
    return L._Problem(np.asarray(x, float), codes, np.ones(labels.size) if w is None else w, order.size)


def show(name, **values):
    print(json.dumps({"control": name, **values}), flush=True)


# 1. Line search: from the intercept-only start, plant eight times the step to the solution (an
#    overshoot on a well-conditioned binary fixture). It halves, and the unit-step mutation
#    would raise the objective beyond the rounding allowance.
rng = np.random.default_rng(1)
x = rng.normal(size=(2000, 8))
y = rng.binomial(1, expit(x[:, 0] - 0.5 * x[:, 1]))
prob = problem_of(x, y)
lam = L._null_gradient(prob.z, prob.w, prob.y) * 0.05
point = L._Point(prob, *prob.null_start()).finish()
solution = L._newton(prob, point, lam, None)
istep = 8 * (solution.intercept - point.intercept)
cstep = 8 * (solution.coef - point.coef)
trial = L._line_search(prob, point, istep, cstep, lam)
size = float((trial.intercept[1] - point.intercept[1]) / istep[1])
unit = L._Point(prob, point.intercept + istep, point.coef + cstep)
show("line_search", accepted_size=size, halved=size < 1.0,
     unit_step_rise=unit.value(lam) - point.value(lam),
     allowance=L._ROUNDING * max(1.0, abs(point.value(lam))))

# 2. Strong rule: a fixture found by search (seed 191 of a Toeplitz design, p = 20) where the
#    sequential rule at the third grid value leaves out coordinate 6, active at the solution;
#    with the growth step disabled the path refuses.
rng = np.random.default_rng(191)
n, p = 1000, 20
rho = rng.uniform(0.5, 0.95)
cov = rho ** np.abs(np.subtract.outer(np.arange(p), np.arange(p)))
x = rng.multivariate_normal(np.zeros(p), cov, size=n)
beta = np.zeros(p); idx = rng.choice(p, 6, replace=False)
beta[idx] = rng.choice([-1, 1], 6) * rng.uniform(0.5, 3, 6)
y = rng.binomial(1, expit(x @ beta))
top = L.default_penalty_grid(x, y)[0]
grid = np.array([top, 0.2533346445033245 * top, 0.13572088082974532 * top])
prob = problem_of(x, y)
first = L._newton(prob, L._Point(prob, *prob.null_start()).finish(), float(grid[1]), float(grid[0]))
screened = L._working_set(first, 2 * grid[2] - grid[1])
second = L._newton(prob, first, float(grid[2]), float(grid[1]))
active = np.flatnonzero(second.coef[:, 1] != 0.0)
missed = sorted(set(active.tolist()) - set(screened.tolist()))
original = L._grow
L._grow = lambda work, point, penalty: work
try:
    mutated = L._newton(prob, first, float(grid[2]), float(grid[1]))
    try:
        L.penalty_path(x, y, None, grid)
        refused = False
    except L.L1ConvergenceError:
        refused = True
finally:
    L._grow = original
show("strong_rule", missed=missed, mutated_residual=mutated.residual(float(grid[2])),
     mutated_path_refuses=refused, tolerance=L.KKT_TOLERANCE)

# 3. Quadratic stop rule: on exit the model residual is at most its threshold, on binary,
#    three- and four-class paths. Counts exits above, and each mutation's exits above.
def model_exits(K, mutate=None, seed=3):
    rng = np.random.default_rng(seed)
    x = rng.normal(size=(3000, 6))
    if K == 2:
        y = rng.binomial(1, expit(x[:, 0] - x[:, 1]))
    else:
        eta = np.column_stack([np.zeros(3000)] + [(k * 0.4) * x[:, k] - 0.3 * x[:, (k + 1) % 6] for k in range(1, K)])
        pr = softmax(eta, axis=1); u = rng.random(3000)
        y = (u[:, None] > np.cumsum(pr, axis=1)).sum(axis=1)
    worst, above, exits = 0.0, 0, 0
    original_q, original_s = L._quadratic, L._sign_fixed
    if mutate is not None:
        L._sign_fixed = mutate
    def recording(hessian, gradient, start, penalized, penalty, threshold):
        nonlocal worst, above, exits
        step = original_q(hessian, gradient, start, penalized, penalty, threshold)
        r = L._model_residual(gradient + hessian @ step, start + step, penalized, penalty)
        exits += 1
        worst = max(worst, r / threshold)
        above += r > threshold
        return step
    L._quadratic = recording
    try:
        L.penalty_path(x, y, None, L.default_penalty_grid(x, y)[:-1])
    except L.L1ConvergenceError:
        pass
    finally:
        L._quadratic, L._sign_fixed = original_q, original_s
    return {"exits": exits, "above": int(above), "worst_ratio": worst}


def no_zero_check(hessian, gradient, start, step, penalized, penalty, threshold):
    values = start + step
    free = ~penalized | (values != 0.0)
    signs = np.where(penalized, np.sign(values), 0.0)
    trial = -start.copy(); trial[free] = 0.0
    right = -(gradient[free] + penalty * signs[free]) - hessian[np.ix_(free, ~free)] @ trial[~free]
    trial[free] = np.linalg.lstsq(hessian[np.ix_(free, free)], right, rcond=None)[0]
    return trial  # every check removed


def no_free_check(hessian, gradient, start, step, penalized, penalty, threshold):
    values = start + step
    free = ~penalized | (values != 0.0)
    signs = np.where(penalized, np.sign(values), 0.0)
    trial = -start.copy(); trial[free] = 0.0
    right = -(gradient[free] + penalty * signs[free]) - hessian[np.ix_(free, ~free)] @ trial[~free]
    trial[free] = np.linalg.lstsq(hessian[np.ix_(free, free)], right, rcond=None)[0]
    moved = start + trial
    if np.any(penalized[free] & (np.sign(moved[free]) != signs[free])):
        return None
    model = gradient + hessian @ trial
    zero = ~free
    if np.any(zero) and float(np.max(np.abs(model[zero]))) > penalty + threshold:
        return None
    return trial


for K in (2, 3, 4):
    show("quadratic_stop", K=K, shipped=model_exits(K), without_any_check=model_exits(K, no_zero_check),
         without_free_check=model_exits(K, no_free_check))

# The free-coordinate check: no path fixture found where it binds (seeds 0 to 39, K = 3 to 5), so
# its control is a constructed singular, inconsistent system with agreeing signs and no zeros.
H = np.array([[1.0, 1.0], [1.0, 1.0]]); g = np.array([-3.0, -2.0]); start = np.array([1.0, 1.0])
pen = np.array([True, True])
shipped = L._sign_fixed(H, g, start, np.zeros(2), pen, 0.5, 1e-12)
mutant = no_free_check(H, g, start, np.zeros(2), pen, 0.5, 1e-12)
show("free_check", shipped_rejects=shipped is None,
     mutant_model_residual=L._model_residual(g + H @ mutant, start + mutant, pen, 0.5))

# 4. Work guard: n-length column operations on a p = 20, n = 2,000 binary default-grid path.
rng = np.random.default_rng(4)
x = rng.normal(size=(2000, 20))
y = rng.binomial(1, expit(0.5 * x[:, 0] - 0.5 * x[:, 1] + 0.3 * x[:, 2]))
grid = L.default_penalty_grid(x, y)[:-1]
count = {"new": 0, "passes": 0}
p_cols = 20
init, fin, gram = L._Point.__init__, L._Point.finish, L._gram
def c_init(self, problem, intercept, coef):
    count["new"] += problem.p; count["passes"] += 1; init(self, problem, intercept, coef)
def c_finish(self):
    count["new"] += self.problem.p; count["passes"] += 1; return fin(self)
def c_gram(problem, point, columns):
    m = columns.shape[1] + 1; count["new"] += m * (m + 1) // 2; count["passes"] += 1; return gram(problem, point, columns)
L._Point.__init__, L._Point.finish, L._gram = c_init, c_finish, c_gram
try:
    L.penalty_path(x, y, None, grid)
finally:
    L._Point.__init__, L._Point.finish, L._gram = init, fin, gram
# The old solver: one per coordinate update or line in _cd_class, p per objective, KKT gradient
# and Hessian design column; counted with an instrumented copy of the reference's _cd_class.
old = {"ops": 0, "passes": 0}
ref_cd, ref_obj, ref_kkt, ref_h = R._cd_class, R._Problem.objective, R._Problem.kkt, R._hessian_parts
def cd_counted(problem, eta, intercept, coef, k, penalty):
    z, w, n = problem.z, problem.w, problem.n
    p = expit(eta[:, 1] - eta[:, 0]) if problem.binary else R._probabilities(eta)[:, k]
    target = problem.y[:, 1] if problem.binary else problem.y[:, k]
    curvature = np.clip(p * (1.0 - p), R._CURVATURE_FLOOR, None)
    v = w * curvature / n
    residual = (target - p) / curvature
    column_scale = (v[:, None] * z**2).sum(axis=0)
    old["ops"] += problem.p
    old["passes"] += 1
    for _ in range(R._MAX_SWEEPS):
        largest = 0.0
        shift = float(v @ residual) / float(np.sum(v))
        intercept[k] += shift
        residual -= shift
        largest = max(largest, abs(shift) * np.sqrt(float(np.sum(v))))
        for j in range(problem.p):
            if column_scale[j] <= 0.0:
                continue
            old["ops"] += 1
            old["passes"] += 1
            prev = coef[j, k]
            update = float(z[:, j] @ (v * residual)) + column_scale[j] * prev
            new = R._soft(update, penalty) / column_scale[j]
            if new != prev:
                old["ops"] += 1
                residual -= z[:, j] * (new - prev)
                coef[j, k] = new
                largest = max(largest, abs(new - prev) * np.sqrt(column_scale[j]))
        if largest < 1e-9:
            break
def obj_counted(self, intercept, coef, penalty):
    old["ops"] += self.p; old["passes"] += 1; return ref_obj(self, intercept, coef, penalty)
def kkt_counted(self, intercept, coef, penalty):
    old["ops"] += 2 * self.p; old["passes"] += 1; return ref_kkt(self, intercept, coef, penalty)
def h_counted(problem, intercept, coef, active):
    m = len(active) + 1; old["ops"] += problem.p + m * (m + 1) // 2; old["passes"] += 1; return ref_h(problem, intercept, coef, active)
R._cd_class, R._Problem.objective, R._Problem.kkt, R._hessian_parts = cd_counted, obj_counted, kkt_counted, h_counted
try:
    reference = R.penalty_path(x, y, None, grid)
finally:
    R._cd_class, R._Problem.objective, R._Problem.kkt, R._hessian_parts = ref_cd, ref_obj, ref_kkt, ref_h
plain = R.penalty_path(x, y, None, grid)
same = all(np.array_equal(a.coef, b.coef) for a, b in zip(reference, plain))
show("work_guard", unit="full-data passes (one evaluation over every row)", new_passes=count["passes"],
     bound=int(np.ceil(1.25 * count["passes"])), old_passes=old["passes"],
     old_over_bound=old["passes"] / (1.25 * count["passes"]),
     column_ops_new=count["new"], column_ops_old=old["ops"], instrumented_copy_bitwise=same)
