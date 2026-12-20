"""Fixed public-API witness. Three small fits, no refits or coverage calculations."""
from itertools import product
import json
import math
from statistics import fmean
import warnings

import pandas as pd
from cleverly.exceptions import CapabilityError
from cleverly.learners import GLM, SuperLearner
from cleverly.longitudinal import LTMLE, StructuralNestedMean


def emit(event, **data):
    print(json.dumps(dict(event=event, **data), allow_nan=False, sort_keys=True), flush=True)


def panel():
    # All 16 histories occur 125 times, each with exactly centered noise.
    return pd.DataFrame(
        [(w, a, l, b, 1 + w + a + l + .5*b + v)
         for w, a, l, b in product((0, 1), repeat=4)
         for v in ([-.25, .25]*62 + [0.])],
        columns=["W", "A1", "L2", "A2", "Y"],
    )


def fit(route, frame):
    y = GLM(family="gaussian")
    if route == "snmm_wrapped":
        y = SuperLearner(library=[("ols", y)], task="regression", n_folds=3, random_state=41)
    common = dict(regimens={"a": 1, "n": 0}, reference="n", n_folds=5,
                  random_state=165404, simultaneous=False, outcome_learner=y,
                  treatment_learner=GLM(family="binomial"))
    if route == "ltmle_glm":
        method = LTMLE(**common, pseudo_learner=GLM(family="gaussian"), q_bounds=(0., 6.))
    else:
        method = StructuralNestedMean(**common, blip_features={1: [], 2: ["A1"]})
    return method.fit(frame.copy(deep=True), outcome="Y", baseline=["W"],
                      treatment=["A1", "A2"], time_varying=[[], ["L2"]], family="gaussian")


def inspect_battery(result, route):
    report = result.assess()
    items = {}
    for name in ("support", "nuisance_models"):
        item = report.validation[name]
        refusal = item.refusal
        items[name] = dict(status=str(item.status), detail=item.detail,
                           reason=str(refusal.reason) if refusal else None,
                           alternative=refusal.alternative if refusal else None,
                           retained=name in report.validation.reports(),
                           steps=list(item.next_steps))
    emit("assessment", route=route, validation=items,
         omissions=[i.name for i in report.omissions],
         attention=[i.name for i in report.attention],
         diagnostic_statuses={i.name: str(i.status) for i in report.diagnostics.items})
    return report, items


def inspect_snmm(result, route, frame, items):
    estimate = result.estimates["blip[A2:1:A1]"]
    support = estimate.support
    emit("prompt", route=route, issued=bool(estimate.supplies_inference),
         label=support.label, row=support.row, reason=support.reason)
    direct = {}
    for name in ("support", "nuisance_models"):
        try:
            answer = getattr(result.diagnostics, name)()
        except CapabilityError as exc:
            direct[name] = dict(reason=str(exc.refusal.reason), alternative=exc.refusal.alternative)
        else:
            direct[name] = dict(answer=type(answer).__name__)
    diag = result.structural_diagnostics
    treatment = []
    for j, name in enumerate(("A1", "A2")):
        p = diag.class_probabilities[j]
        if p.shape != (len(frame), 1) or not all(0 <= v <= 1 for v in p[:, 0]):
            raise ValueError("missing or invalid non-reference probability")
        loss = fmean((a-float(v))**2 for a, v in zip(frame[name], p[:, 0], strict=True))
        # Both treatment marginals are exactly balanced. Column zero is the intercept.
        ratio = float(diag.identification_ratio[j][0])
        treatment.append(dict(node=name, brier=loss, intercept_ratio=ratio,
                              agrees=math.isclose(4*loss, ratio, abs_tol=1e-10)))
    risks = [float(d.ensemble_cv_risk) for d in diag.learner_diagnostics]
    emit("alternative", route=route, direct=direct, treatment=treatment,
         constant=int(diag.n_constant_fits), inner_risks=risks,
         extreme=list(map(float, diag.extreme_share)),
         smallest=list(map(float, diag.smallest_eigenvalue)))
    redirected = all(
        items[k]["status"] == "unavailable" and not items[k]["retained"]
        and direct[k].get("reason") == items[k]["reason"] == "api_redirection"
        and items[k]["alternative"] == direct[k].get("alternative")
        and "structural_diagnostics" in (items[k]["alternative"] or "")
        for k in direct
    )
    return dict(
        supported=bool(estimate.supplies_inference and support.label == "supported"
                       and support.row == "G42.two_nodes"),
        prompt="result.assess()" in support.reason and "rate condition" in support.reason,
        redirected=redirected,
        treatment_available=all(t["agrees"] for t in treatment),
        inner_count=len(risks),
        inner_complete=all(math.isfinite(v) and v > 0 for v in risks),
        no_constant=bool(diag.n_constant_fits == 0),
    )


def inspect_ltmle(result, report):
    # Read the retained default assessment first. A direct call alone cannot be the control.
    held = report.validation.report("nuisance_models")
    direct = result.diagnostics.nuisance_models()

    def rows(answer):
        return [dict(role=r.role, node=int(r.time), regimen=r.regimen, n=int(r.n),
                     evaluation=str(r.evaluation), loss_name=r.loss_name, loss=float(r.loss))
                for r in answer.rows]

    measured = rows(held)
    emit("held_out", route="ltmle_glm", rows=measured, same_direct=measured == rows(direct))
    seen = {(r["role"], r["node"], r["loss_name"]) for r in measured
            if r["evaluation"] == "out_of_fold" and r["n"] > 0
            and math.isfinite(r["loss"]) and r["loss"] > 0}
    return (measured == rows(direct)
            and {("treatment", 1, "log_loss"), ("treatment", 2, "log_loss"),
                 ("outcome", 2, "mse")} <= seen)


def main():
    frame = panel()
    emit("start", n=len(frame), fit_seed=165404, inner_seed=41)
    observations, splits = {}, {}
    for route in ("snmm_glm", "snmm_wrapped", "ltmle_glm"):
        with warnings.catch_warnings(record=True) as captured:
            warnings.simplefilter("always")
            result = fit(route, frame)
            report, items = inspect_battery(result, route)
            if route == "ltmle_glm":
                positive = inspect_ltmle(result, report)
            else:
                observations[route] = inspect_snmm(result, route, frame, items)
                splits[route] = tuple(map(int, result.folds.assignment))
        emit("warnings", route=route, records=[
            [w.category.__name__, str(w.message)[:500]] for w in captured])
    glm, wrapped = observations["snmm_glm"], observations["snmm_wrapped"]
    controls = dict(ltmle_retained_losses=positive,
                    identical_snmm_splits=splits["snmm_glm"] == splits["snmm_wrapped"],
                    treatment_probabilities=glm["treatment_available"] and wrapped["treatment_available"],
                    no_constants=glm["no_constant"] and wrapped["no_constant"],
                    wrapped_risks=wrapped["inner_count"] == 10 and wrapped["inner_complete"])
    emit("complete", observations=observations, controls=controls, controls_ok=all(controls.values()))
    if not all(controls.values()):
        raise SystemExit(2)


if __name__ == "__main__":
    main()
