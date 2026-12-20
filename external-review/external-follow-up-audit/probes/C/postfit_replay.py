"""Named multi-arm sensitivity and descriptive noise refits, with independent controls."""
import json
import sys
import warnings
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import pandas as pd
from scipy.special import expit
from sklearn.linear_model import LogisticRegression

import cleverly as cl
from cleverly.exceptions import CleverlyError
from cleverly.learners import random_partition

SEED, DRAW, NOISE = 47611, 814, 207
N, REPS = 1200, 3
TRACE = None
errors = []
count = 0


def emit(**row):
    def encode(x):
        if isinstance(x, np.generic):
            return x.item()
        if isinstance(x, np.ndarray):
            raise TypeError("no arrays in output")
        return str(x)
    line = json.dumps(row, default=encode)
    print(json.dumps(json.loads(line, parse_constant=str), allow_nan=False), flush=True)


class Traced(LogisticRegression):
    def fit(self, X, y, sample_weight=None):
        answer = super().fit(X, y, sample_weight=sample_weight)
        with Path(TRACE).open("a", encoding="utf8") as f:
            print(json.dumps([type(self).__name__, self.C, len(y), X.shape[1],
                              len(self.classes_)]), file=f)
        return answer


class Outcome(Traced):
    pass


class Treatment(Traced):
    pass


def step(case, fn, expect, refusal=False):
    global count
    count += 1
    TRACE.write_text("", encoding="utf8")
    out = {}
    value = None
    with warnings.catch_warnings(record=True) as seen:
        warnings.simplefilter("always")
        try:
            value = fn(out)
            out["outcome"] = "accepted"
            if refusal:
                errors.append(case)
        except Exception as exc:
            out.update(outcome="exception", kind=type(exc).__name__,
                       cleverly=isinstance(exc, CleverlyError), message=str(exc)[:900])
            if not (refusal and isinstance(exc, CleverlyError)):
                errors.append(case)
    trace = [json.loads(line) for line in TRACE.read_text(encoding="utf8").splitlines()]
    emit(case=case, expect=expect, trace=trace,
         warnings=[(w.category.__name__, str(w.message)) for w in seen], **out)
    return value


def fixture():
    g = np.random.default_rng(SEED)
    x, z = g.normal(size=(2, N))
    logits = np.column_stack([.4*x, .1*z, -.4*x+.2*z])
    weights = np.exp(logits)
    probs = weights/weights.sum(axis=1, keepdims=True)
    u = g.random(N)
    a = (u[:, None] > probs[:, :2].cumsum(axis=1)).sum(axis=1)
    y = g.binomial(1, expit(-.35+.75*(a-1)+.6*x-.5*z+.3*(a==2)*z))
    return pd.DataFrame(dict(x=x, z=z, A=a, Y=y))


def fit(frame, *, noise=None, trace=False, draw=DRAW, q=.28, g=1.7):
    adjustment = ("x", "z")
    if noise is not None:
        frame = frame.assign(extra=noise)
        adjustment += ("extra",)
    effect = cl.CausalStudy(frame, design=cl.PointTreatment(
        outcome="Y", treatment="A", adjustment=adjustment)).identify(cl.ATE(reference=1))
    plan = cl.SplitPlan.from_folds([random_partition(len(frame), 3, seed=draw)])
    Q, G = (Outcome, Treatment) if trace else (LogisticRegression, LogisticRegression)
    return effect.estimate(outcome_learner=Q(C=q, max_iter=1000),
        treatment_learner=G(C=g, max_iter=1000), n_folds=3, split_plan=plan,
        g_bounds=(.001, .999), simultaneous=False, n_jobs=1, random_state=SEED)


def maximum(a, b):
    return float(np.max(np.abs(np.asarray(a)-np.asarray(b))))


