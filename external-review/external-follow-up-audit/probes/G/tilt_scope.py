"""One fixed sample, two confidence levels. Inspect tilt licensing, not coverage."""
import json
import sys
import traceback
import warnings
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.special import expit
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import PolynomialFeatures, StandardScaler

import cleverly as cl
from cleverly import plotting
from cleverly.estimators import TMLE

PIN = "e42b72ba6b8aea7dde178f4c02ab8eb85654a62e"
N, SEED = 4000, 48937
DEFAULT = (-2., -1.5, -1., -.5, -.25, 0., .25, .5, 1., 1.5, 2.)
# The expected column below predicts the pinned behavior. The evidence question
# is separate. Only common-direction gamma in {-1, 1, 2} at 95% was measured.
CASES = {
    "anchor": (.05, (1.,), None, True),
    "far": (.05, (5.,), None, True),
    "negative": (.05, (-2.,), None, True),
    "mixed": (.05, (5., 0., -1., 2., 1., -2.), None, True),
    "default": (.05, None, None, True),
    "explicit_equal": (.05, (1.,), {0: 1., 1: 1.}, False),
    "treated_only": (.05, (1.,), {0: 0., 1: 1.}, False),
    "level80": (.20, (1.,), None, True),
}
FIELDS = ("psi", "std_err", "ci_lower", "ci_upper")
flags = []


def emit(**record):
    def scalar(x):
        return x.item() if isinstance(x, np.generic) else str(x)
    wire = json.dumps(record, default=scalar)
    print(json.dumps(json.loads(wire, parse_constant=str), allow_nan=False), flush=True)


def attempt(label, fn):
    value, error = None, None
    with warnings.catch_warnings(record=True) as seen:
        warnings.simplefilter("always")
        try:
            value = fn()
        except Exception:
            error = traceback.format_exc()[-2400:]
            flags.append(label)
    emit(attempt=label, expected="returns", observed="error" if error else "returned",
         error=error, warnings=[(w.category.__name__, str(w.message)) for w in seen])
    return value


def check(label, condition, **details):
    if not condition:
        flags.append(label)
    emit(check=label, expected=True, observed=bool(condition), **details)


def same(a, b):
    u, v = np.asarray(a, float), np.asarray(b, float)
    return (u.size > 0 and u.shape == v.shape and np.isfinite(u).all()
            and np.isfinite(v).all() and np.allclose(u, v, atol=1e-10, rtol=1e-9))


def sample():
    # tests/studies/missingness_tilt_law.py, new fixed seed.
    g = np.random.default_rng(SEED)
    w = g.standard_normal(N)
    z = g.binomial(1, .5, N).astype(float)
    a = g.binomial(1, expit(.1 + .5*w - .4*z)).astype(float)
    m = g.binomial(1, expit(1.2 + .5*a + .25*w - .4*z))
    y = g.binomial(1, expit(-1.6 + .8*a + .6*w - .5*z + .5*a*w)).astype(float)
    return pd.DataFrame(dict(W1=w, W2=z, A=a, Delta=m, Y=np.where(m, y, np.nan)))


def fit(frame, alpha):
    def logit():
        return LogisticRegression(C=1e4, max_iter=5000)
    q = make_pipeline(PolynomialFeatures(2, interaction_only=True, include_bias=False),
                      StandardScaler(), logit())
    model = TMLE(estimands=("ey1", "ey0", "ate", "att", "rr"), outcome_learner=q,
                 treatment_learner=logit(), missingness_learner=logit(), cross_fit=False,
                 random_state=0, alpha_sig=alpha, n_jobs=1)
    result = model.fit(frame.copy(), outcome="Y", treatment="A", covariates=["W1", "W2"],
                       delta="Delta").single()
    e = result["ate"]
    emit(parent=alpha, inference=str(e.inference), support=e.support.label,
         psi=e.psi, se=e.std_error, ci=e.ci, row=e.to_dict())
    return result


def figure(t):
    fig = t.plot(estimand="ate")
    try:
        fig.canvas.draw()
        ax = fig.axes[0]
        bars = [c for c in ax.collections if c.get_gid() == "cleverly-interval"]
        return dict(notes=plotting.notes(fig), axis=ax.get_xlabel(),
                    labels=[c.get_label() for c in bars],
                    segments=[np.asarray(s).tolist() for c in bars for s in c.get_segments()])
    finally:
        plt.close(fig)


