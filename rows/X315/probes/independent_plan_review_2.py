"""Probe for rows/X315/independent-plan-review-2.md. Development only, no registered stream.

A prototype of plan rev 6 section 3, written from the plan text, patched into cleverly-tmle
codex/x315-variance @ 19982e5de59. Needs pandas and pyarrow. Run with the library checkout first:
    python independent_plan_review_2.py CHECKOUT run LAW SEED DRAWS RULES out.csv
    python independent_plan_review_2.py CHECKOUT read out.csv [more.csv ...]

LAW    cc1, cc3 (case-control design I), ovb (binary_unbalanced ATC), multi, two (case-cohort,
       declared sampling), gap, gap_right, weighted (laws 23, 24, 22), s25, s26 (laws 25, 26)
RULES  comma list, 20 first: 20, P (the plan), F (P without the exposure floor), rev3 (the shipped
       branch), N (a sketch that corrects each level's reciprocal noise and merges nothing)
"""

import glob
import importlib
import sys
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import norm
from sklearn.base import BaseEstimator, ClassifierMixin, RegressorMixin
from sklearn.linear_model import LinearRegression

from cleverly.estimators import TMLE

sys.path[:0] = [sys.argv[1], str(Path(__file__).parent)]
cal = importlib.import_module("cleverly.estimators._propensity_calibration")
tmle = importlib.import_module("cleverly.estimators.tmle")
shipped = tmle.variance_mechanism
import independent_plan_review as first  # noqa: E402  (it patches the same symbol)

C = np.sqrt(0.92)
POOL = 160
state = {"rule": "P", "mechanism": None, "branch": None}


def level_stats(shape, y, w, ids):
    size = int(ids.max()) + 1
    mass = np.bincount(ids, weights=w, minlength=size)
    z = y / shape
    T = np.bincount(ids, weights=w * z, minlength=size) / mass
    a = w / mass[ids]
    worst = np.zeros(size)
    np.maximum.at(worst, ids, a)
    b = np.where(a < 0.5, a * a / np.where(a < 0.5, 1 - 2 * a, 1), 0.0)
    v = np.bincount(ids, weights=b * (z - T[ids]) ** 2, minlength=size)
    v = np.minimum(v / (1 + np.bincount(ids, weights=b, minlength=size)), T * T / 20)
    count = np.bincount(ids, weights=(y == 1) & (w > 0), minlength=size).astype(int)
    rate = np.bincount(ids, weights=w * y, minlength=size) / mass
    return mass, T, v, count, rate, worst < 0.5


def admissible(lo, hi, stats):
    """Whether fine levels lo..hi-1 may form one union (plan §3 step 3)."""
    mass, T, v, count, _, ok = (s[lo:hi] for s in stats)
    if not ok.all():
        return False
    left = np.cumsum(count)[:-1]
    if ((left >= POOL) & (count.sum() - left >= POOL)).any():
        return False
    k = hi - lo
    M, S, V = (np.r_[0.0, np.cumsum(x)] for x in (mass, mass * T, mass**2 * v))
    for i in range(k):
        for j in range(i + 1, k + 1):
            if j - i == k:
                continue
            ma, mb = M[j] - M[i], M[k] - (M[j] - M[i])
            ta, tb = (S[j] - S[i]) / ma, (S[k] - S[j] + S[i]) / mb
            va, vb = (V[j] - V[i]) / ma**2, (V[k] - V[j] + V[i]) / mb**2
            if (ta - tb) ** 2 > 2 * (va + vb):
                return False
    return True


def unions(stats):
    mass, _, _, count, rate, _ = stats
    blocks = [(i, i + 1) for i in range(len(mass))]

    def summary(block):
        s = slice(*block)
        return mass[s].sum(), (mass[s] * rate[s]).sum() / mass[s].sum(), count[s].sum()

    i = 0
    while i < len(blocks):
        if summary(blocks[i])[2] >= POOL:
            i += 1
            continue
        options = []
        for side, at in ((0, i - 1), (1, i)):
            if at < 0 or at + 1 >= len(blocks):
                continue
            if admissible(blocks[at][0], blocks[at + 1][1], stats):
                (ma, ra, _), (mb, rb, _) = summary(blocks[at]), summary(blocks[at + 1])
                options.append((ma * mb / (ma + mb) * (ra - rb) ** 2, side, at))
        if not options:
            i += 1
            continue
        at = min(options)[2]
        blocks[at : at + 2] = [(blocks[at][0], blocks[at + 1][1])]
        i = max(at - 1, 0)
    return blocks


