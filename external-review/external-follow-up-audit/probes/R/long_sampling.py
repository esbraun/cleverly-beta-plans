"""Excluded feasibility pilot. See R-long-sampling.md before use. No main dispatch."""
from collections import Counter
from itertools import product
import json
import math
import resource
import sys
from time import monotonic
import warnings

import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression, LogisticRegression

from cleverly import Repeated
from cleverly.exceptions import CapabilityError, CleverlyError
from cleverly.learners import GLM
from cleverly.longitudinal import LTMLE, SDR, StructuralNestedMean


def emit(kind, **values):
    print(json.dumps(dict(kind=kind, **values), allow_nan=False), flush=True)


def expit(x):
    return 1 / (1 + np.exp(-x))


def quadratures():
    # Two distinct quadratures for standard-normal expectations.
    w, p = np.polynomial.hermite_e.hermegauss(96)
    yield w, p / p.sum()
    x, q = np.polynomial.legendre.leggauss(48)
    w = np.concatenate([x + j for j in range(-9, 10, 2)])
    yield w, np.tile(q, 10) * np.exp(-w**2 / 2) / math.sqrt(2 * math.pi)


def exhaustive(a, w, p, lag=.9):
    mass = total = 0.
    for path in product((0, 1), repeat=10):
        prob = np.ones_like(w)
        prev = 0
        for t in range(5):
            y = path[2*t - 1] if t else 0
            l, now = path[2*t:2*t + 2]
            prob *= expit((2*l - 1) * (.3*w + .6*y - .4*prev - .2))
            prob *= expit((2*now - 1) * (-.5 + .8*a + .5*l + lag*y + .3*w))
            prev = a
        weight = float(prob @ p)
        mass += weight
        total += path[-1]*weight
    assert abs(mass - 1) < 1e-11
    return total


def recursion(a, w, p):
    prior = np.zeros_like(w)
    for t in range(5):
        transition = []
        for y in [0, 1]:
            pl = expit(.3*w + .6*y - .2 - (.4*a if t else 0))
            z = .3*w + .8*a + .9*y
            transition.append(pl*expit(z) + (1-pl)*expit(z-.5))
        prior = (1-prior)*transition[0] + prior*transition[1]
    return float(prior @ p)


def rare_probability(w, p):
    # W and the L2 innovation are independent standard normals.
    l = w[:, None] + 1 + w[None, :]
    return float((p * expit(w)) @ expit(-.5*l - 6.4) @ p)


def tail(p):
    # Binomial masses, computed upwards without subtracting a nearly unit CDF.
    probs = np.zeros(2001)
    probs[0] = (1-p)**2000
    for k in range(1, 2001):
        probs[k] = probs[k-1] * (2001-k)/k * p/(1-p)
    assert abs(probs.sum()-1) < 1e-11
    return probs[6:]


SN_KEYS = ("blip[A1:1:intercept]", "blip[A2:1:A1]", "blip[A2:1:intercept]",
           "ate_regimen[a vs n]")


def truths():
    h, q = quadratures()
    means = [exhaustive(a, *h) for a in (0, 1)]
    other = [recursion(a, *q) for a in (0, 1)]
    wrong = exhaustive(0, *h, lag=0)
    assert max(abs(x-y) for x, y in zip(means, other)) < 1e-11
    assert abs(wrong-means[0]) > .01
    x164 = dict(never=means[0], always=means[1], contrast=means[1]-means[0])
    # Fixed-noise potential outcomes. Check both intercepts, the interaction
    # and the regime contrast using all four treatment combinations.
    for w, u, v in ((0., 0., 0.), (-1., 2., -.7), (2., -.5, 1.)):
        def outcome(a, b):
            return w + (w + a + u) + a + (.5 + .7*a)*b + v
        y00, y01, y10, y11 = (outcome(a, b) for a, b in product([0, 1], repeat=2))
        target = [y10-y00, (y11-y10)-(y01-y00), y01-y00, y11-y00]
        assert np.allclose(target, [2., .7, .5, 3.2], atol=1e-13, rtol=0)
    p, check = rare_probability(*h), rare_probability(*q)
    assert abs(p-check) < 1e-14
    prob = tail(p)
    assert abs(prob.sum() - tail(check).sum()) < 1e-12
    emit("truth", x164=x164, via_recursion=other, no_lag=wrong,
         x165=dict(zip(SN_KEYS, target)), rare=p, rare_check=check,
         prob_eligible_upper=float(prob.sum()), conditional_k6=float(prob[0]/prob.sum()))
    return prob / prob.sum()


