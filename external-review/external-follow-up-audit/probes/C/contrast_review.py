"""Independent public-API contrast and band review on two seeded fixtures."""
import json
import sys
import warnings
from dataclasses import asdict

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.special import expit
from sklearn.linear_model import LinearRegression, LogisticRegression

import cleverly as cl
from cleverly import plotting
from cleverly.inference import Transform


def emit(**record):
    wire = json.dumps(record, default=str)
    print(json.dumps(json.loads(wire, parse_constant=str), allow_nan=False), flush=True)


def plot(e):
    fig = plotting.forest(e)
    try:
        fig.canvas.draw()
        ax = fig.axes[0]
        return dict(axis=ax.get_xlabel(), scale=ax.get_xscale(),
                    rows=[t.get_text() for t in ax.get_yticklabels()],
                    notes=list(plotting.notes(fig)))
    finally:
        plt.close(fig)


def estimate(e, expected, curve):
    try:
        p = e.pvalue
    except ValueError as exc:
        p = str(exc)
    return dict(expected=float(expected), observed=e.psi, se=e.std_error, ci=e.ci,
                curve_error=float(np.max(np.abs(e.influence_curve - curve))),
                p_default=p, support=asdict(e.support), inference=e.inference,
                frame=e.to_frame().to_dict("records"))


def point(**opts):
    seed = 47610
    rng = np.random.default_rng(seed)
    w, z = rng.standard_normal((2, 1200))
    a = rng.binomial(1, expit(.65*w - .4*z))
    y = rng.binomial(1, expit(-1 + .75*a + .5*w - .5*z))
    study = cl.CausalStudy(pd.DataFrame({"A": a, "W": w, "Z": z, "Y": y}),
                           design=cl.PointTreatment(treatment="A", outcome="Y",
                                                    adjustment=("W", "Z")))
    return study.estimate(cl.CounterfactualMean(), n_folds=3, simultaneous=True,
                          n_jobs=1, random_state=seed,
                          treatment_learner=LogisticRegression(random_state=seed, max_iter=1000),
                          outcome_learner=LogisticRegression(random_state=seed, max_iter=1000),
                          **opts)


def point_contrasts(r, case):
    names = ["ey[1]", "ey[0]"]
    a, b = (r[n] for n in names)
    x, y = a.psi, b.psi
    dx, dy = a.influence_curve, b.influence_curve
    q = lambda p: p[0]/p[1]
    grad = lambda p: np.array([1/p[1], -p[0]/p[1]**2])
    log_curve = dx/x - dy/y
    for label, e, truth, curve in [
        ("difference", r.contrast(lambda p: p[0]-p[1], names), x-y, dx-dy),
        ("native", r.ratio(*names), x/y, log_curve),
        ("declared", r.contrast(q, names, scale="ratio", gradient=grad), x/y, log_curve),
        ("guide", r.contrast(q, names, transform=Transform.log()), x/y, log_curve),
        ("logged", r.contrast(q, names, gradient=grad, transform=Transform.log()), x/y, log_curve),
        ("reciprocal", r.contrast(lambda p: 1/(p[0]-p[1]), names,
                                  name="number per extra event", scale="level"),
         1/(x-y), (dy-dx)/(x-y)**2),
        ("fraction", r.contrast(lambda p: (p[0]-p[1])/p[0], names,
                                name="excess fraction", scale="fraction"),
         1-y/x, y*dx/x**2 - dy/x),
    ]:
        out = estimate(e, truth, curve)
        if label in ("native", "declared", "guide", "logged"):
            out["p_one"] = e.wald_test(null=1.).pvalue
            out["p_other"] = e.wald_test(null=1.5).pvalue
        if case == "ordinary":
            out["plot"] = plot(e)
            if label in ("reciprocal", "fraction"):
                out["summary"] = str(e.summary())
        emit(case=case, contrast=label, **out)


def bands(r, case, reference, seen):
    band = r.simultaneous
    table = r.to_frame()
    rows = ["estimand", "psi", "ci_lower", "ci_upper", "support"]
    limits = ["simultaneous_lower", "simultaneous_upper"]
    expected = np.array([band.bands[n] for n in table.estimand])
    emit(case=case, expect="row and band eligibility distinguishable in export",
         point_support=asdict(r["ey[1]"].support), band=asdict(band.support),
         scales=band.scales, columns=list(table), table=table.to_dict("records"),
         frame_attrs=table.attrs, summary=str(r.summary()),
         point_same=table[rows].equals(reference[rows]),
         band_same=table[limits].equals(reference[limits]),
         matches_band=np.array_equal(table[limits].to_numpy(), expected),
         wrong_pair_matches=np.array_equal(table[limits].to_numpy(), expected[::-1]),
         fit_warnings=[str(w.message) for w in r.fit_warnings],
         emitted=[str(w.message) for w in seen])


def trial(form):
    rng = np.random.default_rng(19)
    trial_member = np.arange(2200) < 200
    a = rng.binomial(1, .5, len(trial_member)) * trial_member
    w = rng.standard_normal((2200, 3))
    y = w[:, 0] - .25*w[:, 1] + .75*a + .5*(1-trial_member) + rng.standard_normal(2200)
    names = ("risk", "age", "visits")
    frame = pd.DataFrame(w, columns=list(names), index=rng.permutation(2200)+2200)
    frame = frame.assign(score=y, program=a, trial=trial_member.astype(int))
    design = cl.TrialWithExternalData(outcome="score", treatment="program",
                                      adjustment=names, source="trial")
    spec = cl.ModelSpec(outcome_learner=LinearRegression(),
                        treatment_learner=LogisticRegression(max_iter=1000))
    method = cl.AdaptiveTMLEMethod(form=form, models=spec, runtime=cl.Runtime(random_state=19))
    r = cl.CausalStudy(frame, design=design).identify(cl.TrialATE(population="trial")).estimate(
        method=method)
    original = r["ate"]
    for sign in (1., 2., -1.):
        alias = "reverse effect" if sign < 0 else None
        e = r.contrast(lambda p: sign*p[0], ["ate"], name=alias, gradient=lambda p: np.array([sign]))
        emit(case=form, factor=sign, parent=original.psi, parent_ci=original.ci,
             expected_ci=sorted(sign*v for v in original.ci),
             same_reason=e.support.reason == original.support.reason,
             plot=plot(e), **estimate(e, sign*original.psi, sign*original.influence_curve))


if __name__ == "__main__":
    emit(case="revision", plans=sys.argv[1], point=47610, trial=19,
         expect="measured targets distinguished from extra functions, each interval described for its target")
    for case, options in [("ordinary", {}), ("identity-band", {"band_scale": "identity"}),
                          ("truncated", {"g_bounds": (.35, .65)})]:
        with warnings.catch_warnings(record=True) as seen:
            warnings.simplefilter("always")
            result = point(**options)
            if case == "ordinary":
                reference = result.to_frame()
            bands(result, case, reference, seen)
        if case != "identity-band":
            point_contrasts(result, case)
    for form in ("cv", "pooled"):
        trial(form)
    emit(case="end")
