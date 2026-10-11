from pathlib import Path

p = Path("src/cleverly/sensitivity/_simulated_confounding_request.py")
t = p.read_text(encoding="utf-8")


def sub(old, new):
    global t
    assert old in t, old[:100]
    t = t.replace(old, new, 1)


sub(
    "    from ..interventions.policy import Shift\n",
    "    from ..interventions.policy import (\n"
    "        POLICY_TYPES,\n"
    "        RiskRatioTilt,\n"
    "        describe_policy,\n"
    "        is_identity_policy,\n"
    "        lazy_frame,\n"
    "        policy_branches,\n"
    "    )\n",
)
sub(
    """    if any(type(shift) is not Shift for shift in (*declared_policies, *replay_policies)):
        raise CapabilityError(
            "continuous simulated_confounding found inconsistent structured shift metadata"
        )
    declared_names = tuple(shift.name for shift in declared_policies)
    declared_deltas = tuple(float(shift.delta) for shift in declared_policies)
    declared_reference = declared_names[0] if functional.reference is None else functional.reference
    fitted_shifts = result.nuisance.policies
    fitted_names = () if fitted_shifts is None else tuple(fitted_shifts.names)
    fitted_deltas = () if fitted_shifts is None else tuple(fitted_shifts.deltas)
    fitted_reference = None if fitted_shifts is None else fitted_names[int(fitted_shifts.reference)]""",
    """    if any(
        not isinstance(policy, POLICY_TYPES) or isinstance(policy, RiskRatioTilt)
        for policy in (*declared_policies, *replay_policies)
    ):
        raise CapabilityError(
            "continuous simulated_confounding found inconsistent structured shift metadata"
        )
    declared_names = tuple(policy.name for policy in declared_policies)
    declared_descriptions = tuple(describe_policy(policy) for policy in declared_policies)
    declared_reference = declared_names[0] if functional.reference is None else functional.reference
    fitted_shifts = result.nuisance.policies
    fitted_names = () if fitted_shifts is None else tuple(fitted_shifts.names)
    fitted_descriptions = () if fitted_shifts is None else tuple(fitted_shifts.descriptions)
    fitted_reference = None if fitted_shifts is None else fitted_names[int(fitted_shifts.reference)]""",
)
sub(
    """    expected_shifted = np.column_stack(
        [shift.apply(result.data.treatment)[0] for shift in declared_policies]
    )
    expected_capped = np.column_stack(
        [shift.apply(result.data.treatment)[1] for shift in declared_policies]
    )""",
    """    # The replay re-applies each declared policy to the replayed dose, so the stored
    # assignment must be the one the declared policies give on the fitted data.
    observed_dose = np.asarray(result.data.treatment, dtype=float)
    data = result.data
    frame = lazy_frame(
        lambda: data.frame_like(
            {name: data.covariates[:, j] for j, name in enumerate(data.covariate_names)}
        )
    )
    expected_shifted = np.column_stack(
        [
            branch.assign(observed_dose, frame)
            for policy in declared_policies
            for _, branch in policy_branches(policy)
        ]
    )
    expected_moved = expected_shifted != observed_dose[:, None]""",
)
sub(
    """        or fitted_deltas != declared_deltas""",
    """        or fitted_descriptions != declared_descriptions""",
)
sub(
    """        or not np.array_equal(fitted_shifts.capped, expected_capped)""",
    """        or not np.array_equal(fitted_shifts.moved, expected_moved)""",
)
sub(
    """        if float(selected.delta) == 0.0:""",
    """        if is_identity_policy(selected):""",
)
sub(
    """    names = set()
    for policy in result.identified_effect.functional.interventions:
        delta = getattr(policy, "delta", None)
        name = getattr(policy, "name", None)
        if isinstance(name, str) and isinstance(delta, Real) and float(delta) == 0.0:
            names.add(name)""",
    """    from ..interventions.policy import is_identity_policy

    names = set()
    for policy in result.identified_effect.functional.interventions:
        name = getattr(policy, "name", None)
        if isinstance(name, str) and is_identity_policy(policy):
            names.add(name)""",
)
p.write_text(t, encoding="utf-8")
print("ok")
