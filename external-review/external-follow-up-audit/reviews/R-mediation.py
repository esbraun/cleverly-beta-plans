"""Fixed data, no coverage claims. Compare routes to mediation risk ratios."""

import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression, LogisticRegression

from cleverly import CausalStudy, InterventionalMediation, MediatedTreatment, NaturalMediation
from cleverly.inference.results import ratio_contrast, smooth_contrast


rng = np.random.default_rng(819)
n = 2000
w = rng.binomial(1, 0.5, n)
a = rng.binomial(1, 0.45 + 0.1 * w)
m = rng.binomial(1, 0.25 + 0.35 * a + 0.1 * w)
y = rng.binomial(1, 0.15 + 0.1 * a + 0.35 * m + 0.1 * w)
study = CausalStudy(
    pd.DataFrame(dict(W=w, A=a, M=m, Y=y)),
    design=MediatedTreatment(outcome="Y", treatment="A", mediators=("M",), adjustment=("W",)),
)
fit = study.estimate(
    NaturalMediation(scale="ratio"),
    outcome_learner=LogisticRegression(),
    treatment_learner=LogisticRegression(),
    pseudo_learner=LinearRegression(),
    random_state=819,
)
top, bottom = "ey_med[a=1,m=1]", "ey_med[a=1,m=0]"
ref = fit["nie_rr"]
kw = dict(n=fit.n, alpha=fit.alpha)
div = lambda p: p[0] / p[1]
grad = lambda p: np.array([1 / p[1], -p[0] / p[1] ** 2])
opts = dict(scale="ratio", gradient=grad)
print("blocks expected supported", [(fit[k].support.label, fit[k].support.row) for k in (top, bottom)])
for route, e in [
    ("native", ref),
    ("result.ratio", fit.ratio(top, bottom)),
    ("result.contrast", fit.contrast(div, [top, bottom], **opts)),
    ("ratio_contrast", ratio_contrast(fit.estimates, top, bottom, name="rebuilt", **kw)),
    ("smooth_contrast", smooth_contrast(fit.estimates, div, [top, bottom], **opts, **kw)),
    # Keep the same estimand but feed the function an already experimental input.
    ("smooth_identity", smooth_contrast(fit.estimates, lambda p: p[0], ["nie_rr"],
                                        gradient=lambda p: np.ones(1), scale="ratio", **kw)),
]:
    reported = np.array([e.psi, e.std_error, *e.ci])
    target = np.array([ref.psi, ref.std_error, *ref.ci])
    print(route, "expected experimental", e.support.label, reported.tolist(),
          "same within 1e-12", np.allclose(reported, target, rtol=0, atol=1e-12),
          "max IC difference", np.max(np.abs(e.influence_curve - ref.influence_curve)),
          "reason", e.support.reason)

# Change only the estimand class. Does the same no-confounder branch gain evidence?
other = study.estimate(
    InterventionalMediation(scale="ratio"),
    outcome_learner=LogisticRegression(),
    treatment_learner=LogisticRegression(),
    pseudo_learner=LinearRegression(),
    random_state=819,
)
print("no Z", "natural", fit.functional, "interventional", other.functional)
for nat, inter in [("nde_rr", "ide_rr"), ("nie_rr", "iie_rr"), ("nte_rr", "ite_rr"),
                   ("nie_rr", "result.ratio")]:
    e = fit[nat]
    f = other.ratio(top, bottom) if inter == "result.ratio" else other[inter]
    print(nat, inter, "expected experimental for both", e.support.label, f.support.label,
          "identical reported estimates", (e.psi, e.std_error, e.ci) == (f.psi, f.std_error, f.ci),
          "max IC difference", np.max(np.abs(e.influence_curve - f.influence_curve)),
          "interventional", f.psi, f.ci, f.support.reason)

# Exercise the indexed API on the family with licensed risk ratios.
z = rng.binomial(1, 0.3 + 0.25 * a + 0.05 * w)
m = rng.binomial(1, 0.2 + 0.3 * a + 0.1 * w + 0.15 * z)
y = rng.binomial(1, 0.15 + 0.1 * a + 0.3 * m + 0.1 * w + 0.1 * z)
r = CausalStudy(
    pd.DataFrame(dict(W=w, A=a, Z=z, M=m, Y=y)),
    design=MediatedTreatment(outcome="Y", treatment="A", mediators=("M",),
                             adjustment=("W",), intermediate_confounder="Z"),
).estimate(
    InterventionalMediation(),
    outcome_learner=LogisticRegression(),
    treatment_learner=LogisticRegression(),
    intermediate_learner=LogisticRegression(),
    pseudo_learner=LinearRegression(),
    random_state=819,
)
low = "ey_med[a=0,m=0]"
for label, u, v in [("ide", bottom, low), ("iie", top, bottom), ("ite", top, low)]:
    forward, reverse = r.ratio(u, v), r.ratio(v, u)
    print(label, "expected supported reciprocal", forward.support.label, reverse.support.label,
          "products of estimates and mirrored CI endpoints", forward.psi * reverse.psi,
          np.array(forward.ci) * np.array(reverse.ci)[::-1],
          "max abs log IC sum", np.max(np.abs(forward.influence_curve + reverse.influence_curve)))
print("OR expected experimental", r.ratio(top, bottom, kind="or").support.label)
print("fraction expected experimental", r.contrast(div, ["iie", "ite"]).support.label)
for u, v in [("iie", "ite"), (top, "ite"), (top, top)]:
    try:
        t = r.ratio(u, v)
        print(u, v, "expected refusal or trivial self-ratio", t.psi, t.ci, t.support.label)
    except ValueError as exc:
        print(u, v, "refusal", str(exc))
