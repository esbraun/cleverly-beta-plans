"""Fix-18 S1: the ratio-only screen of `ratio-fix-plan.md` (rev 3), declared before any draw.

One draw of one law at one size: node-2 ratio fits only, five outer unit folds. In each fold
the shipped default ratio learner (``resolve_learner`` then ``ratio_library``, b28b848's library)
is fitted with the two density-sieve members appended (*fixed* and *growing*, section 4), on the
stacked observed (0) and policy (1) rows with unit groups. A0, A1 and A2 are read from that one
fit: each arm's weights are the shipped meta-learner (``SuperLearner._combine``) on the columns
of the shipped inner cross-validated predictions that hold its members, so each equals a
Super Learner fitted with that library on the same inner folds and seeds.

Synthetic residual variance: S(a, h) = 0.1 + 0.15 expit(a - 3 + w), w the first history
column, T = S chi^2_1 per row; S-hat is the shipped policy-weighted recursion's variance
regression (``_fit_variance_regression``, Poisson loss) of T on (A, H) per outer fold, predicted at
the observed and the policy dose (floored at 0).  A fold where any member of an arm failed is
refused, so an arm never silently drops its sieve.

Readings per arm (relative to the sample truth E_n[r^2 S]):
  rel_mse      E_n[(r-hat - r)^2 S] / E_n[r^2 S]
  rel_mse_top  the same on rows whose true ratio is in its top 5%
  q_plugin     E_n[r-hat^2 T] / E_n[r^2 S]
  q_one_step   {E_n[r-hat^2 T] + 2(E_n[r-hat(A^d) S-hat(A^d)] - E_n[r-hat^2 S-hat])} / E_n[r^2 S]
  fallback     the one-step value is not positive
Controls: oracle (r), r^0.8 and r^1.2 (renormalized to mean 1 on the observed rows, the same
constant at the policy dose), positive (r-hat_A0 + (r - r-hat_A0) / 2).

usage (from cleverly-tmle at b28b848 or a descendant with the same library; PYTHONPATH=.:STAGE6,
OMP_NUM_THREADS=1): python s1.py LAW N REP OUT.jsonl [--arms A0 | --arms A1]
(--arms A0 skips the sieves; --arms A1 fits the fixed sieve only, the rule when the smoke prices
the screen above 40 CPU-h)
"""
import json
import sys
import time
import warnings
from pathlib import Path

import numpy as np
from scipy.special import expit
from scipy.stats import norm, truncnorm
from sklearn.base import clone
from sklearn.model_selection import KFold

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "stage6"))
sys.path.insert(0, str(HERE.parent / "stage4"))
import probe  # noqa: E402
from dens import DensitySieve  # noqa: E402

from cleverly.learners._fitting import predict_mean  # noqa: E402
from cleverly.learners.library import ratio_library  # noqa: E402
from cleverly.exceptions import DataError  # noqa: E402
from cleverly.learners.super_learner import resolve_learner  # noqa: E402
from cleverly.longitudinal.policy_variance import _fit_variance_regression  # noqa: E402

CAP, FACTOR = probe.CAP, probe.FACTOR
ODDS_GUARD = 1.0 - 1e-12
BASE = ("hist_gradient_boosting", "random_forest", "lasso",
        "dose_second_order_c1", "dose_second_order_c100")
ARMS = {"A0": BASE, "A1": BASE + ("sieve_fixed",), "A2": BASE + ("sieve_growing",)}


def law_o(n, rep):
    """Out-of-span: a normal dose truncated to [0, 6]; mean reads the product w2 (a1 - 3), log SD
    the sine of w3."""
    rng = np.random.default_rng(20261135 + rep)
    w1, w2, w3, a1, l2 = probe._history(rng, n)
    m = 3.0 + 0.5 * w2 * (a1 - 3.0) - 0.3 * w1
    s = 1.2 * np.exp(0.3 * np.sin(2 * np.pi * w3))
    lo, hi = (0.0 - m) / s, (6.0 - m) / s
    a2 = truncnorm.rvs(lo, hi, loc=m, scale=s, random_state=rng)
    mass = norm.cdf(hi) - norm.cdf(lo)

    def g(a):
        return norm.pdf(a, m, s) / mass * ((a >= 0) & (a <= 6.0))

    return a2, np.column_stack([w1, w2, w3, l2, a1]), probe.ratio_from(g)


def law_m(n, rep):
    import run4
    from tests.studies import longitudinal_mtp_common as c
    assert (c.CAP, c.FACTOR) == (CAP, FACTOR)
    f = run4.frame_for({8000: "4a", 2000: "4b"}[n], rep)
    w, a1, l2, a2 = (f[k].to_numpy(float) for k in ("W", "A1", "L2", "A2"))
    mean2 = c.mean2(w, a1, l2)

    def ratio(a):
        return c._node_ratio("scale at 2", 2, a, mean2, a1)

    return a2, np.column_stack([w, a1, l2]), ratio


LAWS = {**probe.LAWS, "O": law_o, "M": law_m}