def capture(r):
    n = r.nuisance
    arrays = dict(propensity=n.propensity.values, outcome=n.outcome.observed,
                  folds=n.folds.assignment)
    for k, v in n.outcome.arms.items():
        arrays["initial-"+str(k)] = v
    for k, v in r.fluctuations.items():
        arrays["targeted-"+str(k)] = v.targeted.observed
        for name, values in v.targeted.arms.items():
            arrays["targeted-"+str(k)+"-"+str(name)] = values
    for k, v in r.estimates.items():
        arrays["curve-"+k] = v.influence_curve
    return {k: np.array(v, copy=True) for k, v in arrays.items()}


def discrepancies(r, arrays):
    now = capture(r)
    return dict(fields=len(now), same_keys=now.keys() == arrays.keys(),
                changed={k: maximum(now[k], arrays[k]) for k in now.keys() & arrays.keys()
                         if not np.array_equal(now[k], arrays[k], equal_nan=True)})


def selected(r):
    return {int(k.value): name for name, k in r.parameter_keys.items()}


def results(r):
    return {k: [e.psi, e.plugin_std_error] for k, e in r.estimates.items()}


def make_anchor(out):
    r = fit(frame, trace=True)
    out.update(n=r.n, estimates=results(r), keys={k: str(v) for k, v in r.parameter_keys.items()},
               support={k: [e.support.label, e.inference] for k, e in r.estimates.items()},
               groups=list(r.fluctuations), arms=r.nuisance.propensity.arms,
               propensity_range=[r.nuisance.propensity.values.min(), r.nuisance.propensity.values.max()],
               counts=np.bincount(r.nuisance.folds.assignment).tolist())
    return r


def save_load(r, file, arrays, out):
    path = TRACE.parent / file
    r.save(path)
    restored = cl.load(path)
    out.update(same_keys=r.parameter_keys == restored.parameter_keys,
               same_table=r.to_frame().equals(restored.to_frame()),
               same_summary=str(r.summary()) == str(restored.summary()),
               retained=discrepancies(restored, arrays), estimates=results(restored),
               replay=str(restored.replayability.summary()),
               capabilities=[(c.operation, c.available, str(c.status), c.requires_arguments,
                              c.requires_replay, c.reason)
                             for facade in (restored.diagnostics, restored.sensitivity)
                             for c in facade.capabilities
                             if c.operation in ("refute", "elements", "omitted_confounding")])
    return restored


def independent(out):
    data = {}
    rng = np.random.default_rng(NOISE)
    for index in range(REPS):
        noise = rng.normal(size=N)
        expected = fit(frame, noise=noise)
        for name, pair in results(expected).items():
            data.setdefault(name, []).append(pair)
        if index == 0:
            out["first_perturbed_controls"] = {}
            for tag, opts in [("wrong_Q", dict(q=.001)), ("wrong_g", dict(g=.001)),
                              ("redraw", dict(draw=DRAW+1))]:
                altered = fit(frame, noise=noise, **opts)
                out["first_perturbed_controls"][tag] = {
                    name: np.subtract(pair, results(expected)[name]).tolist()
                    for name, pair in results(altered).items()}
    out["expected"] = data
    return data


def sensitivity(r, which, out):
    alias = names[which]
    e = r.sensitivity.elements(estimand=alias, nu2_estimator="doubly_robust")
    out.update(asked=alias, returned=e.estimand, used=e.nu2_estimator)
    g = r.nuisance.propensity
    arm = {int(r.data.arm_label(a)): g.values[:, j] for j, a in enumerate(g.arms)}
    # Valid on this complete, unweighted design with no active probability bounds.
    a = frame.A.to_numpy()
    def h(j):
        return (a == j)/arm[j] - (a == 1)/arm[1]
    expected = h(which)
    m = 1/arm[which] + 1/arm[1]
    nu = np.mean(2*m-expected**2)
    out.update(representer_error=maximum(e.riesz_representer, expected),
               wrong_arm=maximum(e.riesz_representer, h(2-which)),
               nu2=[e.nu2, nu], strength=e.max_bias)
    targets = {group: fl.targeted.observed for group, fl in r.fluctuations.items()}
    y = frame.Y.to_numpy()
    out.update(sigma2=e.sigma2, targeted={k: np.mean((y-q)**2) for k, q in targets.items()},
               wrong_initial=np.mean((y-r.nuisance.outcome.observed)**2))
    out["bounds"] = []
    for strength in (0., .04):
        b = r.sensitivity.omitted_confounding(estimand=alias, cf_y=strength, cf_d=strength,
                                             nu2_estimator="doubly_robust")
        out["bounds"].append(dict(estimand=b.estimand, inference=b.inference, psi=b.psi,
            estimate=r[alias].psi, lower=b.lower, upper=b.upper, strength=strength,
            halfwidth=e.max_bias*strength/np.sqrt(1-strength)))


