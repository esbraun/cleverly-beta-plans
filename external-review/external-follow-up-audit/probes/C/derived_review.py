"""Fixed point-contrast and frame probes, using the worker's pinned CSVs. No study."""

import csv
import json
import sys
import warnings
from pathlib import Path

from sklearn.linear_model import LogisticRegression

from cleverly import CausalStudy, CounterfactualMean, CrossFitting, Inference
from cleverly import ModelSpec, PointTreatment, TMLEMethod
from cleverly.datasets import make_binary_outcome


def emit(test, **fields):
    print(json.dumps(dict(test=test, **fields), default=str, allow_nan=False))


def read(study, table):
    path = Path(sys.argv[1]) / "tests" / "canonical" / study / (table + ".csv")
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def inventory():
    for study in ("tmle3", "full_refit_bootstrap", "band_t_reference"):
        cells = read(study, "properties")
        if study == "band_t_reference":
            cells = [c for c in cells if c["cell"].startswith("ordinary_binary__")]
        emit(study, properties=[[c["property"], c["cell"], c["role"], c["n"]]
                                for c in cells])
        if study != "band_t_reference":
            rows = read(study, "summary")
            emit(study, published=[[r["implementation"], r["scenario"], r["estimand"],
                                    r["n"], r["coverage"]] for r in rows])


def fit(question, kind=None):
    band = (Inference(simultaneous=False) if kind is None else
            Inference(simultaneous=True, multiplier_kind=kind, band_reference="t"))
    return question.estimate(method=TMLEMethod(
        models=ModelSpec(outcome_learner=LogisticRegression(max_iter=1000),
                         treatment_learner=LogisticRegression(max_iter=1000)),
        cross_fitting=CrossFitting(enabled=False), inference=band), random_state=75183)


def report(tag, estimate, expected):
    emit(tag, expected_support=expected, observed=estimate.to_dict(),
         row=estimate.support.row, studies=estimate.support.evidence,
         reason=estimate.support.reason, display=repr(estimate))


def pair(p):
    # At least one event in two independent draws from the same intervention law.
    return (1 - p[1]) ** 2 - (1 - p[0]) ** 2


def contrast_check(question):
    r = fit(question)
    names = sorted(r.estimates, reverse=True)
    assert names in (["ey[1]", "ey[0]"], ["ey[1.0]", "ey[0.0]"], ["ey1", "ey0"]), names
    a, b = (r[k].psi for k in names)
    for k in names:
        report(k, r[k], "supported")
    diff = r.contrast(lambda p: p[0] - p[1], names)
    rr = r.ratio(*names)
    report("difference", diff, "supported")
    report("ratio", rr, "supported")
    h = r.contrast(pair, names, name="any_event_pair_difference")
    report("pair", h, "experimental or refusal absent dedicated evidence")
    v = r.covariance(names)
    g, j = 2 * (1 - a), -2 * (1 - b)
    var = g*g*v[0, 0] + 2*g*j*v[0, 1] + j*j*v[1, 1]
    emit("arithmetic", expected_difference=a-b, expected_ratio=a/b,
         expected_pair=(a-b)*(2-a-b), observed_pair=h.psi,
         gradient_se=float(var ** 0.5), observed_se=h.std_error,
         equal_rd_witness=[pair([.4, .2]), pair([.7, .5])],
         expected_witness=[.28, .16], same_record=h.support == diff.support)


def frame_check(question, kind):
    r = fit(question, kind)
    band = r.simultaneous
    frame = r.to_frame()
    emit(kind, expected_band="supported" if kind == "mammen" else "experimental",
         expected_frame="keep separate band status when including limits",
         band_label=band.support.label, band_reason=band.support.reason, limits=dict(band.bands),
         columns=list(frame.columns), rows=frame.to_dict(orient="records"),
         metadata=frame.attrs, summary=str(r.summary()))


inventory()
data, _ = make_binary_outcome(n=1000, seed=75182, backend="pandas")
question = CausalStudy(data, design=PointTreatment(
    outcome="Y", treatment="A", adjustment=("W1", "W2", "W3")
)).identify(CounterfactualMean())
for tag in ("contrast", "mammen", "rademacher"):
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        if tag == "contrast":
            contrast_check(question)
        else:
            frame_check(question, tag)
    emit(tag + "_warnings", messages=[str(w.message) for w in caught])
