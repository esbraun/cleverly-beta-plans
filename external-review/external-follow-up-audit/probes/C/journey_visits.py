"""B4. Coefficient and regimen contrasts plus two prescribed paired noise refits."""
import sys
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly.exceptions import CapabilityError
from cleverly.msm import MSM

sys.path.insert(0, str(Path(__file__).resolve().parent))
from journey_common import attempt, check, cl, compare, emit, loaded, run

SEED, NOISE, N = 48004, 48304, 1800
plans = {"none": 0, "first": (1, 0), "both": 1}


def duration(plan, horizon, covariates):
    return np.column_stack([np.ones(len(covariates)),
        np.full(len(covariates), {"none": 0, "first": 1, "both": 2}[plan])])


def data():
    rng = np.random.default_rng(SEED)
    x = rng.uniform(-1., 1., N)
    a = rng.binomial(1, .48+.17*x)
    l = .45*x + .35*a + rng.uniform(-.5, .5, N)
    b = rng.binomial(1, .45+.22*l)
    y = rng.binomial(1, .23+.1*x+.16*a+.08*l+.11*b)
    return pd.DataFrame(dict(x=x, a=a, l=l, b=b, y=y))


def fit(msm, extra=None, *, method=None):
    f = data()
    baseline = ("x",)
    if extra is not None:
        if isinstance(extra, tuple):
            extra, nodes = extra
            f["u0"], f["u1"] = nodes.T
        f["u"] = extra
        baseline += ("u",)
    tv = (("u0",), ("l", "u1")) if "u0" in f else ((), ("l",))
    design = cl.LongitudinalTreatment(treatment=("a", "b"), baseline=baseline,
        time_varying=tv, outcome="y")
    if msm:
        line = MSM(design=duration, terms=("intercept", "treated"), design_kind="known")
        target = cl.MSMProjection(line, regimens=plans)
    else:
        target = cl.RegimeMean(plans)
    return cl.CausalStudy(f, design=design).identify(target).estimate(
        method=method or ("tmle" if msm else "sdr"), outcome_learner=LogisticRegression(C=.45),
        pseudo_learner=LinearRegression(), treatment_learner=LogisticRegression(C=1.6),
        n_folds=3, n_jobs=1, random_state=SEED)


def exercise(msm):
    prefix = "MSM" if msm else "SDR"
    r = fit(msm)
    b = loaded(r)
    # Deliberately select in a different order than the declaration.
    if msm:
        names = ["msm_regimen[treated]", "msm_regimen[intercept]"]
        weights = np.array([2., 1.])
    else:
        names = ["ey_regimen[both]", "ey_regimen[none]"]
        weights = np.array([1., -1.])
    check(prefix+" parent", r.to_frame().equals(b.to_frame()) and
          r.config.estimator == b.config.estimator, estimator=b.config.estimator,
          rows=b.to_frame().to_dict("records"))
    if msm:
        check("coefficients", b.coefficients().equals(r.coefficients()))

    def contrast():
        def derive(obj):
            return obj.contrast(lambda x: float(weights @ x), names, gradient=lambda x: weights)
        u, v = derive(r), derive(b)
        values = np.array([r[k].psi for k in names])
        ic = np.column_stack([r[k].influence_curve for k in names])
        cov = r.covariance(names)
        compare(prefix+" covariance", b.covariance(names), cov, exact=True)
        compare(prefix+" value", v.psi, weights @ values)
        compare(prefix+" switched input", v.psi, weights @ values[::-1], different=True)
        compare(prefix+" curve", v.influence_curve, ic @ weights)
        compare(prefix+" variance", v.plugin_std_error**2, weights @ cov @ weights)
        check(prefix+" derived labels", u.to_frame().equals(v.to_frame()),
              result=v.to_frame().to_dict("records"))
    attempt(prefix+" contrast", contrast)
    if msm:
        attempt("coefficient RR", lambda: b.ratio(*names), refusal=CapabilityError,
                hint="working model")
    else:
        def ratio():
            rr = b.ratio(*names)
            compare("SDR ratio", rr.psi, r[names[0]].psi/r[names[1]].psi)
            compare("SDR ratio log curve", rr.influence_curve,
                    r[names[0]].influence_curve/r[names[0]].psi -
                    r[names[1]].influence_curve/r[names[1]].psi)
            check("SDR ratio labels", rr.to_frame().equals(r.ratio(*names).to_frame()),
                  result=rr.to_frame().to_dict("records"))
        attempt("SDR mean ratio", ratio)

    def refit():
        target = names[0]
        args = dict(estimand=target, tests=("random_common_cause",), n_replicates=2,
                    noise_nodes=True, random_state=NOISE)
        report = b.diagnostics.refute(**args)
        test, = report.tests
        actual = np.column_stack([test.values, test.standard_errors])
        check(prefix+" refit routing", test.estimand == report.estimand == target and
              report.random_state == NOISE and test.name == "random_common_cause" and
              test.passed is None and test.rung == "L0", summary=str(report.summary()),
              refit_warnings=[(w.category, w.message, w.count) for w in report.refit_warnings])
        compare(prefix+" original", test.original, r[target].psi)
        def pair(obj, key=target):
            return [obj[key].psi, obj[key].plugin_std_error]
        rng = np.random.default_rng(NOISE)
        draws = [(rng.normal(size=N), rng.normal(size=(N, 2))) for _ in range(2)]
        refs = [fit(msm, d) for d in draws]
        compare(prefix+" direct node refits", actual, [pair(ref) for ref in refs])
        compare(prefix+" wrong name", actual, [pair(ref, names[1]) for ref in refs], different=True)
        compare(prefix+" baseline only", actual[0], pair(fit(msm, draws[0][0])), different=True)
        compare(prefix+" unperturbed", actual[0], pair(r), different=True)
        if not msm:
            compare("wrong sequential estimator", actual[0],
                    pair(fit(False, draws[0], method="tmle")), different=True)
    attempt(prefix+" refit", refit)


if __name__ == "__main__":
    run(SEED, N, {"SDR": lambda: exercise(False), "MSM": lambda: exercise(True)})
