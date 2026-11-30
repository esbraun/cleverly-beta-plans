"""Plan rev 4 (review 3 B1): is the learned rule non-constant at few clusters with a treatment-interacted outcome learner?

Laws: rev 3's share law (c = -4, m = 8, V entering the propensity with 0.8 and the outcome with
0.5 V + 0.8 aV) at 10 clusters, and rev 4's rule laws (treatment terms 4 a W1 in place of
0.8 a + 0.8 aV; latent c = -4, m = 8, and the weak c = 3, m = 0) at 6, 10 and 39 clusters, each
with equal sizes (10 rows) and unequal sizes (2 to 18). Fits: in-sample TMLE with the exact
propensity and stacked TMLE with the GLM propensity at g_bounds="auto" (5 folds), each with
LearnedRule(loss="plug_in") beside Static(1) and NaturalCourse(). Two outcome learners:

- "interacted": the declared study arm of rev 4, logistic (C=1e6) on (A, W1, W2, V, A W1, A W2, A V);
- "main": the study's main-terms logistic regression, the mutation that must fail the witness.

Each line reports the declared per-cell witness of plan test 13 (treated share in (0.05, 0.95) on
at least 0.90 of draws, median in [0.25, 0.75], constant rules on at most 0.05 and an
ate_learned_rule SE of 0 on at most 0.02 of draws) and the stricter every-draw version.

Run from a git archive of cleverly-tmle 69f2ff1e7 with PYTHONPATH=src:. OMP_NUM_THREADS=1, one
process: python probe_learned_rule.py 100. Output: probe_learned_rule.txt.
"""
import sys
import time
import warnings

warnings.simplefilter("ignore")
import numpy as np
import pandas as pd
from scipy.special import expit
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import FunctionTransformer

from cleverly.estimators import TMLE
from cleverly.interventions import LearnedRule, NaturalCourse, Static
from cleverly.learners import GLM
from tests.studies import clustered_unequal_laws as laws

C, M, DELTA, GAMMA, V_G, V_Y, AV = -4.0, 8.0, 1.0, -3.0, 0.8, 0.5, 0.8


def draw(J, rng, equal, a_main=0.8, aw1=0.0, av=AV, c=C, m=M):
    n_j = np.full(J, 10) if equal else rng.integers(2, 19, size=J)
    cl = np.repeat(np.arange(J), n_j)
    n = cl.size
    w1, w2 = rng.normal(size=n), rng.normal(size=n)
    u = rng.normal(size=J)[cl]
    v = rng.normal(size=J)[cl]
    g = expit(0.3 * w1 + 0.6 * w2 + V_G * v)
    a = rng.binomial(1, g).astype(float)
    s = laws.size_score(n_j[cl])
    lo = (-0.4 + a_main * a + aw1 * a * w1 + 0.5 * w1 + 0.3 * w2 + c * u + m * a * u + DELTA * s + GAMMA * a * s
          + V_Y * v + av * a * v)
    y = rng.binomial(1, expit(lo)).astype(float)
    return pd.DataFrame(dict(Y=y, A=a, W1=w1, W2=w2, V=v, cluster=cl, g1=g, g0=1 - g))


def interact(x):
    x = np.asarray(x, dtype=float)
    return np.hstack([x, x[:, [0]] * x[:, 1:]])


def learner(kind):
    model = LogisticRegression(C=1e6, max_iter=5000, tol=1e-10)
    if kind == "main":
        return model
    return Pipeline([("features", FunctionTransformer(interact)), ("model", model)])


def fit(config, frame, J, kind):
    roles = dict(outcome="Y", treatment="A", covariates=["W1", "W2", "V"], id="cluster")
    s = dict(outcome_learner=learner(kind), treatment_learner=GLM(family="binomial"),
             estimands=None, simultaneous=False, max_iter=100, tol=1e-10, random_state=0,
             targeting_scheme="pooled", stratify_folds="none",
             learned_rule=LearnedRule(loss="plug_in"),
             interventions=[Static(1.0, "treat"), NaturalCourse()])
    if config == "in_sample_known":
        roles["treatment_probabilities"] = {1.0: "g1", 0.0: "g0"}
        s.update(cross_fit=False, g_bounds=(1e-9, 1 - 1e-9))
    else:
        s.update(cross_fit=True, n_folds=min(5, J), g_bounds="auto")
    return TMLE(**s).fit(frame, **roles).single()