def library(n, rep, with_sieves, growing=True):
    default = resolve_learner(None, task="classification", random_state=rep)
    learner = ratio_library(default, (0,))
    assert tuple(name for name, _ in learner.library) == BASE, learner.library
    if with_sieves:
        k = int(np.ceil(n ** 0.2))
        extra = [("sieve_fixed", DensitySieve("mle", knots=7))]
        if growing:
            extra.append(("sieve_growing", DensitySieve("mle", knots=k + 4, hspline=k)))
        learner.library = list(learner.library) + extra
    return learner


def residual_variance(a, h):
    return 0.1 + 0.15 * expit(a - 3.0 + h[:, 0])


def odds(p):
    p = np.minimum(np.clip(p, 0.0, 1.0), ODDS_GUARD)
    return p / (1.0 - p)


def readings(ro, rp, truth, s, t, s_obs, s_pol, top):
    denom = np.mean(truth**2 * s)
    plug = np.mean(ro**2 * t)
    one = plug + 2.0 * (np.mean(rp * s_pol) - np.mean(ro**2 * s_obs))
    err = (ro - truth) ** 2 * s
    return dict(
        rel_mse=float(np.mean(err) / denom),
        rel_mse_top=float(np.mean(err[top]) / np.mean((truth**2 * s)[top])),
        q_plugin=float(plug / denom),
        q_one_step=float(one / denom),
        fallback=bool(one <= 0.0),
    )


def main():
    law, n, rep, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
    choice = sys.argv[sys.argv.index("--arms") + 1] if "--arms" in sys.argv else "all"
    with_sieves = choice != "A0"
    t0 = time.process_time()
    a, h, ratio = LAWS[law](n, rep)
    pa = probe.policy(a)
    x, px = probe.design(a, h), probe.design(pa, h)
    truth, truth_pol = ratio(a), ratio(pa)
    rng = np.random.default_rng(7_000_000 + rep)
    s = residual_variance(a, h)
    t = s * rng.chisquare(1, size=n)
    arms = {"all": ARMS, "A0": {"A0": BASE}, "A1": {k: ARMS[k] for k in ("A0", "A1")}}[choice]
    r_obs = {k: np.full(n, np.nan) for k in arms}
    r_pol = {k: np.full(n, np.nan) for k in arms}
    s_obs, s_pol = np.zeros(n), np.zeros(n)
    weights, fit_secs = {k: [] for k in arms}, []
    template = library(n, rep, with_sieves, growing=choice == "all")
    for train, test in KFold(5, shuffle=True, random_state=rep).split(x):
        xs = np.vstack([x[train], px[train]])
        ys = np.r_[np.zeros(train.size), np.ones(train.size)]
        units = np.r_[train, train]
        f0 = time.process_time()
        model = clone(template)
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            model.fit(xs, ys, np.ones(ys.size), groups=units)
        fit_secs.append(time.process_time() - f0)
        assert model.grouped_
        failed = set(model.diagnostics_.failed)
        if failed & {m for members in arms.values() for m in members}:
            raise DataError(f"members failed in this fold: {sorted(failed)}")
        names = list(model.learner_names_)
        cols_obs = np.column_stack([model._clip(predict_mean(m, x[test], "classification"))
                                    for m in model.fitted_learners_])
        cols_pol = np.column_stack([model._clip(predict_mean(m, px[test], "classification"))
                                    for m in model.fitted_learners_])
        for arm, members in arms.items():
            idx = [names.index(m) for m in members]
            w = model._combine(model.cv_predictions_[:, idx], ys, np.ones(ys.size),
                               model.cv_risk_[idx], "classification")
            weights[arm].append(dict(zip([names[i] for i in idx], np.round(w, 4).tolist())))
            r_obs[arm][test] = odds(model._clip(cols_obs[:, idx] @ w))
            r_pol[arm][test] = odds(model._clip(cols_pol[:, idx] @ w))
        fitted_obs, fitted_pol = _fit_variance_regression(
            np.column_stack([a[train], h[train]]), t[train],
            [np.column_stack([a[test], h[test]]), np.column_stack([pa[test], h[test]])],
            "poisson", seed=rep)
        s_obs[test], s_pol[test] = np.maximum(fitted_obs, 0.0), np.maximum(fitted_pol, 0.0)
    c08, c12 = np.mean(truth**0.8), np.mean(truth**1.2)
    controls = {
        "oracle": (truth, truth_pol),
        "power_0.8": (truth**0.8 / c08, truth_pol**0.8 / c08),
        "power_1.2": (truth**1.2 / c12, truth_pol**1.2 / c12),
        "positive": (r_obs["A0"] + 0.5 * (truth - r_obs["A0"]),
                     r_pol["A0"] + 0.5 * (truth_pol - r_pol["A0"])),
    }
    top = truth >= np.quantile(truth, 0.95)
    row = dict(law=law, n=n, replicate=rep, fit_secs=fit_secs, weights=weights,
               truth_max=float(truth.max()), arms={})
    for arm in arms:
        row["arms"][arm] = readings(r_obs[arm], r_pol[arm], truth, s, t, s_obs, s_pol, top)
    for arm, (ro, rp) in controls.items():
        row["arms"][arm] = readings(ro, rp, truth, s, t, s_obs, s_pol, top)
    row["cpu_secs"] = time.process_time() - t0
    with open(out, "a") as fh:
        fh.write(json.dumps(row) + "\n")


if __name__ == "__main__":
    main()
