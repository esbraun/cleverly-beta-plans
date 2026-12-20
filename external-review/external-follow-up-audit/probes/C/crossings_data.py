"""C: fixed public role, design-matrix and panel comparisons, no raw rows."""
import json
import sys
import warnings

import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression, LogisticRegression

from cleverly import ATE, CausalStudy, LongPanel, PointTreatment, RegimeContrast
from cleverly.exceptions import CleverlyError
from cleverly.learners import GLM

SEED = 47503
rng = np.random.default_rng(SEED)
count = 0
errors = []


def emit(case, **values):
    try:
        line = json.dumps(dict(case=case, **values), allow_nan=False)
    except ValueError:
        errors.append(case)
        line = json.dumps(json.loads(json.dumps(dict(case=case, **values)),
                                     parse_constant=str), allow_nan=False)
    print(line, flush=True)


def unchanged(left, right):
    try:
        pd.testing.assert_frame_equal(left, right, check_exact=True)
    except AssertionError:
        return False
    return True


def measure(case, frame, design, *, refuse=(), fit=None, compare=None, expect=None):
    global count
    count += 1
    out = dict(expect=expect or ("named refusal" if refuse else "accept"),
               columns=refuse, rows=len(frame))
    snapshot = frame.copy(deep=True)
    result = None
    stage = "ingest"
    with warnings.catch_warnings(record=True) as seen:
        warnings.simplefilter("always")
        try:
            study = CausalStudy(frame, design=design)
            data = study.data
            stage = "inspect"
            out.update(n=int(data.n), outcome="accepted")
            if isinstance(design, PointTreatment) and not design.phase_two:
                out.update(retained=list(data.covariate_names), dropped=list(data.dropped_covariates),
                           absent_y=int((~data.observed).sum()),
                           absent_a=int((~data.treatment_recorded).sum()))
            if fit == "panel":
                back = data.to_long_panel().reset_index(drop=True)
                truth = clean.sort_values(["person", "visit"]).reset_index(drop=True)
                truth["mass"] = truth.mass / truth.mass.mean()
                out.update(sorted_ids=bool(np.array_equal(data.unit_ids, np.unique(clean.person))),
                           times=list(map(int, data.panel.decision_times)),
                           mismatched=[k for k in truth if k not in back or len(back) != len(truth)
                                       or not np.allclose(back[k].to_numpy(dtype=float),
                                                          truth[k].to_numpy(dtype=float),
                                                          rtol=0, atol=1e-12, equal_nan=True)])
            if fit:
                stage = "fit"
                if fit == "panel":
                    result = study.estimate(
                        RegimeContrast({"always": 1, "never": 0}, reference="never"),
                        outcome_learner=LogisticRegression(max_iter=1000),
                        pseudo_learner=LinearRegression(), treatment_learner=LogisticRegression(),
                        censoring_learner=LogisticRegression(), n_folds=3, simultaneous=False,
                        n_jobs=1, random_state=SEED)
                else:
                    models = dict(outcome_learner=GLM(), treatment_learner=GLM())
                    if fit == "missing":
                        models = dict(outcome_learner=LogisticRegression(),
                                      treatment_learner=LogisticRegression(),
                                      missingness_learner=LogisticRegression())
                    result = study.identify(ATE()).estimate(
                        **models, cross_fit=False, random_state=SEED)
                stage = "compare"
                out["estimates"] = {
                    k: dict(psi=float(v.psi), se=float(v.plugin_std_error),
                            ci=list(map(float, v.ci)) if v.supplies_inference else None,
                            status=v.inference, support=v.support.label)
                    for k, v in result.estimates.items()
                }
                if compare is not None:
                    out["deltas"] = {}
                    for k, val in result.estimates.items():
                        ref = compare.estimates[k]
                        out["deltas"][k] = dict(
                            point=float(val.psi-ref.psi),
                            spread=float(val.plugin_std_error-ref.plugin_std_error),
                            max_curve=float(np.max(np.abs(val.influence_curve-ref.influence_curve))))
                    if fit == "panel":
                        out["changed_folds"] = int(np.count_nonzero(
                            result.folds.assignment != compare.folds.assignment))
            if refuse:
                errors.append(case)
        except Exception as exc:
            result = None
            message = str(exc)
            out.update(outcome="exception", stage=stage, kind=type(exc).__name__,
                       cleverly=isinstance(exc, CleverlyError),
                       named=[role for role in refuse if role in message], message=message[:750])
            if not (refuse and stage == "ingest" and isinstance(exc, CleverlyError)):
                errors.append(case)
            elif len(out["named"]) != len(refuse):
                errors.append(case)
        out["warnings"] = [[z.category.__name__, str(z.message)[:450]] for z in seen]
    out["unchanged"] = unchanged(frame, snapshot)
    if not out["unchanged"]:
        errors.append(case)
    emit(case, **out)
    return result


