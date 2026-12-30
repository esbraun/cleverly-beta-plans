"""Three variances of one fitted-policy LTMLE on the same draws, against the error around its own target.

    python compare.py <rule> <clusters> <draws> <seed> [<effect>] [ic]

With `ic` the jackknives are skipped, for the SD and the influence-curve coverage of many samples.

Arms: `ic` the influence curve; `again` the jackknife of main, which calls the fitting step in every
refit; `held` the jackknife whose refits keep the policy each fold of the full fit got.
The target of a draw is the exact fold average (1/V) sum_v Phi(P0, d_v) of the policies that draw's folds got.
Rules: best (everybody to the arm with the larger adjusted mean), top30 (treat W above the training 70% point),
blip (treat where a fitted linear effect is positive), fixed (a constant policy: the control).
"""
import os; os.environ.setdefault("OMP_NUM_THREADS", "1")
import json, sys, warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
from scipy.stats import norm, t as student
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly.interventions import FittedPolicy, ModifiedPolicy
from cleverly.longitudinal import LTMLE, DynamicRegimen
from cleverly.longitudinal import regimen as R

rule, J, draws, seed = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
b0 = float(sys.argv[5]) if len(sys.argv) > 5 else 0.3
only_ic = "ic" in sys.argv[6:]
B1, m, V = 0.5, 20, 5
expit = lambda x: 1 / (1 + np.exp(-x))


def draw(rng):
    n = J * m; g = np.repeat(np.arange(J), m)
    u, v = rng.normal(0, .4, J)[g], rng.normal(0, .3, J)[g]
    W = rng.normal(0, 1, n)
    A1 = rng.binomial(1, expit(.5 * W)); L2 = .3 * W + .4 * A1 + v + rng.normal(0, 1, n)
    A2 = rng.binomial(1, expit(.4 * L2 - .2 * W))
    Y = A2 * (b0 + B1 * W) + .5 * W + .3 * L2 + u + rng.normal(0, 1, n)
    return pd.DataFrame(dict(id=g, W=W, A1=A1, L2=L2, A2=A2, Y=Y))


def cut(name, c, sign=1.0):
    p = ModifiedPolicy(name, policy_kind="known", apply=lambda a, h: (sign * np.asarray(h["W"]) > sign * c).astype(float))
    object.__setattr__(p, "_cut", (c, sign)); return p


def step(f):
    if rule == "fixed": return cut("f", 0.2)
    if rule == "top30": return cut("t", float(np.quantile(f.W, .7)))
    X = np.column_stack([np.ones(len(f)), f.A2, f.A2 * f.W, f.W, f.L2]).astype(float); y = f.Y.to_numpy(float)
    if rule == "best":
        b = np.linalg.lstsq(X[:, [0, 1, 3, 4]], y, rcond=None)[0]
        return cut("b", -1e9 if b[1] > 0 else 1e9)
    b = np.linalg.lstsq(X, y, rcond=None)[0]
    return cut("l", -b[1] / b[2], float(np.sign(b[2])))


def value(c, s):  # Phi(P0, 1(sW > sc)); E[natural part] = .3 * .4 * E[expit(.5 W)] = .06
    return .06 + (b0 * norm.sf(c) + B1 * norm.pdf(c) if s > 0 else b0 * norm.cdf(c) - B1 * norm.pdf(c))


cuts, hold, got = {}, [False], {}
plain, run = R.fit_policy, LTMLE._jackknife


def fit_policy(fitted, frame, fold):
    if hold[0]: return got[fold]
    before = len(calls); out = plain(fitted, frame, fold)
    if not inside[0]: got[fold] = out; cuts[fold] = calls[before]
    return out


calls, inside, both = [], [False], {}
def counted(f):
    p = step(f); calls.append(p._cut); return p
def jackknife(self, data, estimates, *rest):
    if only_ic: return estimates
    inside[0] = True
    for name, flag in (("again", False), ("held", True)):
        hold[0] = flag; both[name] = next(iter(run(self, data, dict(estimates), *rest).values()))
    hold[0] = inside[0] = False
    return estimates
R.fit_policy, LTMLE._jackknife = fit_policy, jackknife

rng = np.random.default_rng([seed, J]); keep = ModifiedPolicy("keep", apply=lambda a, h: np.asarray(a), policy_kind="known")
rows = []
for _ in range(draws):
    d = draw(rng)
    r = LTMLE([DynamicRegimen("q", (keep, FittedPolicy("rule", fit=counted, target="fold_average")))],
              outcome_learner=LinearRegression(), pseudo_learner=LinearRegression(), treatment_learner=LogisticRegression(C=1e6),
              n_folds=V, q_bounds=(-12., 12.), random_state=0, simultaneous=False, cluster_variance="jackknife",
              ).fit(d, outcome="Y", treatment=["A1", "A2"], baseline=["W"], time_varying=[[], ["L2"]], id="id")
    e = next(iter(r.estimates.values())); truth = np.mean([value(*cuts[k]) for k in cuts])
    pair = [both.get(k) for k in ("again", "held")]
    rows.append((e.psi - truth, e.std_error, *[p.std_error if p else 0 for p in pair], truth,
                 *[len(p.jackknife.failed_refits) if p else 0 for p in pair]))
print(json.dumps(dict(rule=rule, J=J, b0=b0, seed=seed, rows=rows)))
