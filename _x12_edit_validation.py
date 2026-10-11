from pathlib import Path

p = Path("src/cleverly/validation/longitudinal.py")
t = p.read_text(encoding="utf-8")


def sub(old, new):
    global t
    assert old in t, old[:90]
    t = t.replace(old, new, 1)


sub(
    '''def _node_kind(fit: Any, time: int) -> str:
    """``"policy"``, ``"rule"`` or ``"label"``: what decided the arm at ``time``.

    A policy node whose density was one-hot on every reachable row was resolved as a rule,
    and is reported as one, because the fit ran that rule's code.
    """
    if fit.policy and fit.policy[time - 1] is not None:
        return "policy"''',
    '''def _node_kind(fit: Any, time: int) -> str:
    """``"mtp"``, ``"policy"``, ``"rule"`` or ``"label"``: what decided the arm at ``time``.

    A modified treatment policy reads the unit's own treatment, and reports ``"mtp"``.  A
    policy node whose density was one-hot on every reachable row was resolved as a rule,
    and is reported as one, because the fit ran that rule's code.
    """
    regimen = fit.regimen
    if hasattr(regimen, "is_mtp") and regimen.is_mtp(time):
        return "mtp"
    if fit.policy and fit.policy[time - 1] is not None:
        return "policy"''',
)
sub(
    '''            assignment: float | str
            if kind == "policy":''',
    '''            assignment: float | str
            if kind == "mtp":
                # A modified treatment policy assigns no arm; its column reports the mean
                # raw ratio of the node over the at-risk rows, whose expectation is one when
                # the policy preserves the support.
                ratio = (
                    float(np.mean(fit.node_ratio[step.at_risk, step.time - 1]))
                    if fit.node_ratio is not None and step.at_risk.any()
                    else float("nan")
                )
                assignment = f"mean ratio={ratio:.3g}" if categorical else ratio
            elif kind == "policy":''',
)
sub(
    '''def _treatment_report(result: Any, time: int, mask: BoolArray) -> NuisanceModelReport:
    """Observed-law treatment report, including multinomial negative log likelihood."""
    mechanism = result.mechanism''',
    '''def _treatment_report(result: Any, time: int, mask: BoolArray) -> NuisanceModelReport | None:
    """Observed-law treatment report, including multinomial negative log likelihood.

    A continuous node reports the negative log likelihood of its binned density, and
    ``None`` on the classifier route, which fits no density.
    """
    mechanism = result.mechanism
    if result.data.is_continuous_node(time):
        density = getattr(mechanism, "densities", {}).get(time)
        if density is None:
            return None
        dose = np.nan_to_num(result.data.treatment[:, time - 1], nan=0.0)
        values = np.clip(density.density_at(dose), 1e-300, None)
        log_loss = float(-np.average(np.log(values[mask]), weights=result.data.weights[mask]))
        learner_weights, learner_risks = _aggregate_learner_info(())
        return NuisanceModelReport(
            name=f"treatment[t={time}]",
            kind="conditional density",
            metrics={"log_loss": log_loss},
            calibration={},
            learner_weights=learner_weights,
            learner_risks=learner_risks,
        )''',
)
sub(
    '''        report = _treatment_report(result, time, at_risk)
        rows.append(
            _nuisance_row(
                role="treatment",
                time=time,
                report=report,
                loss_name="log_loss",
                evaluation=evaluation,
                n=int(at_risk.sum()),
            )
        )
''',
    '''        report = _treatment_report(result, time, at_risk)
        if report is None:
            omissions.append(
                LongitudinalNuisanceOmission("treatment", time, LONGITUDINAL_CLASSIFIER_RATIO)
            )
        else:
            rows.append(
                _nuisance_row(
                    role="treatment",
                    time=time,
                    report=report,
                    loss_name="log_loss",
                    evaluation=evaluation,
                    n=int(at_risk.sum()),
                )
            )
''',
)
p.write_text(t, encoding="utf-8")
print("ok")
