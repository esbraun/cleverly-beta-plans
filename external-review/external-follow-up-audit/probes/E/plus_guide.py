"""Check the printed cross-fitting suggestion on two fixed outcome scales."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import warnings

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from plus_pilot import DummyClassifier, Ridge, TMLE, generate


def fingerprint(frame):
    return hashlib.sha256(frame.to_csv(index=True, lineterminator="\n").encode()).hexdigest()


def emit(**values):
    print(json.dumps(values, allow_nan=False, sort_keys=True), flush=True)


def messages(caught):
    return [[x.category.__name__, str(x.message)] for x in caught]


def check(index, source, names, fit_seed, cross, bounds):
    frame = source.copy(deep=True)
    row = dict(event="call", index=index, cross_fit=cross, requested_bounds=bounds,
               fingerprint=fingerprint(frame), predictors=fingerprint(frame.drop(columns=["Y"])))
    options = {} if bounds is None else {"q_bounds": bounds}
    phase = "fit"
    captured = []
    rendered = []
    try:
        with warnings.catch_warnings(record=True) as captured:
            warnings.simplefilter("always")
            result = TMLE(outcome_learner=Ridge(alpha=1), treatment_learner=DummyClassifier(strategy="prior"),
                          estimands=("ate",), reference=0, random_state=fit_seed, simultaneous=False,
                          cross_fit=cross, n_jobs=1, **options).fit(
                              frame, outcome="Y", treatment="A", covariates=list(names)).single()
        phase = "render"
        with warnings.catch_warnings(record=True) as rendered:
            warnings.simplefilter("always")
            e = result["ate"]
            cfg = result.config
            row.update(psi=float(e.psi), ci=[float(v) for v in e.ci], inference=e.inference,
                       supplied=bool(e.supplies_inference), support=e.support.label,
                       reason=e.support.reason, limits=e.support.limits, row=e.support.row,
                       resolved_bounds=cfg.q_bounds, fitted_cross_fit=bool(cfg.cross_fit),
                       n_folds=int(cfg.n_folds), table=result.to_frame().to_string(index=True, max_colwidth=None))
            for key, summary in (("short", result.summary()), ("full", result.summary(detail="full"))):
                row[key] = str(summary)
                row[key+"_codes"] = [note.code for note in summary.notes]
            row["status"] = "returned"
    except Exception as exc:
        row.update(status=phase+"_error", error=type(exc).__name__, message=str(exc))
        refusal = getattr(exc, "refusal", None)
        if refusal is not None:
            row.update(refusal=refusal.reason.value, condition=refusal.condition, alternative=refusal.alternative)
    row.update(fit_warnings=messages(captured), render_warnings=messages(rendered),
               after=fingerprint(frame), unchanged=fingerprint(source) == row["fingerprint"])
    emit(**row)


def main():
    pin = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
    assert pin == sys.argv[1]
    frame, names, q, g, fit_seed, sites, _, seed = generate("w25", 0, 712713)
    assert sites is None and len(frame) == 500 and len(names) == 25
    assert isinstance(q, Ridge) and q.alpha == 1 and isinstance(g, DummyClassifier) and g.strategy == "prior"
    score = frame.copy(deep=True)
    score["Y"] = .5 + np.arctan(frame["Y"])/np.pi
    assert ((score["Y"] > 0) & (score["Y"] < 1)).all()
    emit(event="start", plans=pin, index=712713, seed=seed, fit_seed=fit_seed, names=list(names),
         original=fingerprint(frame), bounded=fingerprint(score))
    for index, (data, cross, bounds) in enumerate((
            (frame, False, None), (frame, True, None), (score, False, (0, 1)),
            (score, True, (0, 1)), (score, True, None)), start=1):
        check(index, data, names, fit_seed, cross, bounds)
    emit(event="complete", calls=5, original=fingerprint(frame), bounded=fingerprint(score))


if __name__ == "__main__":
    main()
