"""Fix-18 pre-freeze screen: Riesz-loss weights and isotonic calibration of the node-2 ratio.

The probe of `research-alternatives.md` (plans #947). Ratio fits only, n 2,000, 40 draws on each
of two laws, neither of them law H:
  M  the matched continuous law, the 40 draws of stage5/cv.jsonl (Stage 4's 4b seeds);
  P  a proxy: W ~ N(0,1); A1 = exp(N(0.8 + 0.2 W, 0.3^2)); L2 ~ Bernoulli(expit(0.3 W));
     log A2 ~ N(0.9 + 0.15 W + 0.1 A1 + 0.2 L2, (0.25 exp(0.4 L2 - 0.2 W))^2); seeds 20261129 + rep.
The policy is `scale at 2` at node 2 (x1.25, held at its own dose when the move passes 5.5).
Design [A2, W, A1, L2], stacked: observed rows label 0, policy rows label 1. Five unit folds; each
candidate's held-out probability at the observed and the policy rows. Candidates: the new
default's (hgb, rf, grouped lasso, dose_second_order c1 and c100); the current stack is the first
three. Weights on the simplex from the held-out predictions, by log loss on probabilities or by
the Riesz loss mean_obs[(sum w r_k)^2] - 2 mean_pol[sum w r_k]; each with or without isotonic
calibration of the label on the combined score (probability clipped to 0.99).

DECLARED READING (before the first draw): a step is carried into the default only if, on BOTH
laws, it lowers the median ratio MSE (observed rows, against the true ratio) by at least 20%
against the dose stack with log-loss weights, AND moves E_n[r^2-hat]/E_n[r^2] toward 1 on more
than half the draws. Otherwise the plan stays as it is.

usage (from cleverly-tmle, PYTHONPATH=., OMP_NUM_THREADS=1):
    python calprobe.py LAW LANE LANES R OUT.jsonl
"""
import json
import os
import sys
import warnings
from pathlib import Path

import numpy as np
from scipy.optimize import minimize
from scipy.special import expit
from scipy.stats import norm
from sklearn.base import clone
from sklearn.isotonic import IsotonicRegression
from sklearn.model_selection import KFold

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "stage4"))
import run4  # noqa: E402

from cleverly.learners.library import (  # noqa: E402
    DOSE_SECOND_ORDER_C, DoseSecondOrder, UnitGroupedLogisticCV, default_library)
from tests.studies import longitudinal_mtp_common as c  # noqa: E402

N = 2_000
CAP, FACTOR = c.CAP, c.FACTOR


def law_m(rep):
    f = run4.frame_for("4b", rep)
    w, a1, l2, a2 = (f[k].to_numpy(float) for k in ("W", "A1", "L2", "A2"))
    ratio = lambda a: c._node_ratio("scale at 2", 2, a, c.mean2(w, a1, l2), a1)  # noqa: E731
    return np.column_stack([a2, w, a1, l2]), ratio


def law_p(rep):
    rng = np.random.default_rng(20261129 + rep)
    w = rng.normal(size=N)
    a1 = np.exp(rng.normal(0.8 + 0.2 * w, 0.3))
    l2 = rng.binomial(1, expit(0.3 * w)).astype(float)
    m = 0.9 + 0.15 * w + 0.1 * a1 + 0.2 * l2
    s = 0.25 * np.exp(0.4 * l2 - 0.2 * w)
    a2 = np.exp(rng.normal(m, s))

    def g(a):
        return norm.pdf(np.log(a), m, s) / a

    def ratio(a):
        moved = g(a / FACTOR) / FACTOR * (a <= CAP)
        return moved / g(a) + (a * FACTOR > CAP)

    return np.column_stack([a2, w, a1, l2]), ratio


def candidates():
    out = []
    for name, est in default_library("classification", random_state=0):
        out.append((name, UnitGroupedLogisticCV(est) if name == "lasso" else est))
    for level in DOSE_SECOND_ORDER_C:
        out.append((f"dso_c{level:g}", DoseSecondOrder((0,), C=level)))
    return out


