"""Fixed comparisons on public scalar results. All files are local to the worker."""
import json
import sys
import warnings
from pathlib import Path
from tempfile import TemporaryDirectory

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.special import expit
from sklearn.linear_model import LinearRegression, LogisticRegression
import cleverly as cl
from cleverly import plotting
from cleverly.exceptions import CleverlyError
from cleverly.inference import Transform
from cleverly.longitudinal import DynamicRegimen, each_node

SEED = 47610
CASES = ("means", "truncated", "greedy", "panel", "mediation", "trial-cv", "trial-pooled")
issues = []


def encode(x):
    if isinstance(x, np.generic):
        return x.item()
    if isinstance(x, np.ndarray):
        raise TypeError("do not export arrays")
    return str(x)


def emit(**row):
    line = json.dumps(row, default=encode)
    print(json.dumps(json.loads(line, parse_constant=str), allow_nan=False), flush=True)


def error(exc):
    return dict(error=type(exc).__name__, cleverly=isinstance(exc, CleverlyError),
                message=str(exc)[:900])


def read(fn):
    try:
        return fn()
    except Exception as exc:
        return error(exc)


def logit():
    return LogisticRegression(max_iter=1000, random_state=SEED)


def point(case):
    g = np.random.default_rng(SEED)
    x, z = g.normal(size=(2, 1200))
    a = g.binomial(1, expit(.65*x - .4*z))
    y = g.binomial(1, expit(-1 + .75*a + .5*x - .5*z))
    frame = pd.DataFrame(dict(A=a, W=x, Z=z, Y=y))
    study = cl.CausalStudy(frame, design=cl.PointTreatment(
        treatment="A", outcome="Y", adjustment=("W", "Z")))
    kwargs = dict(random_state=SEED, n_jobs=1)
    if case == "greedy":
        method = cl.CollaborativeTMLEMethod(
            models=cl.ModelSpec(outcome_learner=logit(), treatment_learner=logit()),
            strategy="greedy")
        return study.estimate(cl.CounterfactualMean(), method=method, cross_fit=False, **kwargs)
    if case == "truncated":
        kwargs.update(g_bounds=(.35, .65))
    return study.estimate(cl.CounterfactualMean(), outcome_learner=logit(),
                          treatment_learner=logit(), n_folds=3, simultaneous=True, **kwargs)


def panel():
    g = np.random.default_rng(SEED)
    n = 900
    age = g.normal(size=n)
    x = g.normal(size=n)
    a = g.binomial(1, expit(.25*x))
    z = .3*age + .4*a + g.normal(size=n)
    b = g.binomial(1, expit(.3*z))
    y = g.binomial(1, expit(-.7+.4*a+.6*b+.4*z))
    f = pd.DataFrame(dict(pid=np.repeat(np.arange(n), 2), t=np.tile([10, 20], n),
        age=np.repeat(age, 2), x=np.column_stack([x, z]).ravel(),
        A=np.column_stack([a, b]).ravel(), Y=np.repeat(y, 2)))
    s = cl.CausalStudy(f, design=cl.LongPanel(unit="pid", time="t", baseline=["age"],
        time_varying=["x"], treatment="A", outcome="Y"))
    threshold = .1
    rule = DynamicRegimen("guided", each_node(
        lambda h, t: (h[f"x@{t}"] > threshold).astype(int), 2), rule_kind="known")
    return s.estimate(cl.RegimeMean({"always": 1, "never": 0, "guided": rule}),
        outcome_learner=logit(), treatment_learner=logit(), pseudo_learner=LinearRegression(),
        n_folds=3, n_jobs=1, random_state=SEED, simultaneous=True)


