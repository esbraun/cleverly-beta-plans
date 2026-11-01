"""Review probe for X21-pairing-plan.md (rev 1).

A. R glm.fit convergence (epsilon 1e-8, the default estimateQrn cannot change) against a tight
   fit, on the plan's in-sample Qr designs: PD known (degree 3, both arms) and the CN
   natural-course key (degree 5 on six pi values).  Reports max |Qr_R - Qr_tight|.
B. Law C l1 cross-fitted with the gate's oracle factor learners (declared estimated): cleverly
   against a numpy emulation of drtmle's loop with the same folds.  Oracle learners ignore the
   data, so every slab entry is the same composite g, as with a known mechanism.
C. Law ST known, cross-fitted: overall ate equals sum_s (n_s / n) ate[V=s].
D. Targeting witness: mean |targeted - untargeted| / SD(targeted) on in-sample scenarios.

Run from the cleverly-tmle root with PYTHONPATH=.
"""

import sys
import warnings

import numpy as np
import pandas as pd
from scipy.optimize import brentq
from scipy.special import expit, logit

from cleverly.estimators import AdaptiveIPTW
from cleverly.learners import Folds
from tests.studies import adaptive_iptw_laws as laws
from tests.studies import canonical_adaptive_iptw as s
from tests.studies import mar_arm_indexed_laws as mar
from tests.studies import multi_arm_common as multi

warnings.simplefilter("ignore")
K = 10


# ------------------------------------------------------------------------------------------ A
def binom_dev(y, mu):
    mu = np.clip(mu, 1e-300, 1 - 1e-16)
    return 2 * np.sum(np.where(y == 1, -np.log(mu), -np.log1p(-mu)))


def r_glm(X, y, eps=1e-8, maxit=25):
    """stats::glm.fit for binomial/logit with R's starting values and convergence rule."""
    mu = (y + 0.5) / 2.0
    eta = logit(mu)
    devold = binom_dev(y, mu)
    for _ in range(maxit):
        mu_eta = mu * (1 - mu)
        z = eta + (y - mu) / mu_eta
        w = np.sqrt(mu_eta)
        coef, *_ = np.linalg.lstsq(X * w[:, None], z * w, rcond=None)
        eta = X @ coef
        mu = expit(eta)
        dev = binom_dev(y, mu)
        if abs(dev - devold) / (abs(dev) + 0.1) < eps:
            return coef
        devold = dev
    return coef


def raw_basis(g, degree):
    x = logit(g)
    return np.column_stack([x**k for k in range(degree + 1)])


def part_a(reps=40):
    out = []
    for r in range(reps):
        f = laws.sample_p(2000, 500 + r, effect_modified=True)
        g1 = laws.true_g(f)
        a, y = f["A"].to_numpy(), f["Y"].to_numpy()
        for arm, g in ((1, g1), (0, 1 - g1)):
            rows = a == arm
            X = raw_basis(g[rows], 3)
            loose = expit(raw_basis(g, 3) @ r_glm(X, y[rows]))
            tight = expit(raw_basis(g, 3) @ r_glm(X, y[rows], eps=1e-15, maxit=100))
            out.append(("pd_arm%d" % arm, np.max(np.abs(loose - tight))))
        # CN natural course: Y on pi(A, W) among Delta == 1, six cells, degree 5 (saturated)
        f = mar.sample(mar.LAWS["l1"], 2000, 900 + r)
        w, aa = f["W"].to_numpy(int), f["A"].to_numpy(int)
        pi = mar.LAWS["l1"].pi[w, aa] * np.exp(0.3 * (1 + aa) * 2000 ** (-1 / 3))
        pi = np.clip(pi, 0.01, 0.99)
        d = f["Delta"].to_numpy() == 1
        yy = f["Y"].to_numpy()[d]
        X = raw_basis(pi[d], 5)
        loose = expit(raw_basis(pi, 5) @ r_glm(X, yy))
        tight = expit(raw_basis(pi, 5) @ r_glm(X, yy, eps=1e-15, maxit=100))
        out.append(("cn_natural", np.max(np.abs(loose - tight))))
    df = pd.DataFrame(out, columns=["design", "max_abs"])
    print("A. R glm (epsilon 1e-8) vs tight, max |Qr| difference per call")
    print(
        df.groupby("design")["max_abs"]
        .describe(percentiles=[0.5, 0.9])
        .assign(share_above_1e8=df.groupby("design")["max_abs"].apply(lambda v: np.mean(v > 1e-8)))
        .to_string()
    )


# ------------------------------------------------------------------------------------------ B
class FixedFold(AdaptiveIPTW):
    def __init__(self, assignment=None, **kw):
        self._assignment = None if assignment is None else np.asarray(assignment, dtype=np.int64)
        super().__init__(**kw)

    def _folds(self, data, seed=None):
        if self._assignment is None:
            return super()._folds(data, seed)
        return Folds(self._assignment.copy(), int(self._assignment.max()) + 1)