def project(A, t, target, lower):
    lo, hi = np.maximum(np.minimum(t, target), lower), np.maximum(t, target)
    lo = np.minimum(lo, hi)
    total = (A * t).sum()
    points = np.unique(np.r_[lo, hi])
    values = np.array([(A * np.clip(p, lo, hi)).sum() for p in points])
    if total <= values[0]:
        tau = points[0]
    elif total >= values[-1]:
        tau = points[-1]
    else:
        k = np.searchsorted(values, total, side="left")
        gap = values[k] - values[k - 1]
        tau = points[k - 1] + (total - values[k - 1]) / gap * (points[k] - points[k - 1])
    return np.clip(tau, lo, hi)


def arm_values(raw, shape, y, w, ids, bounds, delta, floor):
    """Variance propensity of one marginal arm or pair orientation, and whether it moved."""
    stats = level_stats(shape, y, w, ids)
    base = cal._truncated(cal.level_rescaled(shape, y, w, ids), bounds)
    out = base.copy()
    if state["rule"] == "N":  # sketch: correct each level's reciprocal noise, no merging
        size = len(stats[0])
        x = np.where(y == 1, w / shape, 0.0)
        s1, s2, s3 = (np.bincount(ids, weights=x**p, minlength=size) for p in (1, 2, 3))
        rel = np.clip((3 * s2 / s1**2 - 2 * s3 / (s1 * s2)) * (1 - stats[4]), 0, None)
        h = np.maximum(1 / np.sqrt(1 + rel), C)
        return base, cal._truncated(1 / (delta + (1 / base - delta) * h[ids]), bounds), True
    top = 1 / cal._BELOW_ONE if bounds is None else 1 / bounds[1]
    mass, T = stats[0], stats[1]
    moved = False
    for lo, hi in unions(stats):
        if hi - lo == 1:
            continue
        moved = True
        t, A = 1 / T[lo:hi], mass[lo:hi] * T[lo:hi]
        target = mass[lo:hi].sum() / A.sum()
        lower = np.zeros(hi - lo)
        if floor:
            for k in range(lo, hi):
                own = (ids == k) & (y == 1) & (w > 0)
                need = delta + (C + 1e-12) * (1 / base[own] - delta)
                live = need > top
                if live.any():
                    lower[k - lo] = (shape[own][live] * need[live]).max()
        z = project(A, t, target, lower)
        if abs((A * z).sum() - mass[lo:hi].sum()) > 1e-8 * mass[lo:hi].sum():
            raise ValueError("balance")
        for k in range(lo, hi):
            rows = ids == k
            out[rows] = cal._truncated(shape[rows] / z[k - lo], bounds)
    return base, out, moved


def mechanism(raw, mean_shape, cond_shape, columns, w, reference, k_min, auto, mb, cb, floor):
    n, k = raw.shape
    base = [np.empty((n, k)), np.zeros((n, k))]
    prop = [np.empty((n, k)), np.zeros((n, k))]
    eligible, moved = True, False
    for a in range(k):
        own = columns == a
        y = own.astype(float)
        _, ids = cal.calibrate(raw[:, a], y, w, k_min)
        eligible &= cal._can_pool(y, w, ids)
        if not eligible:
            return None
        base[0][:, a], prop[0][:, a], m = arm_values(
            raw[:, a], mean_shape[:, a], y, w, ids, mb, 0, floor)
        moved |= m
        for b in range(k):
            if a == b:
                continue
            pair, score, shape, ind = cal._pair_inputs(raw, cond_shape, a, b, columns)
            _, ids2 = cal.calibrate(score, ind, w[pair], k_min)
            eligible &= cal._can_pool(ind, w[pair], ids2)
            if not eligible:
                return None
            old, new, m = arm_values(score, shape, ind, w[pair], ids2, cb, 1, floor)
            base[1][own, b] = 1 / old[ind == 1] - 1
            prop[1][own, b] = 1 / new[ind == 1] - 1
            moved |= m
    if not moved:
        return None
    rows = np.arange(n)

    def enc(x, ref):
        ratio = float(np.max(1 / x[0][rows, columns])) * auto
        return cal._encode(x[0], x[1], x[1][:, ref], columns, ref, ratio)

    for ref in range(k):
        if not cal._same_support(enc(base, ref), enc(prop, ref), columns, w, ref):
            return None
    return enc(prop, reference)