def refute(r, which, out, seed=NOISE):
    alias = names[which] if which is not None else "ate"
    report = r.diagnostics.refute(estimand=alias, tests=("random_common_cause",),
                                  n_replicates=REPS, random_state=seed)
    test, = report.tests
    row = np.column_stack([test.values, test.standard_errors])
    out.update(asked=alias, report=report.estimand, test=test.estimand, seed=report.random_state,
               test_name=test.name, original=test.original, pairs=row.tolist(), passed=test.passed,
               rung=test.rung, inference=test.inference, summary=str(report.summary()),
               refit_warnings=[(w.category, w.message, w.count) for w in report.refit_warnings])
    if which is not None:
        out.update(estimate=r[alias].psi, fit_status=r[alias].inference)
        if reference is not None:
            out.update(delta=(row - np.asarray(reference[alias])).tolist(),
                       wrong_arm=maximum(row, reference[names[2-which]]))


def evaluate(r, tag, which):
    if r is None:
        emit(case="blocked", tag=tag)
        return
    step(tag+"-elements", lambda out: sensitivity(r, which, out),
         "same named target, targeted residuals and inverse weights, zero then widened bound")
    step(tag+"-noise", lambda out: refute(r, which, out),
         "no fits, same cached report" if tag == "warm" else
         "three fresh noise fits, intended roles, same points and spreads as direct fits")


def run():
    global frame, names, reference
    frame = fixture()
    r = step("anchor", make_anchor, "opposite signs for arms 0 and 2 versus arm 1")
    if r is None:
        emit(case="blocked", tag="anchor")
        return
    names = selected(r)
    arrays = capture(r)
    cold = step("cold-save", lambda out: save_load(r, "cold", arrays, out),
                "unchanged artifacts before any sensitivity or noise call")
    def ordinary(out):
        plain = fit(frame)
        out.update(estimates=results(plain), comparison=discrepancies(plain, arrays))
    step("uninstrumented", ordinary, "ordinary logistic regression agrees with traced models")
    reference = step("independent", independent,
                     "three directly augmented fits, one-arm and learner controls separate")
    step("unnamed", lambda out: refute(r, None, out),
         "ambiguous bare ate refused before refit", refusal=True)
    evaluate(r, "live", 2)
    warm = step("warm-save", lambda out: save_load(r, "warm", arrays, out),
                "same results and stored reports after named calls")
    evaluate(cold, "cold", 2)
    evaluate(warm, "warm", 2)
    if warm is not None:
        evaluate(warm, "other-arm", 0)
        step("other-seed", lambda out: refute(warm, 2, out, NOISE+1),
             "new refits and changed draws at fixed alias")
        warm.assessment_cache.clear()
        evaluate(warm, "cleared", 2)
        step("final", lambda out: out.update(retained=discrepancies(warm, arrays)),
             "original nuisance predictions, targeting, folds and influence unchanged")


if __name__ == "__main__":
    emit(case="revision", plans=sys.argv[1], seed=SEED, split=DRAW, noise=NOISE, replicates=REPS)
    with TemporaryDirectory() as tmp:
        TRACE = Path(tmp)/"trace"
        try:
            run()
        except Exception as exc:
            errors.append("probe")
            emit(case="probe-error", kind=type(exc).__name__, message=str(exc)[:900])
    emit(case="end", attempted=count, inspect=errors)
