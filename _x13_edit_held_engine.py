from pathlib import Path


def edit(path, pairs):
    p = Path(path)
    s = p.read_text(encoding="utf-8")
    for old, new in pairs:
        assert s.count(old) == 1, (path, old[:90], s.count(old))
        s = s.replace(old, new)
    p.write_bytes(s.encode("utf-8"))


edit(
    "src/cleverly/longitudinal/regimen.py",
    [
        (
            '''    for time in range(1, data.n_times + 1):
        if regimen.is_mtp(time):
            carry, target, assigned = _resolve_mtp_node(regimen, data, time)''',
            '''    for time in range(1, data.n_times + 1):
        if data.is_held_node(time):
            # An identity node of a held design: never a policy or MTP node.
            policy.append(None)
            targets.append(None)
            assignments.append(None)
            continue
        if regimen.is_mtp(time):
            carry, target, assigned = _resolve_mtp_node(regimen, data, time)''',
        ),
        (
            '''def resolve_regimens(spec: Any, n_times: int) -> tuple[RegimenSpec, ...]:''',
            '''def resolve_regimens(spec: Any, n_times: int, *, held: bool = False) -> tuple[RegimenSpec, ...]:''',
        ),
        (
            '''    n_times : int
        The number of treatment nodes, which a single arm is broadcast across.

    Returns''',
            '''    n_times : int
        The number of treatment nodes, which a single arm is broadcast across.  On a held
        design it is the number of decisions, one.
    held : bool, default=False
        Whether the design holds one baseline decision over every node.  A plan of one
        label repeated over several nodes is then read as that label.  Any other plan with
        more than one node raises :class:`ValueError`, because the later nodes keep the
        baseline value.

    Returns''',
        ),
        (
            '''    resolved: list[RegimenSpec] = []
    seen: set[str] = set()
    for label, plan in items:
        name = str(label)
        if name in seen:
            raise DataError(f"regimen label {name!r} appears twice; labels name parameters")
        seen.add(name)
        resolved.append(_resolve_one(name, plan, n_times))
    return tuple(resolved)
''',
            '''    resolved: list[RegimenSpec] = []
    seen: set[str] = set()
    for label, plan in items:
        name = str(label)
        if name in seen:
            raise DataError(f"regimen label {name!r} appears twice; labels name parameters")
        seen.add(name)
        resolved.append(_resolve_one(name, _held_plan(name, plan) if held else plan, n_times))
    return tuple(resolved)


def _held_plan(label: str, plan: Any) -> Any:
    """One plan of a held design, read as its single decision.

    A plan of one entry passes.  A static plan that repeats one label over its nodes is that
    label, since the later nodes keep the baseline value whatever the plan says there.  Any
    other plan of more than one node is refused before any learner.
    """
    nodes = _plan_nodes(label, plan)
    if nodes is None or len(nodes) == 1:
        return plan
    static = not isinstance(plan, DynamicRegimen) and not any(
        callable(node) or isinstance(node, Stochastic) or _is_mtp(node) for node in nodes
    )
    if static and all(_same_label(node, nodes[0]) for node in nodes):
        return Regimen(label, (nodes[0],)) if isinstance(plan, Regimen) else nodes[0]
    raise ValueError(
        f"regimen {label!r} declares {len(nodes)} nodes, but this design has one treatment "
        "decision, at baseline, held over every node. Declare one arm, or a one-node rule, "
        "policy or modified treatment policy; the later nodes keep the baseline value"
    )
''',
        ),
    ],
)

edit(
    "src/cleverly/longitudinal/sequential.py",
    [
        (
            '''    for time in range(1, data.n_times + 1):
        if data.is_continuous_node(time):
            continue
        at_risk = fit_masks.uncensored[:, time - 1] & fit_masks.event_free[:, time - 1]''',
            '''    for time in range(1, data.n_times + 1):
        if data.is_continuous_node(time) or data.is_held_node(time):
            continue
        at_risk = fit_masks.uncensored[:, time - 1] & fit_masks.event_free[:, time - 1]''',
        ),
        (
            '''            data.treatment_levels[time - 1],
            data.treatment_names[time - 1],
            every_level=time == 1 and not folds.is_single,''',
            '''            data.treatment_levels[time - 1],
            data.decision_name(time),
            every_level=time == 1 and not folds.is_single,''',
        ),
        (
            '''        arm = np.nan_to_num(data.treatment[:, time - 1], nan=0.0)
        if data.is_continuous_node(time):
            with phase("mechanism_fit"):''',
            '''        arm = np.nan_to_num(data.treatment[:, time - 1], nan=0.0)
        if data.is_held_node(time):
            # An identity node of a held design: its factor is exactly one in the
            # numerator and the denominator, and it fits no model.
            treatment.append({plan.label: np.ones(data.n) for plan in plans})
            treatment_observed.append(np.zeros((data.n, 0)))
            treatment_diagnostics.append(())
        elif data.is_continuous_node(time):
            with phase("mechanism_fit"):''',
        ),
    ],
)