def treated_share(result):
    values = np.asarray(result.nuisance.regimes.values[:, :, 0])
    return float(np.mean(np.argmax(values, axis=1) == 1))


def cell(law, config, kind, J, R, terms):
    equal = law.startswith("equal")
    shares, ses, lost = [], [], 0
    for r in range(R):
        frame = draw(J, np.random.default_rng([2026_1130, int(equal), J, r]), equal, *terms)
        try:
            res = fit(config, frame, J, kind)
        except Exception:
            lost += 1
            continue
        shares.append(treated_share(res))
        ses.append(min(float(e.variance) ** 0.5 for k, e in res.estimates.items()
                       if k.startswith("ate_learned_rule")))
    shares, ses = np.array(shares), np.array(ses)
    inside = float(np.mean((shares > 0.05) & (shares < 0.95)))
    median = float(np.median(shares))
    constant = float(np.mean((shares == 0) | (shares == 1)))
    zero_se = float(np.mean(ses == 0))
    every = inside == 1.0 and zero_se == 0.0
    declared = inside >= 0.90 and 0.25 <= median <= 0.75 and constant <= 0.05 and zero_se <= 0.02
    q = np.round(np.quantile(shares, [0.0, 0.1, 0.5, 0.9, 1.0]), 3).tolist()
    print(f"{law:14s} J={J:<3d} {config:18s} {kind:10s} draws {len(shares)} lost {lost}"
          f"  in (0.05, 0.95) {inside:.2f}  quantiles {q}  constant {constant:.2f}  SE 0 {zero_se:.2f}"
          f"  every-draw {'pass' if every else 'FAIL'}  declared {'pass' if declared else 'FAIL'}", flush=True)


if __name__ == "__main__":
    R = int(sys.argv[1]) if len(sys.argv) > 1 else 100
    t0 = time.process_time()
    print("declared witness per cell: treated share in (0.05, 0.95) on at least 0.90 of draws, median in"
          " [0.25, 0.75], constant rules on at most 0.05 and an ate_learned_rule SE of 0 on at most 0.02 of draws")
    share = (0.8, 0.0, 0.8, C, M)   # rev 3's share law: 0.8 a + 0.8 a V
    rule = (0.0, 4.0, 0.0, C, M)    # rev 4's rule law: 4 a W1
    weak = (0.0, 4.0, 0.0, 3.0, 0.0)  # rev 4's weak rule law: the ATE laws' latent (c = 3, m = 0)
    for name, terms, counts in (("share law (0.8 a + 0.8 aV)", share, (10,)),
                                ("rule law (4 a W1)", rule, (6, 10, 39)),
                                ("ruleweak law (4 a W1, c = 3, m = 0)", weak, (6, 10))):
        print(f"-- {name}; c={terms[3]} m={terms[4]}; V in the propensity ({V_G}) and outcome ({V_Y} V); {R} draws per cell")
        for J in counts:
            for law in ("equal10", "unequal"):
                for config in ("in_sample_known", "stacked_estimated"):
                    for kind in ("interacted", "main"):
                        cell(law + "_" + name.split()[0], config, kind, J, R if J < 39 else R // 2, terms)
    # population means of the rule law (2e6 rows by Monte Carlo over u, V, W)
    rng = np.random.default_rng(7)
    n = 2_000_000
    w1, w2, u, v = (rng.normal(size=n) for _ in range(4))
    def mean(a, c, m):
        s = laws.size_score(np.full(n, 10))
        return float(np.mean(expit(-0.4 + 4.0 * a * w1 + 0.5 * w1 + 0.3 * w2 + c * u + m * a * u
                                   + DELTA * s + GAMMA * a * s + V_Y * v)))
    a_half = (w1 > 0).astype(float)
    for tag, c, m in (("rule", C, M), ("ruleweak", 3.0, 0.0)):
        print(f"{tag} law, equal sizes: E Y^1 {mean(1.0, c, m):.3f}  E Y^0 {mean(0.0, c, m):.3f}"
              f"  value of 1(W1 > 0) {mean(a_half, c, m):.3f}")
    print(f"cpu {time.process_time() - t0:.1f} s")
