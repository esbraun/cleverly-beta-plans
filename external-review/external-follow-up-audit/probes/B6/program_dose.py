"""Single fixed dataset. Run with python -B, no study replications."""
from pathlib import Path
import tempfile
import platform
from importlib.metadata import version
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression, LinearRegression
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import cleverly as c
import cleverly.plotting as plots
from cleverly.interventions import Shift
from cleverly.dose_response import DoseResponse
from cleverly.sensitivity import ConfounderStrengthGrid

SEED = 61219


def cohort(n=800):
    g = np.random.default_rng(SEED)
    w = g.integers(0, 2, n)
    a = g.uniform(0, 5, n)
    r = g.integers(0, 2, n)
    z = g.binomial(1, .25 + .4*r)
    m = g.binomial(1, .1 + .2*r + .2*z + .05*a)
    y = g.binomial(1, .1 + .05*w + .05*a + .1*r + .1*z + .3*m)
    return pd.DataFrame(dict(W=w, A=a, R=r, Z=z, M=m, Y=y), index=5*g.permutation(n)+1)


def check(label, fn, limit=350):
    try:
        obj = fn()
        if isinstance(obj, matplotlib.figure.Figure):
            obj.canvas.draw()
            print(label, [(a.get_title(), a.get_ylabel(), a.get_legend_handles_labels()[1],
                           len(a.lines), len(a.collections)) for a in obj.axes],
                  [t.get_text() for t in obj.texts])
        else:
            print(label, str(obj)[:limit])
        return obj
    except Exception as exc:
        print(label, type(exc).__name__, str(exc)[:500])
    finally:
        plt.close("all")


def study(f):
    return c.CausalStudy(f, design=c.PointTreatment(
        outcome="Y", treatment="A", adjustment=("W",), treatment_kind="continuous"))


def mediated(f, treatment="R"):
    return c.CausalStudy(f, design=c.MediatedTreatment(
        outcome="Y", treatment=treatment, mediators=("M",),
        adjustment=("W", "A" if treatment == "R" else "R"),
        intermediate_confounder="Z")).identify(c.InterventionalMediation())


def curve(h=(.8, 1.2), doses=(1., 2.5, 4.)):
    return c.DoseResponseCurve(DoseResponse(
        doses=list(doses), bandwidths=list(h), support=(.5, 4.5)))


def fit(effect, **kw):
    return effect.estimate(outcome_learner=LogisticRegression(max_iter=500),
                           treatment_learner=LogisticRegression(max_iter=500),
                           random_state=SEED, n_jobs=1, **kw)


def post(tag, r):
    print(tag, repr(r), r.summary(), sep="\n")
    table = r.to_frame()
    print(table.to_string(index=False, max_colwidth=40))
    check("validate", lambda: r.validate())
    check("assess", lambda: r.assess())
    check("influence", lambda: r.diagnostics.influence())
    if tag == "mediation":
        check("learner checks", lambda: r.diagnostics.learners(
            checks=("calibration", "history"), random_state=SEED).summary())
        print("IDE + IIE - ITE (expect 0)", r["ide"].psi+r["iie"].psi-r["ite"].psi)
        for plot in (plots.overlap, plots.calibration, plots.curve, plots.balance, plots.weights):
            check(plot.__name__, lambda: plot(r))
    if tag == "dose":
        print("band", r.band.support, "points", [e.support.label for e in r.estimates.values()])
        for band in (None, "none"):
            fig = plots.curve(r, band=band)
            check(f"notes {band}", lambda: plots.notes(fig), 1800)
            print("annotations", [t.get_text() for ax in fig.axes for t in ax.texts])
    check("curve" if tag == "dose" else "forest",
          lambda: (plots.curve if tag == "dose" else plots.forest)(r))
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "analysis.joblib"
        r.save(path)
        rr = c.load(path)
        print("restored frame, summary, keys, warnings (expect True)",
              table.equals(rr.to_frame()), str(rr.summary()) == str(r.summary()),
              r.parameter_keys == rr.parameter_keys, str(r.fit_warnings) == str(rr.fit_warnings))
        check("loaded plot", lambda: (plots.curve if tag == "dose" else plots.forest)(rr))
        if tag != "shift":
            check("sensitivity expect refusal", lambda: rr.sensitivity.run_all())
            check("refute expect refusal", lambda: rr.diagnostics.refute(random_state=SEED))
        else:
            alias = "ate_policy[up half vs natural course]"
            check("positivity", lambda: rr.diagnostics.positivity())
            check("refute", lambda: rr.diagnostics.refute(
                estimand=alias, tests=("placebo",), n_replicates=3, random_state=SEED).summary())
            grid = ConfounderStrengthGrid(treatment=(0., .25), outcome=(0., .25))
            s = check("confounding", lambda: rr.sensitivity.simulated_confounding(
                estimand=alias, grid=grid, random_state=SEED))
            if s is not None:
                check("surface", lambda: s.to_frame(), 1000)
                check("confounding plot", lambda: plots.confounding(s))


if __name__ == "__main__":
    print(platform.python_version(), c.__file__, c.__version__)
    for package in ("pandas", "numpy", "scipy", "scikit-learn", "matplotlib"):
        print(package, version(package))
    f = cohort()
    original = f.copy(deep=True)
    st = study(f)
    policy = c.ModifiedTreatmentPolicyEffect((
        Shift(0., cap=None, name="natural course"), Shift(.5, cap=4., name="up half")))
    print("Truth: shift .02275, curve .307 + .065*d, IDE .14, IIE .084, ITE .224")
    for tag, task in [
        ("shift", lambda: fit(st.identify(policy), n_folds=5)),
        ("dose", lambda: fit(st.identify(curve()), density_bins=10, n_folds=5, n_multiplier=2000)),
        ("mediation", lambda: fit(mediated(f), intermediate_learner=LogisticRegression(),
                                  pseudo_learner=LinearRegression())),
    ]:
        result = check(tag, task, 130)
        if result is not None:
            check(tag+" post-fit", lambda: post(tag, result))
        print("frame unchanged (expect True)", original.equals(f))