def gap(frame, column, rows):
    altered = frame.copy(deep=True)
    if pd.api.types.is_numeric_dtype(altered[column]):
        altered[column] = altered[column].astype(float)
    altered.loc[rows, column] = np.nan
    return altered


def point(**opts):
    fields = dict(treatment="therapy", outcome="recovered", adjustment=("age_z", "risk_z"))
    return PointTreatment(**{**fields, **opts})


def roles(group, frame, design, columns, row=0):
    measure(group + "-clean", frame, design)
    for col in columns:
        measure(group + "-gap-" + col, gap(frame, col, row), design, refuse=(col,))


def point_cases():
    n = 1200
    age, risk, extra = rng.normal(size=(3, n))
    prop = 1 / (1 + np.exp(-.35 * age + .2 * risk))
    a = rng.binomial(1, prop)
    y = rng.binomial(1, 1 / (1 + np.exp(-.6 * age + .3 * risk - .45 * a - .8 * extra)))
    frame = pd.DataFrame(dict(therapy=a, recovered=y, age_z=age, risk_z=risk,
        region=np.where(age > 0, "east", "west"), mass=1 + abs(risk), clinic=np.arange(n) % 80,
        mediator=rng.integers(0, 2, n), chance0=1-prop, chance1=prop))
    emit("frame-control", expected=False, unchanged=unchanged(frame, gap(frame, "age_z", 0)))
    roles("core", frame, point(weights="mass", cluster="clinic"),
          ["therapy", "recovered", "age_z", "mass", "clinic"])
    roles("stratum", frame, point(adjustment=("age_z", "risk_z", "region"), strata=("region",)),
          ["region"])
    roles("intermediate", frame, point(intermediate="mediator"), ["mediator"])
    roles("known", frame, point(treatment_probabilities={0: "chance0", 1: "chance1"}),
          ["chance0", "chance1"])
    missing = frame.assign(seen_y=(np.arange(n) % 8 != 1).astype(float),
                           seen_a=(np.arange(n) % 9 != 2).astype(float))
    mask = point(missingness="seen_y", treatment_missingness="seen_a")
    missing = gap(gap(missing, "recovered", missing.seen_y == 0), "therapy", missing.seen_a == 0)
    measure("declared", missing, mask, fit="missing", expect="accept 150 missing Y and 134 missing A")
    for name in ("seen_y", "seen_a", "therapy", "recovered"):
        measure("declared-gap-" + name, gap(missing, name, 0), mask, refuse=(name,))
    sample = frame.assign(phase_flag=(np.arange(n) % 4 != 0).astype(float), phase_prob=.75)
    selection = point(phase_one=("age_z", "recovered"), phase_two="phase_flag",
                      sampling_probability="phase_prob")
    sample = gap(gap(sample, "therapy", sample.phase_flag == 0), "risk_z", sample.phase_flag == 0)
    roles("phase", sample, selection, ["phase_flag", "phase_prob", "age_z", "risk_z"], row=1)
    reference = measure("base", frame, point(), fit="glm")
    for label, column, expect in [
        ("copy", age, "drop redundant copy with warning, same fit"),
        ("constant", np.ones(n), "drop constant with warning, same fit"),
        ("linear", 2*age - risk, "same GLM span, inspect aliases and agreement"),
        ("independent", extra, "retain distinct predictor and move influence values"),
    ]:
        measure("rank-" + label, frame.assign(extra_z=column),
                point(adjustment=("age_z", "risk_z", "extra_z")), fit="glm",
                compare=reference, expect=expect)