def mediation():
    g = np.random.default_rng(0)
    n = 2000
    w, v = g.normal(size=(2, n))
    a = g.binomial(1, expit(.4*w-.3*v))
    z = g.binomial(1, expit(-.4+a+.5*w))
    m = .5*a+.6*z+.3*w+g.normal(size=n)
    y = g.binomial(1, expit(-.8+.5*a+.4*z+.5*m+.3*v))
    f = pd.DataFrame(dict(W1=w, W2=v, A=a, Z=z, M=m, Y=y))
    s = cl.CausalStudy(f, design=cl.MediatedTreatment(outcome="Y", treatment="A",
        mediators=("M",), adjustment=("W1", "W2"), intermediate_confounder="Z"))
    return s.estimate(cl.InterventionalMediation(), outcome_learner=LogisticRegression(),
        treatment_learner=LogisticRegression(), intermediate_learner=LogisticRegression(),
        pseudo_learner=LinearRegression(), random_state=0)


def trial(form):
    g = np.random.default_rng(19)
    n = 2200
    t = np.arange(n) < 200
    a = g.binomial(1, .5, n) * t
    w = g.normal(size=(n, 3))
    y = w[:, 0] - .25*w[:, 1] + .75*a + .5*(1-t) + g.normal(size=n)
    f = pd.DataFrame(w, columns=["risk", "age", "visits"], index=g.permutation(n)+2200)
    f = f.assign(score=y, program=a, trial=t.astype(int))
    s = cl.CausalStudy(f, design=cl.TrialWithExternalData(outcome="score", treatment="program",
        adjustment=("risk", "age", "visits"), source="trial"))
    models = cl.ModelSpec(outcome_learner=LinearRegression(),
                          treatment_learner=LogisticRegression(max_iter=1000))
    method = cl.AdaptiveTMLEMethod(models=models, form=form, runtime=cl.Runtime(random_state=19))
    return s.identify(cl.TrialATE(population="trial")).estimate(method=method)


def build(case):
    if case.startswith("trial-"):
        return trial(case.split("-")[1])
    if case == "mediation":
        return mediation()
    if case == "panel":
        return panel()
    return point(case)


def figure(*items, **opts):
    fig = plotting.forest(*items, **opts)
    try:
        fig.canvas.draw()
        return dict(notes=list(plotting.notes(fig)), texts=[t.get_text() for t in fig.texts],
                    axes=[dict(x=ax.get_xlabel(), scale=ax.get_xscale(),
                               ticks=[t.get_text() for t in ax.get_yticklabels()],
                               texts=[t.get_text() for t in ax.texts]) for ax in fig.axes])
    finally:
        plt.close(fig)


def record(e):
    return dict(name=e.name, n=e.n, psi=e.psi, plugin=e.plugin_std_error, scale=e.scale,
                inference=e.inference, support=e.support.label, supplies=e.supplies_inference,
                se=read(lambda: e.std_error), ci=read(lambda: e.ci),
                p=read(lambda: e.pvalue), row=read(lambda: e.to_frame().to_dict("records")))


def maximum(a, b):
    return float(np.max(np.abs(np.asarray(a)-np.asarray(b))))


def compare(result, names, pieces, out):
    estimates = [result[k] for k in names]
    v = np.array([e.psi for e in estimates])
    curves = np.stack([e.influence_curve for e in estimates])
    c = result.covariance(names)
    out.update(covariance=c.tolist(), diagonal_error=maximum(np.diag(c),
               [e.plugin_std_error**2 for e in estimates]),
               reverse_error=maximum(result.covariance(names[::-1]), c[::-1, ::-1]),
               asymmetry=maximum(c, c.T), rule=[e.covariance_rule for e in estimates])
    out["derived"] = {}
    for label, fn, value, grad in pieces:
        def one():
            e = fn()
            d = dict(estimate=record(e), expected=value, delta=e.psi-value,
                     curve_error=maximum(e.influence_curve, grad @ curves),
                     variance_expected=float(grad @ c @ grad),
                     variance_delta=e.plugin_std_error**2-float(grad @ c @ grad),
                     ignoring_correlation=float((grad**2) @ np.diag(c)))
            if label in ("rr", "log", "inverse"):
                d.update(test1=read(lambda: e.wald_test(null=1.).pvalue),
                         test_changed=read(lambda: e.wald_test(null=1.5).pvalue))
            if label in ("difference", "log", "rr", "twice"):
                d["plot"] = read(lambda: figure(e))
            return d
        out["derived"][label] = read(one)
    if len(v) > 1:
        out["wrong_order_control"] = float(v[1] - v[0])


