# No supported sampling row for the comparison arm (two_phase_tmle.support_rows).
UNLICENSED = {
    (
        "two-phase-tmle",
        f"{FAMILY}/reweighted_declared_{law}__gated",
    ): "Reweighted reference, both sampling rows require augmentation."
    for law in ("case_cohort", "shift")
}
# known_score_att_properties.LABEL_SETTINGS
UNLICENSED.update(
    {
        (
            "known-score-att",
            f"{FAMILY}/{effect}_arm_mean_in_sample__correctly_specified",
        ): "Arm-mean comparator, not the known-score conditional form."
        for effect in ("att", "atc")
    }
)
# conditional_projection_properties._calibration_rows, group.law == assess
UNLICENSED.update(
    {
        (
            "conditional-projection",
            f"{FAMILY}/assess_score_2k_{term}__correctly_specified",
        ): "Held-out score assessment outside the projection coefficient rows."
        for term in ("calibration_intercept", "calibration_S", "risk_difference")
    }
)
# policy_point_mtp_properties.fit_classifier and ctmle_selector_properties._estimator
UNLICENSED.update(
    {
        (
            "policy-point-mtp",
            f"{FAMILY}/classifier_route__correctly_specified",
        ): "The classifier fit does not take T22's density route.",
        (
            "canonical-ctmle-selector",
            f"{FAMILY}/correctly_specified",
        ): "Bounded cross-fitted calibration, C01 covers in-sample binary point estimates.",
    }
)


def check_citations(rows, placements):
    assigned = {(s.slug, s.cell): row for s, row in placements if not s.scenario}
    by_slug = {}
    for slug, key in assigned:
        by_slug.setdefault(slug, set()).add(key)
    for row in rows:
        for slug in row.evidence:
            for name in _names(row, slug):
                key = name if name.startswith(FAMILY + "/") else FAMILY + "/" + name
                if key in by_slug.get(slug, ()):
                    assert assigned[slug, key] == row.id, (row.id, slug, key)


def differences(rows, placements):
    from tests.studies import _option_stopping_laws as stopping
    from tests.studies import canonical_stratified_tmle as stratified
    from tests.studies import categorical_incremental_properties as incremental
    from tests.studies import known_score_att_properties as conditional

    frame = stratified.law.sample(2000, 712)
    sample = incremental._draw_fit_set(("interval_calibration", "law_p", "calibration", 0, 4000, 1))
    fits = {
        "T52.scaled_var.one_step.binary": stopping.fit_point(
            "binary",
            stopping.draw_l1("binary", 2000, 712)[0],
            stopping="scaled_var",
            targeting="one_step",
        ),
        "T13": stratified.fit_cleverly(
            frame, estimands=("ey", "ate", "att", "atc", "par", "paf", "ey_obs")
        ),
        "T14": stratified.fit_cleverly(frame, cross_fit=True),
        "T35.strata": incremental.common.fit_point(sample, cross_fit=True, strata=True),
    }
    for score, name in placements:
        if name == "T55.stacked":
            target, setting = conditional.LABEL_SETTINGS[score.cell.split("/")[1].split("__")[0]]
            assert score.target == target
    return {
        row: {
            name
            for name, est in fit.estimates.items()
            if est.support.label == "supported" and est.support.row == row
        }
        - {s.target for s, assigned in placements if assigned == row and s.interval == "wald"}
        for row, fit in fits.items()
    }
