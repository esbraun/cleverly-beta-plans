"""Whole production path with one covariate scaled by s (review probe scaled.py, extended):
main against the rev 3 head (stream3), with each fit's largest fold condition number.

Prints, per s, fold count and estimand: the largest fold information condition (main's
``_stacks`` information, eigenvalues), the refusal keys, each side's correction and its relative
change from s = 1 (the invariance: the model is the same, so the bias of nu^2 is), the relative
main-head difference of the correction and of psi_nu2.
"""
import warnings; warnings.simplefilter("ignore")
import numpy as np, pytest
from sklearn.linear_model import LogisticRegression, LinearRegression
import cleverly.sensitivity.omitted_variable as ov
import cleverly.sensitivity._mechanism_stack as ms
from tests.unit.test_omitted_variable_plugin_second_order import wiring_frame, TMLE
import stream3 as stream2


def fit(s, cf):
    frame = wiring_frame(1000, 3)
    frame["W1"] = frame["W1"] * s
    return TMLE(outcome_learner=LinearRegression(),
                treatment_learner=LogisticRegression(C=np.inf, solver="newton-cholesky", tol=1e-12, max_iter=500),
                cross_fit=cf, n_folds=5, q_bounds=(-20.0, 20.0), g_bounds=(0.01, 0.99),
                estimands=("ate", "att"), simultaneous=False, random_state=0).fit(frame, outcome="Y", treatment="A").single()


def condition(res):
    nu = res.repeats[0].nuisance
    data = res.data
    arms = tuple(float(a) for a in nu.arms)
    rows = ms._fold_rows(nu.folds, data.n)
    worst = 0.0
    for f, (train, _) in zip(nu.treatment_fits, rows):
        design = ms._design(f, np.asarray(data.covariates, float))
        theta = ms._reference_form(f, len(arms))
        g = ms._softmax_reference(design, theta)
        stack = ms.LogisticStack(design, theta, ms._penalty_matrix(f, len(arms), design.shape[1]), g)
        v = np.linalg.eigvalsh(stack.information(np.asarray(train), np.asarray(data.weights, float)))
        worst = max(worst, v.max() / v.min())
    return worst


def el(res, key, streamed):
    with pytest.MonkeyPatch.context() as patch:
        if streamed:
            stream2.install(patch)
        return ov.sensitivity_elements(res, key, nu2_estimator="plugin")


base = {}
for cf in (False, True):
    for s in (1.0, 1e2, 2e2, 3e2, 4e2, 1e3, 1e4, 3e4, 6e4, 1e5):
        res = fit(s, cf)
        kappa = condition(res)
        for key in ("ate", "att"):
            m, h = el(res, key, False), el(res, key, True)
            km, kh = getattr(m.limit_refusal, "key", None), getattr(h.limit_refusal, "key", None)
            cm, ch = m.nu2_correction, h.nu2_correction
            if s == 1.0:
                base[(cf, key)] = (cm, ch)
            bm, bh = base[(cf, key)]
            def rel(a, b):
                return float("nan") if a is None or b is None else abs(a - b) / abs(b)
            psi = (float("nan") if m.psi_nu2 is None or h.psi_nu2 is None else
                   float(np.max(np.abs(np.asarray(m.psi_nu2) - np.asarray(h.psi_nu2))) / np.max(np.abs(np.asarray(m.psi_nu2)))))
            print(f"cf={int(cf)} s={s:7.0e} {key} cond {kappa:.2e} keys {km}/{kh} "
                  f"main {cm!r} head {ch!r} main_vs_s1 {rel(cm, bm):.1e} head_vs_s1 {rel(ch, bh):.1e} "
                  f"main_vs_head {rel(cm, ch):.1e} psi {psi:.1e} c {rel(cm, ch) / (np.finfo(float).eps * kappa):.2f} c_psi {psi / (np.finfo(float).eps * kappa):.2f}", flush=True)
