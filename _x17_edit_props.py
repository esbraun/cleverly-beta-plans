P = "C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x17/tests/studies/ctmle_oat_per_arm_properties.py"
s = open(P, encoding="utf-8").read()


def rep(old, new):
    global s
    assert s.count(old) == 1, old[:60]
    s = s.replace(old, new)


rep(
    """``type_i_error``           ``sharp_null`` on the sharp-null twin of the binary law
``power``                  ``alternative`` on the binary law""",
    """``type_i_error``           ``sharp_null`` on the sharp-null twin of the binary law, at
                           ``n = 1,000``
``power``                  ``alternative`` on the binary law, at ``n = 2,000``""",
)
rep(
    """``robustness_contract``    ``outcome_correct`` against the ``outcome_wrong`` control (the
                           main-terms GLM): OAT has no treatment-only leg""",
    """``robustness_contract``    ``outcome_correct`` against the ``outcome_wrong`` control (the
                           main-terms GLM without ``W1``, the confounder): OAT has no
                           treatment-only leg""",
)
rep(
    """A replicate that raises is not redrawn.  The summary refuses a cell that lost a replicate, so
a failure stops the publishing run.""",
    """A replicate that raises is not redrawn.  The summary refuses a cell that lost a replicate, so
a failure stops the publishing run.

One quantity of the plan is not fitted.  ``root_n_and_efficiency`` was to report the SE ratio to
the ordinary ``TMLE`` on the same draws.  The harness has no reported-only family, so the
evidence page reads the superefficiency off the ladder instead: the reported SE times
``sqrt(n)`` against :data:`EIF_CURVE_SD`, the law-level efficient SD.  The number is reported,
not gated, as the plan declared.""",
)
rep(
    """NULL_N = 1_000
""",
    """NULL_N = 1_000
#: The power cell's size.  At ``n = 1,000`` it clears ``MINIMUM_POWER`` only on the
#: superefficient SD (0.977) and not on the efficient one (0.735), so the cell would rest on the
#: very gain the source warns about.  At ``n = 2,000`` it clears both (0.9995 and 0.955).
POWER_N = 2_000
""",
)
rep(
    """#: ``POWER_CURVE_SD`` is the law-level standard deviation of the binary ``ate`` curve, from
#: which :func:`~tests.studies.evidence.property_verdicts.design_power` sizes the power cell.""",
    """#: ``POWER_CURVE_SD`` is the law-level standard deviation of the binary ``ate`` per-arm curve,
#: and ``EIF_CURVE_SD`` that of its efficient influence function: ``POWER_CURVE_SD`` over the
#: square root of the efficiency ratio 0.4279.  The power cell must clear the floor of
#: :func:`~tests.studies.evidence.property_verdicts.design_power` under both.""",
)
rep(
    """POWER_CURVE_SD = 0.9493
""",
    """POWER_CURVE_SD = 0.9493
EIF_CURVE_SD = 1.4513
""",
)
rep(
    """_cell("power", "alternative", binary, NULL_N, NULL_REPLICATES, SEEDS["power"]),""",
    """_cell("power", "alternative", binary, POWER_N, NULL_REPLICATES, SEEDS["power"]),""",
)
open(P, "w", encoding="utf-8", newline="\n").write(s)

# laws: report the efficient SD of each contrast too
P = "C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x17/tests/studies/oat_per_arm_laws.py"
s = open(P, encoding="utf-8").read()
rep(
    """    ate_ratio = []
    ate_sd = []""",
    """    ate_ratio = []
    ate_sd = []
    ate_eif_sd = []""",
)
rep(
    """        ate_ratio.append(numerator / denominator)
        ate_sd.append(float(np.sqrt(numerator)))""",
    """        ate_ratio.append(numerator / denominator)
        ate_sd.append(float(np.sqrt(numerator)))
        ate_eif_sd.append(float(np.sqrt(denominator)))""",
)
rep(
    """        "ate_sd": ate_sd,""",
    """        "ate_sd": ate_sd,
        "ate_eif_sd": ate_eif_sd,""",
)
rep(
    """        efficiency ratio, per arm mean), ``ate_ratio`` and
        ``ate_sd`` (the same, and the projection curve's standard deviation, for each
        contrast against arm 0),""",
    """        efficiency ratio, per arm mean), ``ate_ratio``, ``ate_sd`` and ``ate_eif_sd`` (the
        same, the projection curve's standard deviation and the efficient influence
        function's, for each contrast against arm 0),""",
)
open(P, "w", encoding="utf-8", newline="\n").write(s)
print("ok")