def patched(*args, **kwargs):
    guard = kwargs.pop("guard", False)
    state["branch"] = "20"
    rule = state["rule"]
    if rule == "rev3":
        out = shipped(*args, guard=guard, **kwargs)
    else:
        out = shipped(*args, guard=False, **kwargs)
        raw, mean_shape, cond_shape, columns, w, reference, k_min = args[:7]
        w, columns = np.asarray(w, float), np.asarray(columns, np.int64)
        if rule in ("P", "F", "N") and guard and np.all(
            np.bincount(columns[w > 0], minlength=raw.shape[1]) >= POOL
        ) and cal._pair_ranks_defined(raw, columns):
            new = mechanism(raw, mean_shape, cond_shape, columns, w, reference, k_min,
                            float(kwargs["auto_bound"]), kwargs.get("mean_bounds"),
                            kwargs.get("conditional_bounds"), rule == "P")
            if new is not None:
                out, state["branch"] = new, "moved"
    state["mechanism"] = out
    return out


tmle.variance_mechanism = patched


class CellPropensity(ClassifierMixin, BaseEstimator):
    """Cell treatment shares shrunk 7% toward one half (laws 25 and 26)."""

    def fit(self, X, y, sample_weight=None):
        x = np.asarray(X, float)[:, 0]
        self.classes_ = np.array([0, 1])
        self.p_ = np.array([y[x == v].mean() for v in (0, 1)])
        return self

    def predict_proba(self, X):
        p = 0.93 * self.p_[np.asarray(X, float)[:, 0].astype(int)] + 0.035
        return np.column_stack([1 - p, p])


class Saturated(RegressorMixin, BaseEstimator):
    @staticmethod
    def design(X):
        X = np.asarray(X, float)
        return np.column_stack([X[:, 0], X[:, 1], X[:, 0] * X[:, 1]])

    def fit(self, X, y, sample_weight=None):
        self.model_ = LinearRegression().fit(self.design(X), y)
        return self

    def predict(self, X):
        return self.model_.predict(self.design(X))


def region(law, rng):
    if law == "s25":
        low = np.r_[np.ones(200), np.zeros(3200)]
        a = np.r_[np.ones(20), np.zeros(180), np.ones(1600), np.zeros(1600)]
        order = rng.permutation(3400)
        low, a = low[order], a[order]
    else:
        low = rng.binomial(1, 256 / 2656, 2656)
        a = rng.binomial(1, np.where(low == 1, 0.125, 0.5))
    y = rng.normal(size=len(a)) * np.where((a == 1) & (low == 1), 4, 1)
    return pd.DataFrame({"low": low, "A": a.astype(int), "Y": y})