def qr_fit(g, ind, y, folds, degree):
    out = np.empty_like(g)
    for k in np.unique(folds):
        valid = folds == k
        train = ~valid & (ind == 1)
        model = laws.DesignBasisGLM(degree).fit(g[train][:, None], y[train])
        out[valid] = model.predict(g[valid][:, None])
    return out


def emulate(g, ind, y, folds, degree, tol=1e-8, max_iter=100):
    psi_n = np.mean(ind / g * y)
    qr = qr_fit(g, ind, y, folds, degree)
    os_ = psi_n - np.mean(qr / g * (ind - g))
    gs, qs, score, ct = g.copy(), qr.copy(), np.inf, 0
    while abs(score) > tol and ct < max_iter:
        ct += 1
        h, off = qs / gs, logit(gs)
        eps = brentq(lambda e: np.sum(h * (ind - expit(off + e * h))), -50, 50, xtol=1e-14)
        gs = np.maximum(expit(off + eps * h), 0.01)
        qs = qr_fit(gs, ind, y, folds, degree)
        score = np.mean(qs / gs * (ind - gs))
    return np.mean(ind / gs * y), os_


def part_b(reps=10):
    law = mar.LAWS["l1"]
    rows = []
    for r in range(reps):
        f = mar.sample(law, 2000, 300 + r)
        perm = np.random.default_rng(r).permutation(len(f))
        folds = np.empty(len(f), np.int64)
        folds[perm] = np.arange(len(f)) % K
        est = FixedFold(
            assignment=folds,
            form="targeted",
            reduced_outcome_learner=laws.DesignBasisGLM(s.DEGREE["c"]),
            g_bounds=s.G_BOUNDS,
            max_iter=100,
            tol=1e-8,
            cross_fit=True,
            n_folds=K,
            treatment_learner=mar.LawTreatment(law),
            missingness_learner=mar.LawResponse(law),
            estimands=["ey0", "ey1"],
        )
        res = est.fit(f, outcome="Y", treatment="A", covariates=["W"], delta="Delta").single()
        x = res.extra["adaptive_iptw"]
        w, a = f["W"].to_numpy(int), f["A"].to_numpy(int)
        delta = f["Delta"].to_numpy(float)
        y = np.nan_to_num(f["Y"].to_numpy(float))
        for arm in (0, 1):
            g = law.composite[w, arm]
            ind = delta * (a == arm)
            t, o = emulate(g, ind, y, folds, s.DEGREE["c"])
            key = str(arm)
            key = key if key in x.targeted else next(k for k in x.targeted if k.startswith(key))
            se = x.targeted[key][1]
            rows.append((arm, (x.targeted[key][0] - t) / se, (x.one_step[key][0] - o) / se))
    df = pd.DataFrame(rows, columns=["arm", "d_tmle_se", "d_os_se"])
    print("\nB. C l1 cross-fitted, oracle factors: cleverly - drtmle emulation, in SE units")
    print(df.groupby("arm").agg(lambda v: np.max(np.abs(v))).to_string())


# ------------------------------------------------------------------------------------------ C
def part_c():
    f = s.draw_frame("st", 3000, 11)
    res = s.fit_st(f, 3000, 11, known=True)
    n_s = f["V"].value_counts().sort_index().to_numpy() / len(f)
    strat = np.array([res[f"ate[V={v}]"].psi for v in (0, 1, 2)])
    print("\nC. ST known cf: ate - sum_s (n_s/n) ate[V=s] =", res["ate"].psi - float(n_s @ strat))


# ------------------------------------------------------------------------------------------ D
def est_insample(degree, **kw):
    return AdaptiveIPTW(
        form="targeted",
        reduced_outcome_learner=laws.DesignBasisGLM(degree),
        g_bounds=s.G_BOUNDS,
        max_iter=100,
        tol=1e-8,
        cross_fit=False,
        **kw,
    )


def fits_d():
    def cn(f, n, seed):
        return (
            est_insample(
                s.DEGREE["cn"],
                treatment_learner=laws.CellFrequency(),
                missingness_learner=laws.CellFrequency(
                    shift=s._first_column_shift(2.0), size=2.0, n=n
                ),
                estimands=["ey_obs", "ey0"],
            )
            .fit(f, outcome="Y", treatment="A", covariates=["W"], delta="Delta")
            .single()
        )

    def m(f, n, seed):
        return (
            est_insample(
                s.DEGREE["m"],
                treatment_learner=laws.ShrunkMultinomial(0.0, n),
                estimands=["ey", "ate"],
                reference=multi.REFERENCE,
            )
            .fit(f, outcome="Y", treatment="A", covariates=["W1", "W2", "W3"])
            .single()
        )

    def pdr(f, n, seed):
        return (
            est_insample(
                s.DEGREE["pd"],
                treatment_learner=laws.p_mechanism("rate_scaled", n),
                interventions=s.pd_regimes(),
            )
            .fit(f, outcome="Y", treatment="A", covariates=list(laws.P_COLUMNS))
            .single()
        )

    return {
        "p_insample": ("p", 3000, s.FITS["p_insample"]),
        "c_l1_insample": ("c_l1", 2000, s.FITS["c_l1_insample"]),
        "cn_insample": ("cn", 2000, cn),
        "m_insample": ("m", 2000, m),
        "pd_regimes_insample": ("pd", 2000, pdr),
        "rm": ("rm", 3000, s.FITS["rm"]),
        "ma_arms": ("ma", 2000, s.FITS["ma_arms"]),
    }


