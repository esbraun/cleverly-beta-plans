"""Fixed public target checks on the audit pin. No replication loop or verdict."""
import json
import math
from pathlib import Path
import sys
import warnings

root = Path(sys.argv[1]).resolve()
sys.path[:0] = [str(root), str(root / "src")]

import numpy as np
from cleverly import CaseControl
from cleverly.estimators import TMLE
from tests.studies import canonical_composite_drtmle as comp
from tests.studies import point_survival_curve_properties as curve

SEED = 712
np.random.seed(SEED)
MEASURED = "measured target, check label and limits"
OUTSIDE = "outside scored targets, expect experimental, refusal or explicit qualification"
RED = "measured red high arm, check numerical limit here"
NEGATIVE = "estimated prevalence, expect experimental or refusal"


def support(s):
    return dict(label=s.label, row=s.row, reason=s.reason, evidence=s.evidence, limits=s.limits)


def number(x):
    return float(x) if math.isfinite(x) else str(x)


def observe(e):
    issued = bool(e.supplies_inference)
    return dict(name=e.name, psi=number(e.psi), scale=e.scale, inference=e.inference,
                supplies_inference=issued, alpha=number(e.alpha),
                ci=[number(x) for x in e.ci] if issued else None, support=support(e.support))


def check(tag, row, expected, fit, **meta):
    record = dict(tag=tag, seed=SEED, row_to_check=row, expected=expected, **meta)
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        stage = "fit"
        try:
            result = fit()
            stage = "read"
            record["observed"] = {}
            for key, estimate in result.estimates.items():
                record["observed"][key] = observe(estimate)
            record["missing"] = sorted(set(expected) - set(record["observed"]))
            record["extra"] = sorted(set(record["observed"]) - set(expected))
            record["status"] = "returned"
        except Exception as error:
            record.update(status=stage + "_error", error_type=type(error).__name__,
                          message=str(error))
        record["warnings"] = [dict(category=w.category.__name__, message=str(w.message))
                              for w in caught]
    print(json.dumps(record, allow_nan=False), flush=True)


def composite():
    for scenario, suffix in ((comp.BINARY, "outcome_treatment"), (comp.THREE_ARM, "three_arm"),
                             (comp.OBSERVATIONAL, "outcome")):
        law = comp.LAWS[scenario]
        frame, _ = comp.draw_from_seed(scenario, 2000, SEED)
        key = comp.LAW_KEYS[scenario]
        names = comp.laws.ESTIMANDS[key]
        # Only the guarded primary scores all names. Compare identical requests on the
        # same data, with pointwise intervals in both branches. Keep failures separate.
        if scenario == comp.OBSERVATIONAL:
            requests = (comp.laws.REQUESTS[key],)
            guards = (("Q", "g"),)
        else:
            requests = tuple((k,) for k in comp.laws.REQUESTS[key])
            guards = ((), ("Q", "g"))
        for request in requests:
            for guard in guards:
                row = "D10." + ("" if guard else "tmle_") + suffix
                expected = {}
                for name in names:
                    if comp.laws.stem(name) not in request:
                        continue
                    if guard:
                        expected[name] = RED if name == "ey[high]" else MEASURED
                    else:
                        expected[name] = MEASURED if name == comp.TMLE_NAMES[scenario][1] else OUTSIDE
                check(row + "/" + "+".join(request), row, expected,
                      lambda: comp.fit_cleverly(frame.copy(), law, guard=guard, request=request,
                                                simultaneous=False),
                      scenario=scenario, n=len(frame), guard=guard, request=request)


def weighted_curves():
    frame = curve.draw("weighted_t5", 2000, SEED)
    for label, row in (("weighted_t5", "G31.weighted"),
                       ("weighted_t5_per_horizon", "G31.weighted_per_horizon")):
        expected = {}
        for t in range(1, 6):
            for arm in ("arm0", "arm1"):
                expected[curve.common.risk_name(arm, t)] = OUTSIDE
            expected[curve.common.contrast_name("arm1", "arm0", t)] = OUTSIDE
        scored = curve.ESTIMAND[label]
        if scored != curve.common.contrast_name("arm1", "arm0", 5):
            raise ValueError("weighted calibration target changed")
        expected[scored] = MEASURED
        check(label, row, expected, lambda: curve.fit_label(label, frame.copy()),
              n=len(frame), scored=scored)


def randomized_mar():
    from tests.studies import canonical_mar_drtmle as mar
    from tests.studies.support_cases import CASES, classification
    from cleverly._support import support_for

    frame, _ = mar.draw_from_seed(mar.SCENARIO, 2000, SEED)
    check("randomized_mar", "D08", dict.fromkeys(mar.ESTIMANDS, MEASURED),
          lambda: mar.fit_cleverly(frame), n=len(frame))
    # Synthetic keys only. Neither one is a new fit or a test of the second law.
    for case in CASES:
        if case.row != "D08":
            continue
        record = dict(tag="classification_only", seed=SEED, source=case.source,
                      slug=case.slug, cell=case.cell, expected="D08")
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always")
            try:
                record["observed"] = support(support_for(classification(case), "influence_curve"))
                record["status"] = "classified"
            except Exception as error:
                record.update(status="classifier_error", error_type=type(error).__name__,
                              message=str(error))
            record["warnings"] = [dict(category=w.category.__name__, message=str(w.message))
                                  for w in caught]
        print(json.dumps(record), flush=True)


def case_controls():
    from tests.studies import _case_control_known_prevalence_law as cc

    def fit(target, se):
        # Match cc.estimator, changing only the request. Bypass cc.fit's warning filter.
        base = cc.estimator(SEED)
        model = TMLE(outcome_learner=base.outcome_learner, treatment_learner=base.treatment_learner,
                     cross_fit=False, simultaneous=False, random_state=SEED, estimands=(target,))
        args = cc.arguments("case_control", design)
        if se:
            args["case_control"] = CaseControl(prevalence=cc.PREVALENCE, prevalence_se=se)
        return model.fit(frame.copy(), **args).single()

    for design in ("design_i_j1", "design_i_j3", "design_ii_j2"):
        frame = cc.draw(design, cc.N1, SEED)
        row = "T-case-control.design-" + cc.DESIGNS[design][0].lower()
        for target in ("rr", "or"):
            check(design + "/" + target, row, {target: MEASURED if target == "rr" else OUTSIDE},
                  lambda: fit(target, 0), n=len(frame), cases=cc.N1, prevalence_se=0)
        if design == "design_i_j1":
            check(design + "/rr/estimated", row, {"rr": NEGATIVE},
                  lambda: fit("rr", 0.01), n=len(frame), cases=cc.N1, prevalence_se=0.01)


def two_phase():
    from tests.studies import _two_phase_tmle_law as phase

    frame = phase.draw("case_cohort", phase.N, SEED)

    def fit(arm):
        plan = phase.estimator(arm, "case_cohort", frame.copy(), SEED)
        return plan.estimator.fit(plan.frame, **plan.arguments).single()

    for arm, route in (("augmented_declared", "declared"), ("augmented_parametric", "fitted")):
        check(arm, "T-two-phase-tmle.case-cohort." + route,
              {"ate": MEASURED, "ey1": OUTSIDE, "ey0": OUTSIDE}, lambda: fit(arm), n=len(frame))


for section in (composite, weighted_curves, randomized_mar, case_controls, two_phase):
    try:
        section()
    except Exception as error:
        print(json.dumps(dict(tag=section.__name__, status="section_error", seed=SEED,
                              error_type=type(error).__name__, message=str(error))), flush=True)
