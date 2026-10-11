from pathlib import Path


def edit(path, pairs):
    p = Path(path)
    s = p.read_text(encoding="utf-8")
    for old, new in pairs:
        assert s.count(old) == 1, (path, old[:80], s.count(old))
        s = s.replace(old, new)
    p.write_bytes(s.encode("utf-8"))


edit(
    "src/cleverly/validation/longitudinal.py",
    [
        (
            '''    "LONGITUDINAL_CLASSIFIER_RATIO",
''',
            '''    "LONGITUDINAL_CLASSIFIER_RATIO",
    "LONGITUDINAL_NO_CENSORING",
    "LONGITUDINAL_NO_CENSORING_IN_FOLD",
''',
        ),
        (
            '''LONGITUDINAL_CLASSIFIER_RATIO = "continuous node ratio estimated by classification, no density"
''',
            '''LONGITUDINAL_CLASSIFIER_RATIO = "continuous node ratio estimated by classification, no density"

#: No eligible unit was censored at the node, so its retention factor is exactly one and the
#: estimator fitted no censoring learner there.
LONGITUDINAL_NO_CENSORING = "no unit censored at this node, retention factor one, no learner"

#: A training fold of a cross-fitted fit held no censored unit at the node.  That fold
#: predicts retention one, its empirical rate, and fits no learner.  The node's model row
#: stays, from the folds that did fit.
LONGITUDINAL_NO_CENSORING_IN_FOLD = "a training fold had no censored unit, that fold predicts one"
''',
        ),
        (
            '''        if not result.data.censoring_names:
            continue
        diagnostics = (
            mechanism.censoring_diagnostics[time - 1]''',
            '''        if not result.data.censoring_names:
            continue
        if time in getattr(mechanism, "no_censoring_nodes", ()):
            omissions.append(
                LongitudinalNuisanceOmission("censoring", time, LONGITUDINAL_NO_CENSORING)
            )
            continue
        if time in getattr(mechanism, "no_censoring_folds", {}):
            omissions.append(
                LongitudinalNuisanceOmission("censoring", time, LONGITUDINAL_NO_CENSORING_IN_FOLD)
            )
        diagnostics = (
            mechanism.censoring_diagnostics[time - 1]''',
        ),
    ],
)
edit(
    "src/cleverly/assessment.py",
    [
        (
            '''    LONGITUDINAL_CENSORING_NOT_FITTED,
    LongitudinalDiagnostics,''',
            '''    LONGITUDINAL_CENSORING_NOT_FITTED,
    LONGITUDINAL_NO_CENSORING,
    LONGITUDINAL_NO_CENSORING_IN_FOLD,
    LongitudinalDiagnostics,''',
        ),
        (
            '''    "LONGITUDINAL_CENSORING_NOT_FITTED",
    "SENSITIVITY_ROUTES",''',
            '''    "LONGITUDINAL_CENSORING_NOT_FITTED",
    "LONGITUDINAL_NO_CENSORING",
    "LONGITUDINAL_NO_CENSORING_IN_FOLD",
    "SENSITIVITY_ROUTES",''',
        ),
    ],
)
