from pathlib import Path

p = Path("src/cleverly/targets/builtin.py")
t = p.read_text(encoding="utf-8")


def sub(old, new):
    global t
    assert old in t, old[:90]
    t = t.replace(old, new, 1)


sub(
    '''        "positivity *for the shifted dose*: g(d(a, w) | w) > 0 wherever g(a | w) > 0, so "''',
    '''        "positivity *for the assigned dose*: g(d(a, w) | w) > 0 wherever g(a | w) > 0, so "''',
)
sub(
    '''        "the shift is a known function of (A, W): d does not depend on the observed-data "
        "law, so the influence function carries no term for estimating it. A cap fitted "
        "from the data would break this, which is why cap= is required rather than "
        "defaulted to max(A)",''',
    '''        "the policy is a known function of (A, W), and of a randomizer of known law when "
        "it is randomized: d does not depend on the observed-data law, so the influence "
        "function carries no term for estimating it. A cap fitted from the data would "
        "break this, which is why cap= is required rather than defaulted to max(A)",
        "on a continuous treatment, d is piecewise smooth invertible (Diaz, Williams, "
        "Hoffman & Schenck 2023, Assumption 4): a policy that maps an interval to one dose "
        "is not pathwise differentiable and is refused",''',
)
sub(
    '''        "consistent if either Qbar(A, W) or the conditional density g(a | W) is "
        "consistent; the mechanism half is a density ratio rather than a propensity, so "
        "its error is the error in g(a - delta | W) / g(a | W) rather than in a "
        "probability.''',
    '''        "consistent if either Qbar(A, W) or the treatment mechanism g(a | W) is "
        "consistent; the mechanism half is the ratio g^d(a | W) / g(a | W) of the density "
        "the policy induces to the observed one, so its error is the error in that ratio "
        "rather than in a probability.''',
)
sub(
    '''_MSM_ID = Identification(''',
    '''_RR_TILT_ID = Identification(
    assumptions=(
        "consistency: Y = Y^a when A = a",
        *_NO_INTERFERENCE,
        "no unmeasured confounding: Y^a is independent of A given W",
        "positivity for the treated arm wherever the tilt keeps it: g(1 | w) > 0 where the "
        "risk ratio is below one, and g(0 | w) > 0 where it is above one",
        "the tilt draws a two-point randomizer of known law, independent of everything else, "
        "so the policy does not depend on the observed-data law (Hoffman et al. 2024, "
        "Example 8): its g enters the clever covariate as a nuisance and not the estimand",
    ),
    required_nuisances=(OUTCOME_REGRESSION, TREATMENT_MECHANISM),
    dr_condition=(
        "consistent if either Qbar(A, W) or the treatment mechanism g(a | W) is consistent: "
        "the policy's law does not depend on P, so the remainder is a product of the two "
        "errors, as for every modified treatment policy. This is the difference from the "
        "odds-ratio tilt ey_ipsi, whose intervention is built out of g"
    ),
    references=("Hoffman et al. (2024)", "Diaz, Williams, Hoffman & Schenck (2023)"),
)


_MSM_ID = Identification(''',
)
sub(
    '''def _ey_policy(ctx: TargetContext) -> list[ParameterEstimate]:
    """``E[Y^{d}]`` for every declared shift.

    The same shape as :func:`_ey_regime` because a shift is another thing''',
    '''def _ey_rr_tilt(ctx: TargetContext) -> list[ParameterEstimate]:
    """``E[Y^{d_delta}]`` for every declared risk-ratio tilt."""
    return _level_per_code(ctx, "ey_rr_tilt")


def _ate_rr_tilt(ctx: TargetContext) -> list[ParameterEstimate]:
    """``E[Y^{d_delta}] - E[Y^{d_ref}]``, once per non-reference risk-ratio tilt."""
    return _difference_against_reference(ctx, "ate_rr_tilt")


def _ey_policy(ctx: TargetContext) -> list[ParameterEstimate]:
    """``E[Y^{d}]`` for every declared modified treatment policy.

    The same shape as :func:`_ey_regime` because a policy is another thing''',
)
sub(
    '''        description="contrast of each shift against the reference shift",
    ),''',
    '''        description="contrast of each policy against the reference policy",
    ),
    Target(
        name="ey_rr_tilt",
        group="mtp",
        scale="level",
        build=_ey_rr_tilt,
        identification=_RR_TILT_ID,
        parameter_axis="rr_tilt",
        requires_binary_treatment=True,
        in_default_set=True,
        description="counterfactual mean under each declared risk-ratio tilt, E[Y^{d_delta}]",
    ),
    Target(
        name="ate_rr_tilt",
        group="mtp",
        scale="difference",
        build=_ate_rr_tilt,
        identification=_RR_TILT_ID,
        parameter_axis="rr_tilt",
        requires_binary_treatment=True,
        in_default_set=True,
        description="contrast of each risk-ratio tilt against the reference tilt",
    ),''',
)
sub(
    '''        description="counterfactual mean under each declared shift, E[Y^{d}]",''',
    '''        description="counterfactual mean under each declared policy, E[Y^{d}]",''',
)
p.write_text(t, encoding="utf-8")
print("ok")
