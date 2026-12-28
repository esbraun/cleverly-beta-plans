"""Harm and cost of the sharper shift of a contrast whose two policies share empty histories.

    python shared.py CASE LAW N SAMPLES

CASE late: `late_start`-like law with three visits, nobody starts late; both policies do, with the shares of PAIRS.
LAW gives the effect of a late start that the data cannot show.  Prints, by pair, the share of samples
the sum of absolute values withholds, the share the sharper shift withholds, and the coverage of
the contrast's plug-in interval in all samples and in those the sharper shift newly shows.
"""
import sys, warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly.interventions import Stochastic
from cleverly.longitudinal import LTMLE, SDR, DynamicRegimen
from cleverly.inference.unseen_history import UnseenShift
EXPIT = lambda x: 1 / (1 + np.exp(-x)); K = 3
PAIRS = [(.3, .3, .5, .9), (.3, .25, .5, .5), (.3, .15, .5, .5), (.05, .04, .5, .5), (.3, .0, .5, .5), (.1, .2, .9, .5), (.02, .02, .5, .9), (.03, .02, .5, .8), (.01, .01, .5, .9)]
def density(first, late, t, a_prev): return np.where(a_prev == 1, .8, late) if t > 1 else np.full(len(a_prev), first)
def outcome(w, first, last, effect): return EXPIT(-1. + .5 * w + np.where(first == 1, -.6, effect) * last)
def draw(n, seed, effect):
    g = np.random.default_rng(seed); w = g.integers(0, 2, n).astype(float); a1 = (g.random(n) < EXPIT(-.2 + .4 * w)) * 1.; a2 = np.where(a1 == 1, g.random(n) < .8, a1) * 1.; a3 = np.where(a2 == 1, g.random(n) < .8, 0.) * 1.
    return pd.DataFrame(dict(W=w, A1=a1, A2=a2, A3=a3, Y=(g.random(n) < outcome(w, a1, a3, effect)) * 1.))
def truth(first, late, effect):   # late start only at visit 3
    out = 0.
    for w in (0., 1.):
        for a1 in (0, 1):
            for a2 in (0, 1):
                for a3 in (0, 1):
                    p = (first if a1 else 1 - first); q2 = .8 if a1 else 0.; q3 = .8 if a2 else late; p *= (q2 if a2 else 1 - q2) * (q3 if a3 else 1 - q3); out += .5 * p * outcome(w, a1, a3, effect)
    return out
def plan(first, late, name):
    def at(t):
        def f(h):
            prev = np.asarray(h[f"A{t-1}"]) if t > 1 else np.zeros(len(h)); p = np.full(len(h), first) if t == 1 else np.where(prev == 1, .8, 0. if t == 2 else late); return np.column_stack([1 - p, p])
        return Stochastic(f, f"{name}{t}", density_kind="known")
    return DynamicRegimen(name, tuple(at(t) for t in (1, 2, 3)))
def one(n, seed, effect, pair, kind):
    l1, l2, f1, f2 = pair; lr = lambda: LogisticRegression(C=np.inf, max_iter=1000)
    fit = (SDR if kind == "sdr" else LTMLE)({"one": plan(f1, l1, "one"), "two": plan(f2, l2, "two")}, reference="two", outcome_learner=lr(), pseudo_learner=LinearRegression(), treatment_learner=lr(), censoring_learner=lr(), random_state=0, n_folds=5 if kind == "cv" else 1, simultaneous=False).fit(draw(n, seed, effect), outcome="Y", treatment=["A1", "A2", "A3"], baseline=["W"])
    e = next(v for k, v in fit.estimates.items() if k.startswith("ate")); u = e.unseen; se = e.plugin_std_error; t = truth(f1, l1, effect) - truth(f2, l2, effect)
    old = float(np.abs(u.gradient) @ u.record.shifts) / se if u else 0.; new = u.shift / se if u else 0.
    return dict(pair=str(pair), kind=kind, effect=effect, old=old, new=new, bias=(e.psi - t) / se, cover=abs(e.psi - t) <= 1.96 * se)
if __name__ == "__main__":
    n, S = int(sys.argv[1]), int(sys.argv[2]); kinds = sys.argv[3].split(",")
    R = pd.DataFrame([one(n, s, eff, p, k) for k in kinds for eff in (-.6, 1.5) for p in (PAIRS[-3:] if sys.argv[4:] else PAIRS) for s in range(S)])
    R["held_old"] = R.old >= .5; R["held_new"] = R.new >= .5; R["freed"] = R.held_old & ~R.held_new
    G = R.groupby(["kind", "effect", "pair"]); T = G[["old", "new", "held_old", "held_new", "bias", "cover"]].mean(); T["freed"] = G.freed.sum(); T["cover_freed"] = R[R.freed].groupby(["kind", "effect", "pair"]).cover.mean(); T["bias_freed"] = R[R.freed].groupby(["kind", "effect", "pair"]).bias.mean(); print("n", n, T.round(2).to_string())