def held_out(x, policy_x):
    n = len(x)
    lib = candidates()
    p_obs, p_pol = np.zeros((n, len(lib))), np.zeros((n, len(lib)))
    for train, test in KFold(5, shuffle=True, random_state=0).split(x):
        xs = np.vstack([x[train], policy_x[train]])
        ys = np.r_[np.zeros(train.size), np.ones(train.size)]
        units = np.r_[train, train]
        for k, (name, est) in enumerate(lib):
            model = clone(est)
            if name == "lasso":
                model.fit(xs, ys, groups=units)
            else:
                model.fit(xs, ys)
            p_obs[test, k] = model.predict_proba(x[test])[:, 1]
            p_pol[test, k] = model.predict_proba(policy_x[test])[:, 1]
    return [name for name, _ in lib], p_obs, p_pol


def simplex(loss, k):
    res = minimize(loss, np.full(k, 1 / k), method="SLSQP", bounds=[(0, 1)] * k,
                   constraints=({"type": "eq", "fun": lambda v: v.sum() - 1},))
    return np.clip(res.x, 0, None) / np.clip(res.x, 0, None).sum()


def odds(p):
    p = np.clip(p, 1e-6, 1 - 1e-6)
    return p / (1 - p)


def variants(p_obs, p_pol):
    k = p_obs.shape[1]
    y = np.r_[np.zeros(len(p_obs)), np.ones(len(p_pol))]
    pooled = np.vstack([p_obs, p_pol])

    def logloss(v):
        q = np.clip(pooled @ v, 1e-9, 1 - 1e-9)
        return -np.mean(y * np.log(q) + (1 - y) * np.log(1 - q))

    r_obs, r_pol = odds(p_obs), odds(p_pol)

    def riesz(v):
        return np.mean((r_obs @ v) ** 2) - 2 * np.mean(r_pol @ v)

    w_log, w_riesz = simplex(logloss, k), simplex(riesz, k)
    out = {"log": (odds(p_obs @ w_log), odds(p_pol @ w_log), w_log),
           "riesz": (r_obs @ w_riesz, r_pol @ w_riesz, w_riesz)}
    for name in ("log", "riesz"):
        s_obs, s_pol, w = out[name]
        iso = IsotonicRegression(y_min=0.0, y_max=0.99, out_of_bounds="clip")
        iso.fit(np.r_[s_obs, s_pol], y)
        out[name + "+iso"] = (odds(iso.predict(s_obs)), odds(iso.predict(s_pol)), w)
    return out


def readings(r_hat, r_hat_pol, truth):
    return dict(mse=float(np.mean((r_hat - truth) ** 2)),
                second=float(np.mean(r_hat ** 2) / np.mean(truth ** 2)),
                kappa=float(np.mean(r_hat_pol) / np.mean(r_hat ** 2)),
                max=float(r_hat.max()))


def main():
    law, lane, lanes, R, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
    done = set()
    if os.path.exists(out):
        done = {json.loads(line)["replicate"] for line in open(out) if line.strip()}
    with open(out, "a") as fh:
        for rep in range(lane, R, lanes):
            if rep in done:
                continue
            x, ratio = (law_m if law == "M" else law_p)(rep)
            policy_x = x.copy()
            policy_x[:, 0] = np.where(x[:, 0] * FACTOR > CAP, x[:, 0], x[:, 0] * FACTOR)
            truth = ratio(x[:, 0])
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                names, p_obs, p_pol = held_out(x, policy_x)
            row = dict(law=law, replicate=rep, names=names, truth_max=float(truth.max()),
                       oracle_second=1.0, stacks={})
            for stack, cols in (("current", [0, 1, 2]), ("dose", [0, 1, 2, 3, 4])):
                for name, (ro, rp, w) in variants(p_obs[:, cols], p_pol[:, cols]).items():
                    row["stacks"][f"{stack}/{name}"] = dict(readings(ro, rp, truth),
                                                            weights=[float(v) for v in w])
            fh.write(json.dumps(row) + "\n")
            fh.flush()


if __name__ == "__main__":
    main()