def reading(e):
    shown = bool(e.supplies_inference)
    se, (lo, hi) = e.plugin_std_error, e.plugin_interval
    if shown:
        assert (e.std_error, *e.ci) == (se, lo, hi)
    else:
        for field in ("ci", "std_error"):
            try:
                getattr(e, field)
            except CapabilityError:
                continue
            raise AssertionError((field, e.inference))
    assert se > 0 and lo < hi
    curve = np.asarray(e.influence_curve, float)
    squares = (curve - curve.mean())**2
    rel_sd = float(squares.std() / squares.mean() / np.sqrt(curve.size))
    return dict(psi=float(e.psi), plugin=[float(se), float(lo), float(hi)],
                issued=shown, status=str(e.inference), scale=str(e.interval_scale),
                label=e.support.label, row=e.support.row, reason=e.support.reason,
                variance_rel_sd=rel_sd)


def capture(info, start, fit, extract):
    with warnings.catch_warnings(record=True) as seen:
        warnings.simplefilter("always")
        try:
            res = fit()
        except CleverlyError as exc:
            row = dict(refusal=type(exc).__name__, message=str(exc)[:800])
        else:
            row = extract(res)
    categories = Counter(w.category.__name__ for w in seen)
    sample = {w.category.__name__: str(w.message)[:500] for w in seen}
    emit("attempt", **info, **row, warnings=categories, messages=sample,
         seconds=monotonic()-start, rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
    return row


# X165 r04b. The ordinary branch keeps the exact order of draws.
def sn_history(rng, n, c):
    w = rng.normal(size=n)
    a = rng.binomial(1, expit(w))
    l = w + a + rng.normal(size=n)
    b = rng.binomial(1, expit(.5*l + c*a))
    return pd.DataFrame(dict(W=w, A1=a, L2=l, A2=b))


def sn_frame(seed, case, prob):
    rng = np.random.default_rng(seed)
    if case in ("weak", "milder", "dense"):
        f = sn_history(rng, 2000, {"weak": 6.4, "milder": 4., "dense": 0.}[case])
    else:
        k = int(rng.choice(np.arange(6, 2001), p=prob)) if case == "tail" else int(case)
        # The sequences of hits and misses of an iid sample are conditionally
        # independent given the indicator sequence. Keep initial segments only.
        hits, rest = [], []
        for _ in range(100):
            batch = sn_history(rng, 8192, 6.4)
            rare = (batch.A1 == 1) & (batch.A2 == 0)
            hits.append(batch[rare])
            rest.append(batch[~rare])
            if sum(map(len, hits)) >= k and sum(map(len, rest)) >= 2000-k:
                break
        else:
            raise RuntimeError("conditional sampling guard")
        f = pd.concat([pd.concat(hits).iloc[:k], pd.concat(rest).iloc[:2000-k]])
        f = f.iloc[rng.permutation(2000)].reset_index(drop=True)
        assert int(((f.A1 == 1) & (f.A2 == 0)).sum()) == k
    f["Y"] = (f.W + f.L2 + f.A1 + (.5 + .7*f.A1)*f.A2 + rng.normal(size=2000))
    return f


def sn_attempt(case, seed, fit_seed, prob):
    start = monotonic()
    f = sn_frame(seed, case, prob)
    counts = [int(((f.A1 == a) & (f.A2 == b)).sum()) for a,b in product([0,1], repeat=2)]
    def information(a, b):
        return a*b / (a+b) if a+b else 0.
    floor = min(information(*counts[:2]), information(*counts[2:]),
                information(sum(counts[:2]), sum(counts[2:])))
    def fit():
        return StructuralNestedMean(
            {"a": 1, "n": 0}, reference="n", blip_features={1: [], 2: ["A1"]},
            outcome_learner=GLM(), treatment_learner=GLM(family="binomial"),
            n_folds=5, random_state=fit_seed).fit(
                f, outcome="Y", treatment=["A1","A2"], baseline=["W"],
                time_varying=[[],["L2"]], family="gaussian")
    info = dict(row="X165", case=case, seed=seed, fit_seed=fit_seed, n=len(f),
                counts=counts, k=counts[2], information=floor)
    def extract(res):
        return dict(estimates={k: reading(res.estimates[k]) for k in SN_KEYS})
    return capture(info, start, fit, extract)


# X164 A1 and q05. Dense controls change only treatment. Rare is the
# near-violation mechanism, evaluated independently of the registered driver.
LAWS = {"a1": (-.2, -.3, .1), "always": (1.8, -.3, 0.),
        "never": (-2.6, -.3, 0.), "rare": (.6, -.6, .06)}


def panel(n, seed, law):
    rng = np.random.default_rng(seed)
    w = rng.standard_normal(n)
    y, a = np.zeros(n), np.zeros(n)
    alive = np.ones(n, bool)
    cols = {"W": w}
    intercept, slope, bound = LAWS[law]
    names = {law: int(law == "always")} if law in ("always", "never") else {"always": 1, "never": 0}
    follower = {r: alive.copy() for r in names}
    prob = {r: np.ones(n) for r in names}
    for t in range(1, 6):
        l = rng.binomial(1, expit(.3*w + .6*y - .4*a - .2)).astype(float)
        g = np.clip(expit(intercept + .5*l + .4*a + slope*w), bound, 1-bound)
        a = rng.binomial(1, g).astype(float)
        y = rng.binomial(1, expit(-.5 + .8*a + .5*l + .9*y + .3*w)).astype(float)
        cols[f"L{t}"] = np.where(alive, l, np.nan)
        cols[f"A{t}"] = np.where(alive, a, np.nan)
        retain = 1 - expit(-3 + .5*l)
        alive &= rng.binomial(1, retain).astype(bool)
        cols[f"C{t}"] = alive.astype(float)
        cols[f"Y{t}"] = np.where(alive, y, np.nan)
        for r, level in names.items():
            follower[r] &= alive & (a == level)
            prob[r] *= retain * (g if level else 1-g)
    history = {}
    for r in names:
        ps = prob[r][follower[r]]
        history[r] = dict(n=len(ps), max_weight=float(1/ps.min()) if len(ps) else None,
                          below01=float(np.mean(ps < .01)) if len(ps) else None)
    return pd.DataFrame(cols), names, history


def clipping(fit):
    shares, mins, bounded = [], [], []
    for node in fit.scored_nodes:
        select = node.trained_on
        raw = fit.cumulative[select, node.time-1]
        before = fit.cumulative_unbounded[select, node.time-1]
        if len(raw):
            shares.append(float(np.mean(raw != before)))
            mins.append(float(before.min()))
            bounded.append(float(raw.min()))
    return dict(max_share=max(shares), min_raw=min(mins), min_bounded=min(bounded))


def panel_attempt(law, n, seed, folds, method, arm):
    start = monotonic()
    frame, regimens, history = panel(n, seed, law)
    rate = min(.01, float(5 / (np.sqrt(n)*np.log(n))))
    lower = dict(auto=rate, explicit=rate, old=.01, small=1e-6)[arm]
    kw = {} if arm == "auto" else {"g_bounds": (lower, 1.)}
    if len(regimens) == 2:
        kw["reference"] = "never"
    def fit():
        return method(regimens, n_folds=folds, outcome_learner=LogisticRegression(max_iter=1000),
                      treatment_learner=LogisticRegression(max_iter=1000),
                      pseudo_learner=LinearRegression(), censoring_learner=LogisticRegression(max_iter=1000),
                      random_state=seed, simultaneous=False, **kw).fit(
                          frame, outcome=Repeated([f"Y{t}" for t in range(1, 6)]),
                          treatment=[f"A{t}" for t in range(1, 6)], baseline=["W"],
                          time_varying=[[f"L{t}"] for t in range(1, 6)],
                          censoring=[f"C{t}" for t in range(1, 6)])
    def extract(res):
        resolved = list(map(float, res.config.g_bounds))
        assert abs(resolved[0]-lower) < 1e-15 and resolved[1] == 1.
        assert (res.config.g_bounds_spec == "auto") == (arm == "auto")
        names = {r: f"ey_regimen[{r} @ t=5]" for r in regimens}
        if len(names) == 2:
            names["contrast"] = "ate_regimen[always vs never @ t=5]"
        return dict(estimates={k: reading(res.estimates[key]) for k,key in names.items()},
                    resolved=resolved, clipping={r: clipping(res.fits[f"{r} @ t=5"]) for r in regimens})
    info = dict(row="X164", law=law, seed=seed, n=n, folds=folds, method=method.__name__,
                arm=arm, followers=history)
    return capture(info, start, fit, extract)


# Entries are in seed order. Each method/fold pair uses the same rows.
GRID = [
    ("always", 2000, ("auto", "old")),
    ("never", 2000, ("auto", "old")),
    ("a1", 2000, ("auto", "old")),
    ("a1", 8000, ("auto", "old", "explicit")),
    ("rare", 8000, ("auto", "old")),
    ("a1", 32000, ("auto", "old", "small")),
    ("a1", 128000, ("auto", "old")),
]


def pilot():
    start = monotonic()
    conditional = truths()
    trials = 0
    for j, case in enumerate(("weak", "tail", "milder", "dense", "5", "6")):
        for i in range(8):
            sn_attempt(case, 8165000 + 100*j + i, 9165000 + 100*j + i, conditional)
            trials += 1
    for j, (law, n, arms) in enumerate(GRID):
        for i in range(2):
            for method, folds in product((LTMLE, SDR), (1, 5)):
                base = None
                for arm in arms:
                    row = panel_attempt(law, n, 8164000 + 100*j + i, folds, method, arm)
                    trials += 1
                    if arm == "auto":
                        base = row
                    elif arm == "explicit" or n == 2000:
                        if "estimates" in base and "estimates" in row:
                            for key, ref in base["estimates"].items():
                                comp = row["estimates"][key]
                                assert [ref["psi"], *ref["plugin"]] == [comp["psi"], *comp["plugin"]]
    assert trials == 176
    emit("complete", attempts=trials, seconds=monotonic()-start)


if __name__ == "__main__":
    if sys.argv[1:] != ["pilot"] or not __debug__:
        raise SystemExit(64)
    pilot()