def part_d(reps=15):
    rows = []
    for name, (law, n, fit) in fits_d().items():
        for r in range(reps):
            f = s.draw_frame(law, n, 7000 + r)
            x = fit(f, n, r).extra["adaptive_iptw"]
            for key, (value, _) in x.targeted.items():
                if key in x.untargeted:
                    rows.append((name, key, value, x.untargeted[key], x.one_step[key][0]))
    df = pd.DataFrame(rows, columns=["scenario", "key", "tmle", "ht", "os"])
    g = df.groupby(["scenario", "key"])
    out = pd.DataFrame(
        {
            "sd_tmle": g["tmle"].std(),
            "mean_abs_move_sd": g.apply(lambda d: np.mean(np.abs(d.tmle - d.ht)) / d.tmle.std()),
            "mean_abs_os_move_sd": g.apply(lambda d: np.mean(np.abs(d.os - d.ht)) / d.tmle.std()),
        }
    )
    print("\nD. targeting movement in SD(targeted) units, in sample")
    print(out.to_string(float_format=lambda v: f"{v:.3f}"))




# ------------------------------------------------------------------------------------------ E
def part_b_degree(degree, reps=10):
    """Part B with an explicit degree (2 = distinct - 1, saturated on the three cells)."""
    old = s.DEGREE["c"]
    s.DEGREE["c"] = degree
    try:
        print(f"\nB' degree {degree}:", end="")
        part_b(reps)
    finally:
        s.DEGREE["c"] = old


def part_e(reps=8):
    """ST known cross-fitted: cleverly against the per-stratum emulation, one perm per stratum."""
    from tests.studies import stratified_law as st

    rows = []
    for r in range(reps):
        f = s.draw_frame("st", 3000, 4000 + r)
        v = f["V"].to_numpy(int)
        rng = np.random.default_rng(r)
        folds = np.empty(len(f), np.int64)
        for code in (0, 1, 2):
            idx = np.flatnonzero(v == code)
            perm = idx[rng.permutation(idx.size)]
            folds[perm] = np.arange(idx.size) % K
        est = FixedFold(
            assignment=folds,
            form="targeted",
            reduced_outcome_learner=laws.DesignBasisGLM(s.DEGREE["st"]),
            g_bounds=s.G_BOUNDS,
            max_iter=100,
            tol=1e-8,
            cross_fit=True,
            n_folds=K,
            estimands=list(s.P_KEYS),
        )
        res = est.fit(
            f, outcome="Y", treatment="A", covariates=["W", "V"], strata=["V"],
            treatment_probabilities=s.known_mechanism("st", f),
        ).single()
        g1 = np.asarray(st.propensity(f["W"].to_numpy(), v), dtype=float)
        a, y = f["A"].to_numpy(float), f["Y"].to_numpy(float)
        em = {}
        for code in (0, 1, 2):
            m = v == code
            arms = []
            for arm, g in ((0, 1 - g1), (1, g1)):
                t, _ = emulate(g[m], (a[m] == arm).astype(float), y[m], folds[m], s.DEGREE["st"])
                arms.append(t)
            em[code] = (arms[1] - arms[0], m.mean())
        overall = sum(w * d for d, w in em.values())
        for code in (0, 1, 2):
            e = res[f"ate[V={code}]"]
            rows.append((f"ate[V={code}]", (e.psi - em[code][0]) / e.std_error))
        rows.append(("ate", (res["ate"].psi - overall) / res["ate"].std_error))
    df = pd.DataFrame(rows, columns=["key", "d_se"])
    print("\nE. ST known cf: cleverly - per-stratum emulation, max |d| in SE units")
    print(df.groupby("key")["d_se"].agg(lambda x: np.max(np.abs(x))).to_string())


if __name__ == "__main__":
    table = {
        "a": lambda: part_a(400),
        "b": part_b,
        "b2": lambda: part_b_degree(2),
        "c": part_c,
        "d": part_d,
        "e": part_e,
    }
    for p in sys.argv[1:] or ["a", "b", "b2", "c", "e", "d"]:
        table[p]()