def fitter(law, rng):
    """One sample, as a function that refits it."""
    if law in ("s25", "s26"):
        d = region(law, rng)
        model = TMLE(outcome_learner=Saturated(), treatment_learner=CellPropensity(),
                     random_state=1, cross_fit=False, simultaneous=False,
                     estimands=("ey1",), g_bounds="auto")
        return lambda: model.fit(d, outcome="Y", treatment="A", covariates=["low"]).single()
    if law in ("gap", "gap_right", "weighted"):
        d = first.draw(law, rng, 0.07, 1120 if law == "weighted" else 9600)
        return lambda: first.fit(law, d)
    from tests.diagnostics.x315_block_noise.records import ROUTES

    seed = int(rng.integers(2**31))
    if law in ("cc1", "cc3"):
        from tests.studies import _case_control_known_prevalence_law as cc

        design = "design_i_j" + law[-1]
        d = cc.draw(design, cc.N1, seed)
        return lambda: cc.fit("case_control", design, d, 1)
    if law == "ovb":
        from tests.studies import omitted_variable_bound_plugin as ovb

        d = ovb.draw_from_seed("binary_unbalanced", ovb.PRIMARY_N, seed)[0]
        return lambda: ovb.fit(d, "binary_unbalanced")
    if law == "multi":
        from tests.studies import canonical_multi_arm_tmle as multi

        d = multi.draw_from_seed(ROUTES[4][0], multi.PRIMARY_N, seed)[0]
        return lambda: multi.fit_cleverly(d, ROUTES[4][0])
    from tests.studies import _two_phase_tmle_law as cohort

    d = cohort.draw("case_cohort", 4000, seed)
    return lambda: cohort.fit(ROUTES[3][0], "case_cohort", d, 1)[0]


def readings(law, result):
    if law == "ovb":
        from tests.studies import omitted_variable_bound_plugin as ovb

        try:
            values = ovb.parameter_rows(result, "binary_unbalanced", "atc")
        except Exception:  # a declared refusal
            return
        for end in ("lower", "upper"):
            bound = values.bounds[end]
            yield "atc_" + end, bound.estimate, bound.std_error, np.nan, np.nan, ""
        return
    for e in result.estimates.values():
        ok = e.supplies_inference
        lo, hi = e.ci if ok else e.plugin_interval
        yield e.name, e.psi, e.std_error if ok else e.plugin_std_error, lo, hi, str(e.inference)


def run(law, seed, draws, rules, path):
    rows = []
    for i in range(draws):
        fit = fitter(law, np.random.default_rng([990316, sum(map(ord, law)), seed, i]))
        for rule in rules:
            state["rule"] = rule
            result = fit()
            rows += [(law, seed, i, rule, *r, state["branch"]) for r in readings(law, result)]
    columns = "law seed i version target est se lo hi status branch".split()
    pd.DataFrame(rows, columns=columns).to_csv(path, index=False)


def read(paths):
    d = pd.concat([pd.read_csv(p, dtype={"version": str}) for p in paths])
    law = d.law.iloc[0]
    truth = {"ey1": 0.0} if law in ("s25", "s26") else (
        first.truths(law) if law in ("gap", "gap_right", "weighted") else {})
    d = d.set_index(["seed", "i", "target"])
    for target in d.index.get_level_values("target").unique():
        by = {k: x.xs(target, level="target") for k, x in d.groupby("version")}
        a = by.pop("20")
        sd = a.est.std()
        for rule, b in by.items():
            b = b.reindex(a.index)
            move = np.log(a.se / b.se)
            line = (f"{law} {target} {rule} n={len(a)} log SE move {move.mean():.5f}"
                    f" (se {move.std() / len(move) ** 0.5:.5f}) wider {(move < -1e-9).mean():.2f}")
            if target in truth:
                keep = (a.status == "influence_curve") & (b.status == "influence_curve")
                for name, z in (("20", a[keep]), (rule, b[keep])):
                    cover = ((z.lo <= truth[target]) & (truth[target] <= z.hi)).mean()
                    smooth = (norm.cdf((z.hi - z.est) / sd) - norm.cdf((z.lo - z.est) / sd)).mean()
                    line += (f" | {name}: SE/SD {z.se.mean() / sd:.3f} cover {cover:.4f}"
                             f" smoothed {smooth:.4f}")
            print(line)


if __name__ == "__main__":
    warnings.filterwarnings("ignore")
    if sys.argv[2] == "read":
        read([p for q in sys.argv[3:] for p in glob.glob(q)])
    else:
        run(sys.argv[3], int(sys.argv[4]), int(sys.argv[5]), sys.argv[6].split(","), sys.argv[7])