def inspect(label, result, spec):
    alpha, grid, direction, prediction = spec
    kwargs = {} if grid is None else {"gamma": grid}
    if direction is not None:
        kwargs["arm_gamma"] = direction
    tilt = result.sensitivity.missingness(estimands=("ate",), **kwargs)
    frame = tilt.to_frame()
    rows = frame.to_dict("records")
    short, full = str(tilt.summary()), str(tilt.summary(detail="full"))
    reading = dict(tilt.readings).get("ate")
    evidence = reading.evidence if reading is not None else None
    expected_grid = DEFAULT if grid is None else grid
    measured = [g for g in expected_grid if alpha == .05 and direction is None
                and g in (-1., 1., 2.)]
    emit(case=label, arguments=kwargs, level=tilt.level, descriptive=tilt.descriptive,
         expected_licensed_by_code=prediction, measured_nonzero_by_declaration=measured,
         reading=None if reading is None else dict(licensed=reading.licensed, rung=reading.rung,
                                                   plain=reading.plain, sentence=reading.sentence),
         evidence=None if evidence is None else dict(rule=evidence.rule, study=evidence.study,
                                                      instrument=evidence.instrument),
         rows=rows, attrs=frame.attrs, short=short, full=full)
    chart = attempt("plot "+label, lambda: figure(tilt))
    if chart is not None:
        emit(plot=label, **chart)
    check(label+" predicted reading", reading is not None and reading.licensed == prediction
          and tilt.descriptive == (() if prediction else ("ate",))
          and (not prediction or (reading.rung == "L2" and evidence is not None
                                   and evidence.rule == "contrast"
                                   and evidence.study[0] == "missingness-tilt-inference")))
    check(label+" predicted disclosure", ("descriptive" in short.lower()) == (not prediction)
          and chart is not None and ("descriptive" in " ".join(chart["notes"]).lower())
          == (not prediction))
    arms = [k for k in frame.columns if k.startswith("gamma[")]
    factors = [1., 1.] if direction is None else [direction[0], direction[1]]
    check(label+" grid", same(tilt.level, 1-alpha) and len(arms) == 2
          and tuple(row["gamma"] for row in rows) == expected_grid
          and all(row["estimand"] == "ate" and row["is_mar"] == (row["gamma"] == 0)
                  and same([row[k] for k in arms], np.asarray(factors)*row["gamma"])
                  for row in rows), arms=arms)
    numbers = {row["gamma"]: [row[k] for k in FIELDS] for row in rows}
    check(label+" intervals", len(numbers) == len(expected_grid) and
          all(np.isfinite(v).all() and v[1] > 0 and v[2] < v[0] < v[3]
              for v in numbers.values()))
    segments = [[[g, v[2]], [g, v[3]]] for g, v in sorted(numbers.items())]
    check(label+" plotted limits", chart is not None and same(chart["segments"], segments))
    return numbers


def pairs(observed, result):
    anchor = observed["anchor"][1.]
    default = observed["default"]
    parent = result["ate"]
    check("MAR row", same(default[0.], [parent.psi, parent.std_error, *parent.ci]))
    check("anchor in default", same(anchor, default[1.]))
    check("negative in default", same(observed["negative"][-2.], default[-2.]))
    check("explicit equal same numbers", same(anchor, observed["explicit_equal"][1.]))
    low = observed["level80"][1.]
    check("80 percent changes limits only", same(low[:2], anchor[:2])
          and np.isfinite([low, anchor]).all() and anchor[2] < low[2] < low[3] < anchor[3])
    for label, g in (("treated_only", 1.), ("negative", -2.), ("far", 5.)):
        other = observed[label][g]
        check(label+" moves point", np.isfinite([anchor, other]).all()
              and abs(other[0]-anchor[0]) > 1e-8)
    mixed = observed["mixed"]
    check("far in mixed", same(observed["far"][5.], mixed[5.]))
    check("default vs mixed", all(same(default[g], mixed[g]) for g in (-2., -1., 0., 1., 2.)))


def main():
    assert Path(cl.__file__).resolve().is_relative_to(Path(sys.argv[1]).resolve()/"src")
    frame = sample()
    emit(case="start", pin=PIN, seed=SEED, n=N, observed=int(frame.Delta.sum()),
         planned=list(CASES))
    fits = {alpha: attempt("fit "+str(alpha), lambda: fit(frame, alpha)) for alpha in (.05, .20)}
    observed = {}
    for name, spec in CASES.items():
        observed[name] = attempt(name, lambda: inspect(name, fits[spec[0]], spec))
    attempt("paired comparisons", lambda: pairs(observed, fits[.05]))
    emit(case="end", completed=[k for k, v in observed.items() if v is not None], inspect=flags)


if __name__ == "__main__":
    main()
