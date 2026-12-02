"""The reassignment construction, the pipelines and the readings, for the X130 A3 pilot.

This is a self-contained research implementation of plan-A3.md rev A3-6, sections 2.1 to 2.4. It
needs no change to cleverly: it uses cleverly-tmle's public estimation API and the study laws in
``tests/studies/_learner_assessment_laws.py`` at the commit in ``design.CLEVERLY_COMMIT``.

Set ``CLEVERLY_TMLE`` to that checkout before importing.
"""

from __future__ import annotations

import os

for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS",
           "NUMEXPR_NUM_THREADS"):
    os.environ[_k] = "1"

import sys
import time
import warnings

_ROOT = os.environ.get("CLEVERLY_TMLE")
if not _ROOT:
    raise SystemExit("set CLEVERLY_TMLE to the cleverly-tmle checkout at design.CLEVERLY_COMMIT")
_ROOT = os.path.abspath(_ROOT)
sys.path.insert(0, _ROOT)
sys.path.insert(0, os.path.join(_ROOT, "src"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

warnings.simplefilter("ignore")

import numpy as np  # noqa: E402
from scipy import stats  # noqa: E402
from sklearn.ensemble import HistGradientBoostingClassifier, HistGradientBoostingRegressor  # noqa: E402
from sklearn.linear_model import LinearRegression, LogisticRegression, LogisticRegressionCV  # noqa: E402
from sklearn.model_selection import StratifiedKFold  # noqa: E402
from sklearn.pipeline import make_pipeline  # noqa: E402
from sklearn.preprocessing import (  # noqa: E402
    FunctionTransformer,
    PolynomialFeatures,
    SplineTransformer,
    StandardScaler,
)

import cleverly  # noqa: E402
from cleverly import ATE, ATT, CausalStudy, CounterfactualMean, PointTreatment  # noqa: E402
from cleverly.validation._readings import EquivalenceBands, band_readings  # noqa: E402
from tests.studies import _learner_assessment_laws as L  # noqa: E402

import design as D  # noqa: E402

if not os.path.abspath(cleverly.__file__).startswith(os.path.join(_ROOT, "src")):
    raise SystemExit(f"cleverly imported from {cleverly.__file__}, not from {_ROOT}")

from threadpoolctl import threadpool_limits  # noqa: E402

threadpool_limits(1)

BANDS = EquivalenceBands()
assert BANDS.bias == D.BIAS_BAND and tuple(BANDS.se_ratio) == D.SE_BAND
assert tuple(BANDS.coverage) == D.COVERAGE_BAND
COLS = list(L.COVARIATES)

# ---------------------------------------------------------------------------------- pipelines


def _p_qg(binary, n, seed):
    final = LogisticRegression(C=100.0, max_iter=5000) if binary else LinearRegression()
    return make_pipeline(FunctionTransformer(L._l1_basis), final), LogisticRegression(max_iter=2000)


def _p_ok2(binary, n, seed):
    outcome, _ = L._p_ok(binary, n, seed)
    g = HistGradientBoostingClassifier(max_depth=2, max_iter=100, learning_rate=0.1,
                                       min_samples_leaf=40, early_stopping=False, random_state=seed)
    return outcome, g


def _p_ok3(binary, n, seed):
    """Cell B's witness (rev A3-5): P-ok2's booster propensity, with P-ok's outcome Super Learner
    library plus P-qg's outcome learner (L1's basis) as a third member."""
    from cleverly import SuperLearner

    library = list(L._p_ok(binary, n, seed)[0].library) + [("basis", _p_qg(binary, n, seed)[0])]
    outcome = SuperLearner(library=library, n_folds=3, random_state=seed)
    _, g = _p_ok2(binary, n, seed)
    return outcome, g


def _p_ok4(binary, n, seed):
    """Cell B's second witness (rev A3-6): P-ok's outcome Super Learner, with a depth-2 booster that
    stops early on a 10% validation split (the A3-5 reserve, section 7.4)."""
    outcome, _ = L._p_ok(binary, n, seed)
    g = HistGradientBoostingClassifier(max_depth=2, max_iter=1000, learning_rate=0.1, min_samples_leaf=40,
                                       early_stopping=True, validation_fraction=0.1, n_iter_no_change=20,
                                       random_state=seed)
    return outcome, g


PIPES = dict(L.PIPELINES)
PIPES["P-qg"] = L.Pipeline("P-qg", _p_qg, cross_fit=True)
PIPES["P-ok2"] = L.Pipeline("P-ok2", _p_ok2, cross_fit=True)
PIPES["P-ok3"] = L.Pipeline("P-ok3", _p_ok3, cross_fit=True)
PIPES["P-ok4"] = L.Pipeline("P-ok4", _p_ok4, cross_fit=True)
#: Pipelines whose outcome learner is a Super Learner: their fits record the ensemble weights.
SL_PIPES = {"P-ok", "P-ok2", "P-ok3", "P-ok4"}

ESTIMANDS = {"ate": ATE, "att": ATT, "ey1": lambda: CounterfactualMean(treatment=1)}


def fit(law, pipeline, frame, seed, target="ate"):
    """The pipeline's TMLE fit, with the options of ``_learner_assessment_laws.fit``."""
    spec = PIPES[pipeline]
    binary = law == "L2"
    outcome, treatment = spec.learners(binary, len(frame), seed)
    design = PointTreatment(outcome="Y", treatment="A", adjustment=L.COVARIATES)
    options = {"cross_fit": spec.cross_fit, "random_state": seed}
    if spec.cross_fit:
        options["n_folds"] = L.N_FOLDS
    if not binary:
        options["q_bounds"] = L.Q_BOUNDS
    if pipeline in SL_PIPES:  # keep the fold learners to read the ensemble weights; estimates unchanged
        options["keep_learners"] = True
    res = (CausalStudy(frame, design=design).identify(ESTIMANDS[target]())
           .estimate(outcome_learner=outcome, treatment_learner=treatment, **options))
    return res, res[target]


def sl_weights(res):
    """The outcome Super Learner's weights, averaged over the cross-fitting folds; None otherwise."""
    kept = getattr(res, "fitted_learners", None)
    if kept is None:
        return None
    folds = kept["outcome"]
    per = [folds[k].weights for k in folds]
    return {name: float(np.mean([w[name] for w in per])) for name in per[0]}


def _add(total, w):
    if w is not None:
        for name, x in w.items():
            total[name] = total.get(name, 0.0) + x


def fit_seed(*parts) -> int:
    return int(np.random.SeedSequence([D.code(*parts)]).generate_state(1)[0] % (2**31 - 1))


# ------------------------------------------------------------------- generated propensity


def library_member(kind, seed):
    if kind == "main":
        return LogisticRegression(max_iter=2000)
    if kind == "pairwise":
        return make_pipeline(StandardScaler(), PolynomialFeatures(2, interaction_only=True, include_bias=False),
                             LogisticRegression(C=100.0, max_iter=5000))
    if kind == "spline":
        return make_pipeline(SplineTransformer(n_knots=5, degree=3), LogisticRegressionCV(max_iter=2000))
    if kind == "hgb":
        return HistGradientBoostingClassifier(early_stopping=True, random_state=seed)
    raise ValueError(kind)


def select(X, A, seed, mode, yours, bounds):
    """Cross-fitted propensity by out-of-fold log loss over the library plus "yours" (2.1 item 2)."""
    n = len(A)
    folds = list(StratifiedKFold(D.FOLDS, shuffle=True, random_state=seed).split(X, A))
    members = ["main", "pairwise", "spline", "hgb"]
    if mode == "nopair":
        members = ["main", "spline", "hgb"]
    oof, loss = {}, {}
    for kind in members + ["yours"]:
        p = np.empty(n)
        for tr, te in folds:
            model = yours() if kind == "yours" else library_member(kind, seed)
            p[te] = model.fit(X[tr], A[tr]).predict_proba(X[te])[:, 1]
        oof[kind] = p
        q = np.clip(p, 1e-6, 1 - 1e-6)
        loss[kind] = -(A * np.log(q) + (1 - A) * np.log(1 - q))
    names = list(oof)
    chosen = min(names, key=lambda k: loss[k].mean())
    paired = {k: float(np.std(loss[k] - loss[chosen], ddof=1) / np.sqrt(n)) for k in names}
    gap = float(loss["yours"].mean() - loss[chosen].mean())
    tied = bool(chosen == "yours" or gap <= paired["yours"])
    if mode == "main":
        e, used = oof["main"], "main(forced)"
    elif mode == "leak":
        e = HistGradientBoostingClassifier(early_stopping=True, random_state=seed).fit(X, A).predict_proba(X)[:, 1]
        used = "hgb(in-sample)"
    else:
        e, used = oof[chosen], chosen
    e = np.clip(e, bounds[0], bounds[1])
    table = dict(names=names, log_loss={k: float(loss[k].mean()) for k in names}, paired_se=paired,
                 chosen=chosen, used=used, yours_tied=tied,
                 clipped_share=float(np.mean((e <= bounds[0]) | (e >= bounds[1]))))
    return e, table


# ----------------------------------------------------------------------- reference effect


def reference(X, A, Y, e, seed, binary):
    """Cross-fitted AIPW of both arm means with HGB per arm (2.1 item 3). Returns p0, p1, q, note."""
    q = np.empty((len(A), 2))
    for tr, te in StratifiedKFold(D.FOLDS, shuffle=True, random_state=seed + 1).split(X, A):
        for a in (0, 1):
            idx = tr[A[tr] == a]
            if binary:
                m = HistGradientBoostingClassifier(random_state=seed).fit(X[idx], Y[idx].astype(int))
                q[te, a] = m.predict_proba(X[te])[:, 1]
            else:
                q[te, a] = HistGradientBoostingRegressor(random_state=seed).fit(X[idx], Y[idx]).predict(X[te])
    p1 = float(np.mean(q[:, 1] + A * (Y - q[:, 1]) / e))
    p0 = float(np.mean(q[:, 0] + (1 - A) * (Y - q[:, 0]) / (1 - e)))
    note = "aipw"
    if binary:
        if not (0 < p0 < 1 and 0 < p1 < 1):
            note = "plug-in fallback"
            p0 = p0 if 0 < p0 < 1 else float(q[:, 0].mean())
            p1 = p1 if 0 < p1 < 1 else float(q[:, 1].mean())
        if not (0 < p0 < 1 and 0 < p1 < 1):
            note = "refused: a reference arm mean is 0 or 1"
    return p0, p1, q, note


# ------------------------------------------------------------------------- imputation


def unit_means(A, Y, p0, p1, binary, tau=None):
    """Each row's expected potential outcomes m_{a i} (2.1 item 4). ``tau``: per-row effect (cate)."""
    if not binary:
        t = (p1 - p0) if tau is None else tau
        m = np.column_stack([Y - A * t, Y + (1 - A) * t])
        return np.clip(m, *L.Q_BOUNDS)
    m = np.empty((len(A), 2))
    if p1 >= p0:
        ratio, up = p0 / p1, (p1 - p0) / (1 - p0)
        m[:, 1] = np.where(A == 1, Y, Y + (1 - Y) * up)
        m[:, 0] = np.where(A == 1, Y * ratio, Y)
    else:
        ratio, up = p1 / p0, (p0 - p1) / (1 - p1)
        m[:, 0] = np.where(A == 0, Y, Y + (1 - Y) * up)
        m[:, 1] = np.where(A == 0, Y * ratio, Y)
    return m


def draw_outcome(A, Y, p0, p1, binary, m, a_new, rng):
    if not binary:
        return np.where(a_new == 1, m[:, 1], m[:, 0])
    u = rng.random(len(A))
    if p1 >= p0:
        ratio, up = p0 / p1, (p1 - p0) / (1 - p0)
        y1 = np.where(A == 1, Y, np.maximum(Y, (u < up).astype(float)))
        y0 = np.where(A == 1, Y * (u < ratio), Y)
    else:
        ratio, up = p1 / p0, (p0 - p1) / (1 - p1)
        y0 = np.where(A == 0, Y, np.maximum(Y, (u < up).astype(float)))
        y1 = np.where(A == 0, Y * (u < ratio), Y)
    return np.where(a_new == 1, y1, y0)


# ---------------------------------------------------------------------------- readings


def _cp(hits, r):
    lo = 0.0 if hits == 0 else float(stats.beta.ppf(0.025, hits, r - hits + 1))
    hi = 1.0 if hits == r else float(stats.beta.ppf(0.975, hits + 1, r - hits))
    return [hits / r, lo, hi]


def place(lo, hi, band):
    if band[0] <= lo and hi <= band[1]:
        return "inside"
    if lo > band[1] or hi < band[0]:
        return "outside"
    return "not shown inside"


def target_terms(target, e, m, G, Q1, Q0):
    """Truth, centred effect term t_i and remainder term b_i for each shipped target (2.3)."""
    taub = m[:, 1] - m[:, 0]
    if target == "ate":
        psi_n = float(taub.mean())
        t = taub - psi_n
        b = (e - G) * ((m[:, 1] - Q1) / G + (m[:, 0] - Q0) / (1 - G))
    elif target == "att":
        pbar = float(e.mean())
        psi_n = float(np.sum(e * taub) / np.sum(e))
        t = e * (taub - psi_n) / pbar
        b = (e - G) * (m[:, 0] - Q0) / ((1 - G) * pbar)
    elif target == "ey1":
        psi_n = float(m[:, 1].mean())
        t = m[:, 1] - psi_n
        b = (e - G) * (m[:, 1] - Q1) / G
    else:
        raise ValueError(target)
    return psi_n, t, b


def readings(psi, se, psi_n, t, b, jitter_rng):
    """The three readings with U_n (2.3 items 3 and 4), plus the plain and U-jittered versions."""
    n = len(t)
    bc = b - b.mean()
    U = float(np.sum((t + bc) ** 2) / n**2)
    delta = float(np.sum(t**2) / n**2)
    J = max(0.0, delta + 2.0 * float(np.sum(t * bc)) / n**2)
    sd = float(psi.std(ddof=1))
    bU, _, _ = band_readings(psi, se, psi_n, BANDS, truth_variance=U)
    b0, r0, c0 = band_readings(psi, se, psi_n, BANDS)
    k = sd / np.sqrt(sd**2 + U)
    z = jitter_rng.standard_normal(len(psi))
    cov_shipped = _cp(int(np.sum(np.abs(psi - psi_n - np.sqrt(J) * z) <= D.CRITICAL * se)), len(psi))
    cov_U = _cp(int(np.sum(np.abs(psi - psi_n - np.sqrt(U) * z) <= D.CRITICAL * se)), len(psi))
    out = dict(
        sd=sd, U=U, delta=delta, J=J, U_over_s2=U / sd**2, delta_over_s2=delta / sd**2, J_over_s2=J / sd**2,
        bias=[bU.estimate, bU.lower, bU.upper],
        bias_plain=[b0.estimate, b0.lower, b0.upper],
        se_ratio=[r0.estimate * k, r0.lower * k, r0.upper * k],
        se_ratio_plain=[r0.estimate, r0.lower, r0.upper],
        coverage=cov_shipped, coverage_U=cov_U,
        coverage_plain=[c0.estimate, c0.lower, c0.upper],
    )
    bb, sb, cb = (-D.BIAS_BAND, D.BIAS_BAND), D.SE_BAND, D.COVERAGE_BAND
    out["places"] = dict(bias=place(*out["bias"][1:], bb), se_ratio=place(*out["se_ratio"][1:], sb),
                         coverage=place(*out["coverage"][1:], cb),
                         bias_plain=place(*out["bias_plain"][1:], bb),
                         coverage_plain=place(*out["coverage_plain"][1:], cb))
    out["fail"] = dict(
        bias=out["places"]["bias"] == "outside",
        coverage=out["places"]["coverage"] == "outside",
        se_ratio=out["places"]["se_ratio"] == "outside",
        bias_plain=out["places"]["bias_plain"] == "outside",
        coverage_plain=out["places"]["coverage_plain"] == "outside",
        right_signed=bool(out["bias"][1] > D.BIAS_BAND or out["coverage"][2] < D.COVERAGE_BAND[0]),
        se_short=bool(out["se_ratio"][2] < D.SE_BAND[0]),
    )
    return out


# ------------------------------------------------------------------------------- tasks


def run_sample(stream, a, index, R):
    """One reassignment sample of one arm: the construction, R refits, and the readings."""
    t0 = time.time()
    law, n = D.CELLS[a["cell"]]
    binary = law == "L2"
    seed = D.sample_seed(stream, a["block"], index)
    real = L.draw_law(law, n, seed, slope=D.SLOPE)
    X = real[COLS].to_numpy(float)
    A = real["A"].to_numpy(float)
    Y = real["Y"].to_numpy(float)
    rec = dict(kind="sample", stream=stream, arm=a["name"], cell=a["cell"], law=law, n=n,
               pipeline=a["pipeline"], mode=a["mode"], effect=a["effect"], target=a["target"],
               role=a["role"], block=a["block"], index=index, sample_seed=seed, R=R)
    # The user's fit on the real sample: its recorded g bounds set the clip.
    user_res, user_est = fit(law, a["pipeline"], real, fit_seed(stream, seed, a["name"], "user"), a["target"])
    bounds = tuple(float(x) for x in user_res.config.g_bounds)
    rec["g_bounds"] = list(bounds)
    rec["user_estimate"] = [float(user_est.psi), float(user_est.std_error)]
    rec["sl_weights_user"] = sl_weights(user_res)

    def yours():
        return PIPES[a["pipeline"]].learners(binary, n, fit_seed(stream, seed, "yours"))[1]

    e, table = select(X, A.astype(int), seed % (2**31 - 1), a["mode"], yours, bounds)
    rec["selection"] = table
    p0, p1, q, note = reference(X, A.astype(int), Y, e, seed % (2**31 - 1), binary)
    rec["reference"] = dict(p0=p0, p1=p1, note=note)
    if note.startswith("refused"):
        rec["status"] = "refused"
        rec["secs"] = time.time() - t0
        return rec
    tau = None
    if a["effect"] == "cate":
        if binary:
            raise ValueError("cate is refused for binary outcomes")
        d = q[:, 1] - q[:, 0]
        tau = d + ((p1 - p0) - float(d.mean()))
    m = unit_means(A, Y, p0, p1, binary, tau)
    rng = np.random.default_rng([D.code(stream, seed, a["name"], "draws")])
    G = np.zeros(n); Q1 = np.zeros(n); Q0 = np.zeros(n)
    psi, se, plug = [], [], []
    wsum = {}
    failed = 0
    for r in range(R):
        while True:
            a_new = (rng.random(n) < e).astype(float)
            if 0 < a_new.sum() < n:
                break
        y_new = draw_outcome(A, Y, p0, p1, binary, m, a_new, rng)
        frame = real.copy()
        frame["A"] = a_new
        frame["Y"] = y_new
        try:
            res, est = fit(law, a["pipeline"], frame, fit_seed(stream, seed, a["name"], r), a["target"])
            nu = res.nuisance
            sc = nu.scaler
            q1 = sc.lower + sc.range * np.asarray(nu.outcome.arms[1.0], dtype=float)
            q0 = sc.lower + sc.range * np.asarray(nu.outcome.arms[0.0], dtype=float)
            g = np.clip(np.asarray(nu.propensity.arm(1.0), dtype=float), *bounds)
        except Exception as exc:  # a failed refit is counted, never refilled
            failed += 1
            rec.setdefault("refit_errors", []).append(f"{r}: {type(exc).__name__}: {exc}"[:300])
            continue
        psi.append(float(est.psi)); se.append(float(est.std_error))
        _add(wsum, sl_weights(res))
        G += g; Q1 += q1; Q0 += q0
        plug.append(float(np.mean(q1 - q0)))
    rec["failed_refits"] = failed
    k = len(psi)
    if k < 3:
        rec["status"] = "too few refits"
        rec["secs"] = time.time() - t0
        return rec
    G /= k; Q1 /= k; Q0 /= k
    psi = np.asarray(psi); se = np.asarray(se)
    psi_n, t, b = target_terms(a["target"], e, m, G, Q1, Q0)
    jr = np.random.default_rng([D.code(stream, seed, a["name"], "jitter")])
    rd = readings(psi, se, psi_n, t, b, jr)
    rec.update(status="ok", psi_n=psi_n, readings=rd,
               mean_b_sd=float(b.mean()) / rd["sd"],
               rmse_g_e=float(np.sqrt(np.mean((G - e) ** 2))),
               recovery=float(1 - np.mean((G - e) ** 2) / np.var(e)),
               plugin_bias_sd=((float(np.mean(plug)) - psi_n) / rd["sd"]) if a["target"] == "ate" else None,
               sl_weights_refits={name: x / k for name, x in wsum.items()} or None,
               psi=psi.tolist(), se=se.tolist(), secs=time.time() - t0,
               cleverly=os.path.abspath(cleverly.__file__))
    return rec


def run_entry(stream, e, chunk, draws):
    """One chunk of an entry direct simulation on the real law."""
    t0 = time.time()
    law, n = D.CELLS[e["cell"]]
    psi, se, errs, weights = [], [], [], []
    for j in range(chunk * draws, (chunk + 1) * draws):
        seed = D.sample_seed(stream, e["block"], j)
        frame = L.draw_law(law, n, seed, slope=D.SLOPE)
        try:
            res, est = fit(law, e["pipeline"], frame, fit_seed(stream, seed, e["name"]))
        except Exception as exc:
            errs.append(f"{j}: {type(exc).__name__}: {exc}"[:300])
            continue
        psi.append(float(est.psi)); se.append(float(est.std_error))
        weights.append(sl_weights(res))
    rec = dict(kind="entry", stream=stream, arm=e["name"], cell=e["cell"], law=law, n=n,
               pipeline=e["pipeline"], index=chunk, draws=draws, psi=psi, se=se, errors=errs,
               secs=time.time() - t0)
    if any(w is not None for w in weights):
        rec["sl_weights"] = weights
    return rec


_TRUTH = {}


def truth(law):
    if law not in _TRUTH:
        _TRUTH[law] = float(L.truth(law, slope=D.SLOPE))
    return _TRUTH[law]
