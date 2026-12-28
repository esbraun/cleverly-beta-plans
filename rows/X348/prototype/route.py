def _names(row, slug):
    for name in row.cells:
        prefix, sep, rest = name.partition(":")
        if not sep:
            yield name
        elif prefix == slug:
            yield rest


def _cited(row, score):
    full = score.cell
    bare = full.partition("/")[2]
    return any(
        n == c or n.startswith((c + "_", c + "/"))
        for c in _names(row, score.slug)
        for n in (full, bare)
    )


def _case_rows(score):
    return {case.row for case in CASES if case.slug == score.slug and case.cell == score.scenario}


def _primary(score, candidates):
    slug, name = score.slug, score.scenario
    if slug == "option-stopping-point":
        # canonical_option_stopping_point.PRIMARY_FIT
        return f"T52.scaled_var.one_step.{name}"
    if slug == "two-phase-tmle":
        arm = score.target.partition(":")[0]
        if arm.startswith("reweighted"):
            return None
        route = "declared" if arm.endswith("declared") else "fitted"
        return f"T-two-phase-tmle.{name.replace('_', '-')}.{route}"
    if slug == "case-control-known-prevalence":
        return "T-case-control." + name.split("_j")[0].replace("_", "-")
    if slug == "learned-rule-contrast":
        return "T44.fold_evaluated"
    if slug == "learned-rule-contrast-comparators":
        fit = "natural_course" if score.target.startswith("natural course alone:") else "combined"
        return f"T58.{fit}.fold_evaluated"
    if slug == "ctmle-oat-per-arm-parametric-extensions":
        return "C11.binary" if name == "binary_active" else "C11.k_arms"
    routes = {
        "canonical-stratified-tmle": "T13",
        "ctmle-oat-per-arm-parametric": "C11.binary",
        "ctmle-oat-per-arm-parametric-crossfit": "C11.stacked",
        "known-score-att": "T55.in_sample",
        "known-treatment-mechanism": "T31",
        "learned-rule-intermediate": "T47",
        "learned-rule-stacked": "T42.clustered",
        "option-outcome-by-arm": "T53.in_sample.binary",
        "option-treatment-adjustment": "T54.in_sample",
        "point-mtp-tuning": "T-point-mtp-tuning",
        "riesz-direct": "RZ01",
    }
    if slug in routes:
        return routes[slug]
    here = _case_rows(score)
    if not here:
        here = {r.id for r in candidates if name in _names(r, slug)}
    (row,) = here
    return row


def _calibration(score, candidates):
    slug, cell = score.slug, score.cell.partition("/")[2]
    label = cell.partition("__")[0]
    if slug == "known-score-att":
        from tests.studies.known_score_att_properties import LABEL_SETTINGS

        _, setting = LABEL_SETTINGS[label]
        (row,) = {c.row for c in CASES if c.slug == slug and c.cell == setting}
        return row
    if slug in ("learned-rule-contrast", "learned-rule-contrast-comparators"):
        report = "fold_evaluated" if "fold_evaluated" in cell else "stacked"
        if slug == "learned-rule-contrast":
            return f"T44.{report}"
        from tests.studies._learned_rule_contrast_comparators_law import TAGS

        fit, _ = TAGS[label.split(report + "_")[1]]
        return f"T58.{fit}.{report}"
    if slug == "learned-rule-stacked" and label == "clustered":
        return "T42.clustered"
    if slug == "canonical-stratified-tmle":
        return "T14" if label.endswith("_crossfit") else "T13"
    if slug == "ctmle-oat-per-arm-parametric":
        return "C11.bounded" if label == "bounded_outcome" else "C11.binary"
    if slug == "stacked-mar-arm-indexed-cvtmle":
        return {
            "l1": "T26.binary",
            "l2": "T26.continuous",
            "l3": "T26.three_arm",
            "l4": "T26.three_arm_continuous",
        }[label.split("_")[0]]
    hits = [r for r in candidates if _cited(r, score)]
    if hits:
        longest = max(
            len(c)
            for r in hits
            for c in _names(r, slug)
            if cell.startswith(c) or score.cell.startswith(c)
        )
        (row,) = {
            r.id
            for r in hits
            for c in _names(r, slug)
            if len(c) == longest and (cell.startswith(c) or score.cell.startswith(c))
        }
        return row
    routes = {
        "adaptive-iptw": "AI.known_stratified",
        "canonical-stratified-incremental-msm": "T15",
        "canonical-cvtmle": "T02.continuous",
        "canonical-tmle": "T01.continuous",
        "fold-evaluated-cvtmle": "T03.continuous",
        "known-treatment-mechanism": "T31",
        "mar-attributable-tmle": "T25",
        "mar-natural-course-tmle": "T25",
        "repeated-crossfit-tmle": "T05.continuous",
        "stacked-mar-natural-course-cvtmle": "T26.binary",
    }
    if slug in routes:
        return routes[slug]
    (row,) = candidates
    return row.id


def placed(scores, rows, mapped):
    for score in scores:
        candidates = [r for r in rows if score.slug in r.evidence and r.key.kind == "point"]
        row = mapped.get((score.slug, score.cell))
        if row is None:
            row = (_primary if score.scenario else _calibration)(score, candidates)
        assert row in {r.id for r in candidates}
        yield score, row
