"""B3: the studentized bootstrap band when resamples lose the rule's last event.

band_sim.py <mode off|drop|iter> <rule event risk> <first seed> <datasets> <draws>. One visit, 400 rows, control risk .2 off the rule.
Prints one JSON line per sample with the critical value of each reading of a draw whose standard error is 0:
plan = drop the draw, inf = count it as an infinite deviation, member = leave out only that member."""
import json, os, sys
from helpers import *
from sklearn.tree import DecisionTreeClassifier

mode, p, seed0, reps, B = sys.argv[1], float(sys.argv[2]), *map(int, sys.argv[3:6])
os.environ["X347"] = "off" if mode == "iter" else mode
kw = dict(survival_model="iterated_mean", targeting=None) if mode == "iter" else {}


def crit(T, rows=None):
    T = np.sort(T); k = int(np.ceil(.95 * (T.size + 1)))
    return float(T[k - 1]) if 0 < k <= T.size else float("nan")


for s in range(seed0, seed0 + reps):
    g = np.random.default_rng(s); n = 400; w = np.repeat([0, 1], n // 2); a = g.integers(0, 2, n)
    y = (g.random(n) < np.where(a == w, p, .2)).astype(int); ev = int(y[a == w].sum())
    if not ev: continue
    d = pd.DataFrame(dict(W=w, A=a, Y1=y)); o = dict(learner=DecisionTreeClassifier(max_depth=2), n_bootstrap=B, simultaneous=True)
    r = ltmle({"rule": rule, "ctl": 0}, "ctl", [1], **o, **kw).fit(d, outcome=["Y1"], treatment="A", baseline=["W"])
    names = [k for k, e in r.estimates.items()]
    psi = np.array([r.estimates[k].psi for k in names]); se = np.array([r.estimates[k].plugin_std_error for k in names])
    dr = np.column_stack([r.bootstrap.draws[k] for k in names]); sd = np.column_stack([r.bootstrap.std_errors[k] for k in names])
    zero = ~(sd > 1e-12); T = np.abs(dr - psi) / np.where(zero, np.nan, sd); bad = zero.any(axis=1)
    c = dict(plan=crit(T[~bad].max(axis=1)), inf=crit(np.where(bad, np.inf, np.nanmax(T, axis=1))), member=crit(np.nanmax(T, axis=1)))
    truth = np.array([p, (.2 + p) / 2, p - (.2 + p) / 2]); dev = np.abs(psi - truth) / se
    mult = getattr(getattr(r, "simultaneous", None), "critical_value", None)
    print(json.dumps(dict(s=s, ev=ev, bad=int(bad.sum()), empty=float((dr[:, 0] < 6e-4).mean()), lib=None if r.bootstrap_band is None else r.bootstrap_band.critical_value, used=None if r.bootstrap_band is None else r.bootstrap_band.n_replicates, dev=dev.round(3).tolist(), maxT_other=np.nanmax(np.where([False, True, True], T, np.nan)[bad], initial=0).round(2) if bad.any() else 0, mult=mult, **c)), flush=True)
