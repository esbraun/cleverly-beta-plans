WT = "C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x17/"


def edit(path, pairs):
    p = WT + path
    s = open(p, encoding="utf-8").read()
    for old, new in pairs:
        assert s.count(old) == 1, (path, old[:70])
        s = s.replace(old, new)
    open(p, "w", encoding="utf-8", newline="\n").write(s)


edit(
    "src/cleverly/estimators/ctmle.py",
    [
        (
            """#: Whether an admitted per-arm outcome-adaptive fit publishes inference. Declared ``True``
#: with the registered study ``ctmle-oat-per-arm``. A red positive coverage or calibration
#: cell of that study, with no defect found, sets this to ``False``. Every per-arm fit then
#: takes the ``"generated_design_plugin"`` status. :func:`per_arm_design_admits` reads it.
OAT_PER_ARM_INFERENTIAL: Final[bool] = True""",
            """#: Whether an admitted per-arm outcome-adaptive fit publishes inference. ``False``: the
#: declared revert of the registered study ``ctmle-oat-per-arm``. Its calibration, primary
#: coverage, estimated-design and band cells measured standard errors 8 to 24 percent too
#: small, flat in ``n``, while the oracle-design cells were calibrated. The cause is condition
#: (v) of Benkeser, Cai and van der Laan (2020), Theorem 1 (preprint Appendix F, the remainder
#: ``R24``), which fails for an estimated outcome regression, so the reported curve omits a
#: first-order generated-design term. Every per-arm fit takes ``"generated_design_plugin"``.
#: :func:`per_arm_design_admits` reads it; F19 in ``docs/roadmap.md`` holds the term.
OAT_PER_ARM_INFERENTIAL: Final[bool] = False""",
        ),
    ],
)

edit(
    "src/cleverly/_inference_status.py",
    [
        (
            """                "This outcome-adaptive collaborative fit, strategy='oat', reports no "
                "confidence interval, no p-value and no standard error. The shared design, "
                "oat_design='shared', fits one treatment mechanism on the outcome predictions "
                "of every arm, and no result covers it. The per-arm design, "
                "oat_design='per_arm', has a result: Benkeser, Cai and van der Laan (2020), "
                "Theorem 1. The package does not yet build that design for missing outcomes "
                "or baseline strata. The point estimate stands. The plug-in standard error "
                "of the ordinary curve remains as a diagnostic under plugin_std_error and "
                "plugin_interval. For an interval, fit oat_design='per_arm' on complete data "
                "without strata, or fit TMLE. F19 in docs/roadmap.md tracks the shared design, "
                "and X29 tracks missing outcomes and strata.\"""",
            """                "This outcome-adaptive collaborative fit, strategy='oat', reports no "
                "confidence interval, no p-value and no standard error. The shared design, "
                "oat_design='shared', fits one treatment mechanism on the outcome predictions "
                "of every arm, and no result covers it. The per-arm design, "
                "oat_design='per_arm', applies Benkeser, Cai and van der Laan (2020), "
                "Theorem 1, to each arm. That theorem needs its condition (v) (preprint "
                "Appendix F, the remainder R24), which fails for an estimated outcome "
                "regression, so the reported curve omits a first-order generated-design term. "
                "The registered study ctmle-oat-per-arm measured standard errors 8 to 24 "
                "percent too small in its calibration, primary coverage, estimated-design and "
                "band cells, flat in n, while its oracle-design cells were calibrated. The "
                "point estimate stands. The plug-in standard error of the ordinary curve "
                "remains as a diagnostic under plugin_std_error and plugin_interval. For an "
                "interval, fit TMLE. F19 in docs/roadmap.md tracks the generated-design term "
                "of both designs.\"""",
        ),
    ],
)

edit(
    "src/cleverly/data/weighting.py",
    [
        (
            """            "model in the resampling loop, outside this package. A DRTMLE fit with a "
            "non-empty guard and a per-arm outcome-adaptive CTMLE fit report no interval on "
            "estimated weights: the conditioning argument concerns D*, and not the reduced "
            "regressions or the curve of the per-arm design, so each fit takes the "
            f"estimated_weight_plugin status, and {_ESTIMATED_WEIGHT_REOPEN} in "
            "docs/roadmap.md reopens it.\"""",
            """            "model in the resampling loop, outside this package. A DRTMLE fit with a "
            "non-empty guard reports no interval on estimated weights: the conditioning "
            "argument concerns D* and not the reduced regressions, so the fit takes the "
            f"estimated_weight_plugin status, and {_ESTIMATED_WEIGHT_REOPEN} in "
            "docs/roadmap.md reopens it. An outcome-adaptive CTMLE fit reports no interval "
            "on any weights (the generated_design_plugin status).\"""",
        ),
    ],
)
print("ok")