def derive(case, result):
    out = {}
    if case.startswith("trial"):
        names = list(result.estimates)
        e = result[names[0]]
        pieces = [(label, lambda factor=factor: result.contrast(lambda x: factor*x[0], names,
                  gradient=lambda x: np.array([factor])), factor*e.psi, np.array([factor]))
                  for label, factor in (("identity", 1.), ("twice", 2.))]
        out["ratio_expected_refusal"] = read(lambda: record(result.ratio(names[0], names[0])))
    else:
        if case == "panel":
            names = ["ey_regimen[always]", "ey_regimen[never]"]
        elif case == "mediation":
            names = ["ey_med[a=1,m=1]", "ey_med[a=0,m=0]"]
            out["total"] = record(result["ite"])
        else:
            names = [next(k for k, key in result.parameter_keys.items() if key.value == j)
                     for j in (1, 0)]
        x, y = [result[k].psi for k in names]
        pieces = [
            ("difference", lambda: result.contrast(lambda p: p[0]-p[1], names,
              gradient=lambda p: np.array([1., -1.])), x-y, np.array([1., -1.])),
            ("rr", lambda: result.ratio(*names), x/y, np.array([1/x, -1/y])),
            ("inverse", lambda: result.ratio(*names[::-1]), y/x, np.array([-1/x, 1/y])),
            ("odds", lambda: result.ratio(*names, kind="or"), x*(1-y)/(y*(1-x)),
             np.array([1/(x*(1-x)), -1/(y*(1-y))])),
        ]
        if case != "mediation":
            pieces.append(("log", lambda: result.contrast(lambda p: p[0]/p[1], names,
                transform=Transform.log(), gradient=lambda p: np.array([1/p[1], -p[0]/p[1]**2])),
                x/y, np.array([1/x, -1/y])))
    out["selection"] = names
    compare(result, names, pieces, out)
    return out


def panel_arrays(r):
    rep = r.repeats[0]
    fields = {"ids": r.data.unit_ids, "folds": rep.folds.assignment}
    for k, fit in rep.fits.items():
        for attr in ("assignment", "cumulative", "cumulative_unbounded"):
            fields[k, attr] = getattr(fit, attr)
        for step in fit.steps:
            for attr in ("initial", "targeted", "clever", "pseudo_outcome", "trained_on"):
                fields[k, step.time, attr] = getattr(step, attr)
    for i, values in enumerate(rep.mechanism.treatment):
        for k, prob in values.items():
            fields[k, i, "propensity"] = prob
    return fields


def panel_checks(r, loaded):
    a, b = panel_arrays(r), panel_arrays(loaded)
    frame = loaded.data.to_long_panel()
    exp = (frame["x"].to_numpy() > .1).astype(int).reshape(-1, 2)
    guided = next(v for v in loaded.repeats[0].fits.values()
                  if np.min(v.assignment) != np.max(v.assignment))
    return dict(panel_equal=same_frame(frame, r.data.to_long_panel()), arrays=len(a),
                same_keys=a.keys() == b.keys(),
                changed=[str(k) for k in a if k not in b or not np.array_equal(a[k], b[k], equal_nan=True)],
                guided_error=int(np.sum(guided.assignment != exp)),
                wrong_rule=int(np.sum(guided.assignment != (1-exp))))


