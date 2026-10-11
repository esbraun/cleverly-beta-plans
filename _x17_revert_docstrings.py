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
            """    generated feature.  Their Theorem 1 proves the influence curve for one
    treatment-specific mean with one scalar design, and the per-arm design is that
    construction for each arm.  The curve is not the efficient influence function: the
    estimator is superefficient.  A per-arm fit on complete data without baseline strata
    therefore reports ``ci``, ``pvalue`` and ``std_error``, while
    :data:`OAT_PER_ARM_INFERENTIAL` is set.  No result covers the shared design, so every
    ``oat_design="shared"`` fit takes the ``"generated_design_plugin"`` status, as does a
    per-arm fit with ``delta=`` or ``strata=``: ``ci``, ``pvalue`` and ``std_error`` raise
    :class:`~cleverly.exceptions.CapabilityError`, and ``plugin_std_error`` and
    ``plugin_interval`` report the retained diagnostic.  F19 and X29 in
    ``docs/roadmap.md`` hold those parts.  ``ctmle3`` does not cross-fit this fit at all""",
            """    generated feature.  Their Theorem 1 states the influence curve for one
    treatment-specific mean with one scalar design, and the per-arm design is that
    construction for each arm.  The theorem needs its condition (v) (preprint Appendix F,
    the remainder ``R24``), and that condition fails for an estimated outcome regression:
    the reported curve then omits a first-order generated-design term.  The registered
    study ``ctmle-oat-per-arm`` measured standard errors 8 to 24 percent too small, flat in
    ``n``, while its oracle-design cells were calibrated.  So every ``oat`` fit, of either
    design, takes the ``"generated_design_plugin"`` status (:data:`OAT_PER_ARM_INFERENTIAL`
    is ``False``): ``ci``, ``pvalue`` and ``std_error`` raise
    :class:`~cleverly.exceptions.CapabilityError`, and ``plugin_std_error`` and
    ``plugin_interval`` report the retained diagnostic.  F19 in ``docs/roadmap.md`` holds
    the generated-design term.  ``ctmle3`` does not cross-fit this fit at all""",
        ),
        (
            """Appendix D outline the ATE and cross-validated constructions. The per-arm design applies the
theorem to each arm and stacks the curves; the shared design is not the paper's construction.
See ``docs/roadmap.md F18`` for the selector path and ``docs/roadmap.md F19`` for the shared
design.""",
            """Appendix D outline the ATE and cross-validated constructions. The per-arm design applies the
theorem to each arm and stacks the curves; the shared design is not the paper's construction.
Neither design reports inference, because condition (v) of the theorem fails for an
estimated outcome regression. See ``docs/roadmap.md F18`` for the selector path and
``docs/roadmap.md F19`` for both outcome-adaptive designs.""",
        ),
        (
            """    interval.  ``strategy="oat"`` with the default per-arm design reports an interval on
    complete data without baseline strata.  Benkeser, Cai and van der Laan (2020),
    Theorem 1, give its influence curve.  Every ``oat_design="shared"`` fit, and a per-arm
    fit with missing outcomes or strata, withholds the interval for the reason F19 and X29
    hold.  See the module docstring.""",
            """    interval.  ``strategy="oat"`` withholds the interval on either design, for the reason
    F19 in the roadmap holds: condition (v) of Benkeser, Cai and van der Laan (2020),
    Theorem 1, fails for an estimated outcome regression.  See the module docstring.""",
        ),
        (
            """        vector ``[Qbar(a, W): a in arms]``, as ``ctmle3::LF_oat`` does.  Only the per-arm
        design reports inference; see the module docstring.  ``None`` resolves to""",
            """        vector ``[Qbar(a, W): a in arms]``, as ``ctmle3::LF_oat`` does.  Neither design
        reports inference; see the module docstring.  ``None`` resolves to""",
        ),
        (
            """        An ``"oat"`` fit with the per-arm design takes the :class:`~cleverly.TMLE` status
        when :func:`per_arm_design_admits` admits it: complete outcomes and treatment, no
        baseline strata, and :data:`OAT_PER_ARM_INFERENTIAL` set. Benkeser, Cai and van der
        Laan (2020), Theorem 1, give its curve. With weights declared estimated it takes
        ``"estimated_weight_plugin"``: the argument that an interval conditions on the
        weights concerns the efficient curve, and this curve is not efficient. Every other
        ``"oat"`` fit takes ``"generated_design_plugin"``. That is every
        ``oat_design="shared"`` fit, which F19 holds, and a per-arm fit with missing outcomes
        or strata, which X29 holds. The status table of
        ``docs/technical-reference/inference.md`` states both.""",
            """        Every ``"oat"`` fit takes ``"generated_design_plugin"``, which F19 holds. The key
        :func:`per_arm_design_admits` would admit a per-arm fit on complete outcomes and
        treatment without baseline strata, but it also reads :data:`OAT_PER_ARM_INFERENTIAL`,
        which is ``False``: the registered study found the per-arm standard errors too small,
        because condition (v) of Benkeser, Cai and van der Laan (2020), Theorem 1, fails for
        an estimated outcome regression. Were the flag set, an admitted fit would take the
        :class:`~cleverly.TMLE` status, or ``"estimated_weight_plugin"`` on weights declared
        estimated, since the conditioning argument concerns the efficient curve. The status
        table of ``docs/technical-reference/inference.md`` states the shipped behaviour.""",
        ),
    ],
)

edit(
    "src/cleverly/methods.py",
    [
        (
            """        exception that the Notes state. F18 in the roadmap holds the reason. ``"oat"``
        with the per-arm design reports an interval on complete data without strata.""",
            """        exception that the Notes state. F18 in the roadmap holds the reason. ``"oat"``
        reports no interval on either design, for the reason F19 holds.""",
        ),
        (
            """        The treatment design of ``strategy="oat"``. ``None`` resolves to ``"per_arm"``.
        ``"shared"`` fits the one categorical mechanism of ``ctmle3`` and reports no
        interval, for the reason F19 in the roadmap holds.""",
            """        The treatment design of ``strategy="oat"``. ``None`` resolves to ``"per_arm"``.
        ``"shared"`` fits the one categorical mechanism of ``ctmle3``. Neither reports an
        interval, for the reason F19 in the roadmap holds.""",
        ),
        (
            """    ``strategy="oat"`` selects nothing. With the default per-arm design, on complete data
    without baseline strata, it reports the interval that Benkeser, Cai and van der Laan
    (2020), Theorem 1, give. Every other ``"oat"`` fit keeps the diagnostic only.""",
            """    ``strategy="oat"`` selects nothing, and it keeps the diagnostic only on either design:
    condition (v) of Benkeser, Cai and van der Laan (2020), Theorem 1, fails for an
    estimated outcome regression.""",
        ),
    ],
)
print("ok")