def panel_cases():
    global clean
    m = 720
    pid = np.arange(m)
    age = rng.normal(size=m)
    x = rng.normal(size=m)
    a = rng.binomial(1, 1 / (1 + np.exp(-.35*x)))
    later = .4*x + .3*a + rng.normal(size=m)
    b = rng.binomial(1, 1 / (1 + np.exp(-.4*later)))
    y = rng.binomial(1, 1 / (1 + np.exp(.3 - .4*b - .2*a - .4*later)))
    stays = rng.binomial(1, .92, size=m)
    clean = pd.DataFrame(dict(
        person=np.repeat(pid, 2), visit=np.tile([10, 20], m),
        site=np.repeat(pid // 10, 2), mass=np.repeat(1 + abs(age), 2),
        age_z=np.repeat(age, 2), symptom=np.column_stack([x, later]).ravel(),
        therapy=np.column_stack([a, b]).ravel(),
        active=np.column_stack([np.ones(m), stays]).ravel(),
        recovered=np.repeat(np.where(stays == 1, y, np.nan), 2)))
    design = LongPanel(unit="person", time="visit", baseline=["age_z"], time_varying=["symptom"],
                       treatment="therapy", outcome="recovered", censoring="active",
                       cluster="site", weights="mass")
    ref = measure("panel", clean, design, fit="panel")
    shuffled = clean.iloc[rng.permutation(len(clean)), ::-1]
    measure("panel-shuffled", shuffled, design, fit="panel", compare=ref,
            expect="same sorted units, trajectory columns, folds and results")
    shifted = clean.copy()
    shifted.loc[shifted.visit == 20, "symptom"] += .8 * np.sin(2 * age)
    measure("panel-altered", shifted, design, fit="panel", compare=ref,
            expect="symptom mismatch and changed fitted influence values")
    for col in ("person", "visit", "therapy", "symptom", "active", "age_z", "site", "mass"):
        measure("panel-gap-" + col, gap(clean, col, 0), design, refuse=(col,))
    observed = int(np.flatnonzero(stays)[0])
    measure("panel-recovered-once", gap(clean, "recovered", clean.visit == 10),
            design, fit="panel", compare=ref, expect="recover outcome from final row, same fit")
    measure("panel-gap-recovered", gap(clean, "recovered", clean.person == observed),
            design, refuse=("recovered",))
    survival = clean.assign(failure=np.where(clean.visit == 20, clean.recovered, 0.0)).drop(
        columns=["recovered"])
    events = LongPanel(unit="person", time="visit", baseline=["age_z"], time_varying=["symptom"],
                       treatment="therapy", event="failure", censoring="active",
                       cluster="site", weights="mass")
    roles("panel-event", survival, events, ["failure"], row=2*observed+1)
    changed = clean.copy()
    changed.loc[1, "site"] = 9
    measure("panel-cross-site", changed, design, refuse=("site",))
    local = clean.assign(person=clean.person % 10)
    measure("panel-local-ids", local, design, refuse=("person", "visit"))
    restored = local.assign(person=local.site*10 + local.person)
    measure("panel-composite-ids", restored, design, fit="panel", compare=ref,
            expect="same as globally unique identifiers")


if __name__ == "__main__":
    emit("revision", plans=sys.argv[1], seed=SEED)
    for group in (point_cases, panel_cases):
        try:
            group()
        except Exception as exc:
            errors.append(group.__name__)
            emit("probe-error", group=group.__name__, kind=type(exc).__name__, message=str(exc)[:500])
    emit("end", observations=count, inspect=errors)