def same_frame(a, b):
    try:
        pd.testing.assert_frame_equal(a, b, check_exact=True)
        return True
    except AssertionError:
        return False


def snapshot(case, r):
    band = getattr(r, "simultaneous", None)
    family_checks = {}
    if case in ("mediation", "trial-cv", "trial-pooled"):
        family_checks.update(
            support_report=read(lambda: r.diagnostics.support().to_frame().to_dict("records")
                                if case == "mediation" else repr(r.diagnostics.support())),
            sensitivity=read(lambda: str(r.sensitivity.evalue().summary())),
            refute=read(lambda: str(r.diagnostics.refute(
                tests=("random_common_cause",), n_replicates=3, random_state=0).summary())))
    if case == "mediation":
        family_checks["learner_check"] = read(lambda: str(r.diagnostics.learners(
            checks=("calibration", "history"), random_state=0).summary()))
    return dict(method=r.fitted_method, n=r.n,
                family_checks=family_checks,
                keys={name: str(k) for name, k in r.parameter_keys.items()},
                warnings=[(w.category, w.message, w.count) for w in r.fit_warnings],
                band=None if band is None else dict(support=band.support.label, scales=band.scales,
                    bounds=band.bands, critical=band.critical_value, alpha=band.alpha),
                table=read(lambda: r.to_frame().to_dict("records")),
                summary=read(lambda: str(r.summary())), plot=read(lambda: figure(r)),
                all_covariance=read(lambda: r.covariance().tolist()),
                rows={k: read(lambda e=e: record(e)) for k, e in r.estimates.items()},
                computed=read(lambda: derive(case, r)))


def perform(case, tmp, seen):
    r = build(case)
    counts = {"fit": len(seen)}
    path = tmp / (case+".joblib")
    r.save(path)
    loaded = cl.load(path)
    counts["after_load"] = len(seen)
    a = snapshot(case, r)
    counts["after_live"] = len(seen)
    b = snapshot(case, loaded)
    counts["after_loaded"] = len(seen)
    def same(k):
        return json.dumps(a[k], default=encode, sort_keys=True) == json.dumps(
            b[k], default=encode, sort_keys=True)
    def check_table():
        table = r.to_frame()
        changed = table.copy(deep=True)
        changed["psi"] = changed["psi"] + .125
        return dict(exact_frame=same_frame(table, loaded.to_frame()),
                    frame_control=same_frame(table, changed))
    names = list(r.estimates)
    first = r.estimates[names[0]].influence_curve
    out = dict(live=a, warning_offsets=counts, changed_on_load=[k for k in a if not same(k)],
               table_control=read(check_table),
               curve_control=maximum(first, first+.125),
               same_result_type=type(r) is type(loaded), same_method_type=type(r.method) is type(loaded.method),
               same_keys=r.parameter_keys == loaded.parameter_keys,
               curve_changes=[k for k in names if not np.array_equal(
                    r.estimates[k].influence_curve, loaded.estimates[k].influence_curve, equal_nan=True)])
    out["loaded_differences"] = {k: b[k] for k in out["changed_on_load"]}
    if case == "panel":
        out["trajectories"] = read(lambda: panel_checks(r, loaded))
    if case == "means":
        out["label_control"] = read(lambda: figure(r, loaded, labels=["original", "restored"]))
    return out


if __name__ == "__main__":
    emit(case="revision", plans=sys.argv[1], cases=CASES, point_panel=SEED, trial=19, mediation=0)
    with TemporaryDirectory() as d:
        for case in CASES:
            with warnings.catch_warnings(record=True) as seen:
                warnings.simplefilter("always")
                try:
                    out = perform(case, Path(d), seen)
                except Exception as exc:
                    issues.append(case)
                    out = error(exc)
                finally:
                    plt.close("all")
                emit(case=case, **out, emitted=[(w.category.__name__, str(w.message)) for w in seen])
    emit(case="end", attempted=len(CASES), inspect=issues)