edit(
    "src/cleverly/validation/longitudinal.py",
    [
        (
            '''    "LONGITUDINAL_CLASSIFIER_RATIO",
''',
            '''    "LONGITUDINAL_CLASSIFIER_RATIO",
    "LONGITUDINAL_HELD_DECISION",
''',
        ),
        (
            '''#: No eligible unit was censored at the node,''',
            '''#: The node is an identity node of a held design: it repeats the baseline decision, its
#: factor is exactly one, and the estimator fitted no treatment model there.
LONGITUDINAL_HELD_DECISION = "baseline decision held at this node, factor one, no model"

#: No eligible unit was censored at the node,''',
        ),
        (
            '''        at_risk = fit_masks.uncensored[:, time - 1] & fit_masks.event_free[:, time - 1]
        report = _treatment_report(result, time, at_risk)
        if report is None:
            omissions.append(
                LongitudinalNuisanceOmission("treatment", time, LONGITUDINAL_CLASSIFIER_RATIO)
            )
        else:''',
            '''        at_risk = fit_masks.uncensored[:, time - 1] & fit_masks.event_free[:, time - 1]
        held = result.data.is_held_node(time)
        report = None if held else _treatment_report(result, time, at_risk)
        if held:
            omissions.append(
                LongitudinalNuisanceOmission("treatment", time, LONGITUDINAL_HELD_DECISION)
            )
        elif report is None:
            omissions.append(
                LongitudinalNuisanceOmission("treatment", time, LONGITUDINAL_CLASSIFIER_RATIO)
            )
        else:''',
        ),
    ],
)

edit(
    "src/cleverly/assessment.py",
    [
        (
            '''    LONGITUDINAL_CENSORING_NOT_FITTED,
    LONGITUDINAL_NO_CENSORING,''',
            '''    LONGITUDINAL_CENSORING_NOT_FITTED,
    LONGITUDINAL_HELD_DECISION,
    LONGITUDINAL_NO_CENSORING,''',
        ),
        (
            '''    "LONGITUDINAL_CENSORING_NOT_FITTED",
    "LONGITUDINAL_NO_CENSORING",''',
            '''    "LONGITUDINAL_CENSORING_NOT_FITTED",
    "LONGITUDINAL_HELD_DECISION",
    "LONGITUDINAL_NO_CENSORING",''',
        ),
    ],
)

edit(
    "src/cleverly/longitudinal/estimator.py",
    [
        (
            '''        regimens = resolve_regimens(self.regimens, prepared.n_times)''',
            '''        regimens = resolve_regimens(
            self.regimens, prepared.n_decisions, held=prepared.treatment_held
        )''',
        ),
        (
            '''    if (
        msm is not None
        or data.is_competing
        or data.is_weighted''',
            '''    if (
        msm is not None
        or data.treatment_held
        or data.is_competing
        or data.is_weighted''',
        ),
        (
            '''    policy_point_mass_nodes: tuple[tuple[str, tuple[int, ...]], ...] = ()

    def describe(self, *, contrast: bool) -> list[str]:''',
            '''    policy_point_mass_nodes: tuple[tuple[str, tuple[int, ...]], ...] = ()
    #: The column of the one baseline decision a held design carries over every node, and
    #: ``None`` on a design with one decision per node.
    held_treatment: str | None = None
    #: The grid times of a container built from a time and an event column, else ``None``.
    time_grid: tuple[float, ...] | None = None

    def describe(self, *, contrast: bool) -> list[str]:''',
        ),
        (
            '''        lines = [
            f"time points: {self.n_times}",
            f"outcome family: {self.family}",
            f"regimens: {plans}",
        ]''',
            '''        lines = [
            f"time points: {self.n_times}",
            f"outcome family: {self.family}",
            f"regimens: {plans}",
        ]
        if self.held_treatment is not None:
            lines.insert(
                1,
                f"treatment: one baseline decision {self.held_treatment!r}, held over "
                f"{self.n_times} node(s)",
            )
        if self.time_grid is not None:
            lines.insert(1, f"time grid: {', '.join(f'{g:g}' for g in self.time_grid)}")''',
        ),
        (
            '''            policy_point_mass_nodes=tuple(
                (plan.label, plan.point_mass_nodes) for plan in plans if plan.point_mass_nodes
            ),''',
            '''            policy_point_mass_nodes=tuple(
                (plan.label, plan.point_mass_nodes) for plan in plans if plan.point_mass_nodes
            ),
            held_treatment=prepared.treatment_names[0] if prepared.treatment_held else None,
            time_grid=prepared.time_grid,''',
        ),
    ],
)
