from pathlib import Path

p = Path("src/cleverly/longitudinal/msm.py")
s = p.read_text(encoding="utf-8")


def rep(old, new, count=1):
    global s
    assert s.count(old) == count, (s.count(old), old[:100])
    s = s.replace(old, new)


rep(
    '''**The projection is solved on the raw outcome scale**''',
    '''**A cell may be a policy.**  A regimen with a known policy node
(:class:`~cleverly.interventions.Stochastic` inside a
:class:`~cleverly.longitudinal.DynamicRegimen`) is one more cell.  Its node inputs carry the
policy numerator in the loss weight and the per-arm predictions of its policy nodes.  The
stacked fluctuation moves those per-arm predictions by the same steps, along the cell's own
block of the design, and the cell carries their policy-weighted mean.  The plug-in and the
first curve term read that mean, and the residual reads the observed-arm prediction.  So
the projection stays a fixed-dimension stacked estimating equation over the cells, in sample
and cross-fitted alike.

**The projection is solved on the raw outcome scale**''',
)
rep(
    '''from .data import LongitudinalData, RegimenMasks
from .regimen import Plan
from .sequential import (
    _FILLER,
    _REGIMEN_ARM,
    FoldRecursionCell,
    Mechanism,
    NodeInputs,
    RegimenFit,
    SequentialStep,
    StitchedInitial,
    _clever_covariate,
    _pseudo_outcome,
    prepare_node,
    seed_carried,
    untargeted_fold_recursions,
)''',
    '''from .data import LongitudinalData
from .regimen import Plan
from .sequential import (
    _FILLER,
    _REGIMEN_ARM,
    FoldRecursionCell,
    Mechanism,
    NodeInputs,
    RegimenFit,
    SequentialStep,
    _carried,
    _policy_arm,
    pooled_node_inputs,
    prepare_node,
    seed_carried,
    untargeted_fold_recursions,
)''',
)
rep(
    '''    masks = {plan.label: data.regimen_masks(plan.values) for plan in plans}
    weights = np.asarray(data.weights, dtype=float)''',
    '''    masks = {plan.label: plan.masks(data) for plan in plans}
    # ``None`` for a plan without a policy node, whose loss weight is the deterministic one.
    numerators = {plan.label: plan.cumulative_numerator(data) for plan in plans}
    weights = np.asarray(data.weights, dtype=float)''',
)
rep(
    '''            live = [k for k, cell in enumerate(model.cells) if cell.horizon >= time]
            prepared = {k: node_inputs(k, time, carried[k]) for k in live}
            initial = np.concatenate([prepared[k].initial for k in live])
            with phase("fluctuation"):
                fluctuation = solve_fluctuation(
                    np.concatenate([prepared[k].pseudo_outcome for k in live]),
                    InitialFit(initial, {_REGIMEN_ARM: initial}),
                    Submodel(
                        np.concatenate([fluctuation_design[:, k, :] for k in live]),
                        {_REGIMEN_ARM: np.concatenate([fluctuation_design[:, k, :] for k in live])},
                        tuple(f"epsilon[{term}, t={time}]" for term in model.terms),
                        "sequential",
                    ),''',
    '''            live = [k for k, cell in enumerate(model.cells) if cell.horizon >= time]
            prepared = {k: node_inputs(k, time, carried[k]) for k in live}
            initial = np.concatenate([prepared[k].initial for k in live])
            stacked_design = np.concatenate([fluctuation_design[:, k, :] for k in live])
            initial_arms, design_arms = _stacked_arms(
                [prepared[k] for k in live], initial, stacked_design
            )
            with phase("fluctuation"):
                fluctuation = solve_fluctuation(
                    np.concatenate([prepared[k].pseudo_outcome for k in live]),
                    InitialFit(initial, initial_arms),
                    Submodel(
                        stacked_design,
                        design_arms,
                        tuple(f"epsilon[{term}, t={time}]" for term in model.terms),
                        "sequential",
                    ),''',
)
rep(
    '''            targeted = np.split(fluctuation.targeted.arms[_REGIMEN_ARM], len(live))
            for position, k in enumerate(live):
                node = prepared[k]
                steps[k].append(
                    SequentialStep(
                        time=time,
                        trained_on=node.trained_on,
                        at_risk=node.at_risk,
                        pseudo_outcome=node.pseudo_outcome,
                        initial=node.initial,
                        targeted=targeted[position],
                        clever=node.clever,
                        fluctuation=fluctuation,
                        learner_diagnostics=node.learner_diagnostics,
                        regression_target=regression_target(k, time),
                    )
                )
                carried[k] = np.where(node.at_risk, targeted[position], _FILLER)''',
    '''            targeted = np.split(fluctuation.targeted.arms[_REGIMEN_ARM], len(live))
            for position, k in enumerate(live):
                node = prepared[k]
                by_arm, marginal = _cell_policy(fluctuation, node, position, len(live))
                step = SequentialStep(
                    time=time,
                    trained_on=node.trained_on,
                    at_risk=node.at_risk,
                    pseudo_outcome=node.pseudo_outcome,
                    initial=node.initial,
                    targeted=targeted[position],
                    clever=node.clever,
                    fluctuation=fluctuation,
                    learner_diagnostics=node.learner_diagnostics,
                    regression_target=regression_target(k, time),
                    marginal=marginal,
                    targeted_by_arm=by_arm,
                )
                steps[k].append(step)
                carried[k] = np.where(node.at_risk, step.value, _FILLER)''',
)
rep(
    '''                cause=cause,
                masks=masks[label],
                n_jobs=n_jobs,
            )
''',
    '''                cause=cause,
                masks=masks[label],
                numerator=numerators[label],
                n_jobs=n_jobs,
            )
''',
)
rep(
    '''        def pooled(k: int, time: int, carried: FloatArray) -> NodeInputs:
            return _pooled_node(
                data,
                stitched[k],
                masks[model.cells[k].label],
                cumulative[model.cells[k].label],
                carried,
                time,
                cause,
            )''',
    '''        def pooled(k: int, time: int, carried: FloatArray) -> NodeInputs:
            label = model.cells[k].label
            return pooled_node_inputs(
                data,
                plan_of[label],
                stitched[k],
                masks[label],
                cumulative[label],
                numerators[label],
                carried,
                time,
                cause,
            )''',
)
rep(
    '''                cumulative_unbounded,
                cumulative,
                plan_of,
                k,
            )
            for k in range(model.n_cells)''',
    '''                cumulative_unbounded,
                cumulative,
                numerators,
                plan_of,
                k,
            )
            for k in range(model.n_cells)''',
)
# Replace _pooled_node with the stacked-arm helpers.
start = s.index("def _pooled_node(")
end = s.index("def _alternate(")
s = (
    s[:start]
    + '''def _stacked_arms(
    nodes: Sequence[NodeInputs], initial: FloatArray, design: FloatArray
) -> tuple[dict[float, FloatArray], dict[float, FloatArray]]:
    """The stacked fluctuation's arms: the observed key, and one key per policy level.

    Without a live policy cell this is ``{_REGIMEN_ARM: ...}`` alone, the solve every
    deterministic working model has always run.  With one, key :func:`_policy_arm` of level
    ``j`` stacks each policy cell's per-arm prediction at ``j``.  A cell without a policy node
    at this node stacks its observed-arm prediction under that key, which no reader takes.
    Every key travels along the stacked design, so each block moves along its own cell's
    rows of it, by the steps the observed key takes.  The score reads the observed key only,
    so the extra keys change no coefficient.

    Parameters
    ----------
    nodes : sequence of NodeInputs
        The live cells' node inputs, in stacking order.
    initial : FloatArray
        The stacked observed-arm initial predictions.
    design : FloatArray
        The stacked fluctuation design.

    Returns
    -------
    tuple of dict
        The initial fit's arms and the submodel's arms, keyed alike.
    """
    initial_arms = {_REGIMEN_ARM: initial}
    design_arms = {_REGIMEN_ARM: design}
    widths = {node.initial_by_arm.shape[1] for node in nodes if node.initial_by_arm is not None}
    for code in range(max(widths, default=0)):
        initial_arms[_policy_arm(code)] = np.concatenate(
            [node.initial if node.initial_by_arm is None else node.initial_by_arm[:, code] for node in nodes]
        )
        design_arms[_policy_arm(code)] = design
    return initial_arms, design_arms


def _cell_policy(
    fluctuation: Fluctuation, node: NodeInputs, position: int, live: int
) -> tuple[FloatArray | None, FloatArray | None]:
    """One live cell's targeted per-arm predictions and their policy-weighted mean.

    ``(None, None)`` for a cell without a policy node at this node.

    Parameters
    ----------
    fluctuation : Fluctuation
        The stacked solve of the node.
    node : NodeInputs
        The cell's node inputs.
    position : int
        The cell's block in the stacking order.
    live : int
        How many cells are stacked.

    Returns
    -------
    tuple
        ``(n, K_t)`` targeted per-arm predictions and the marginal, filled with ``0.5`` off
        the cell's at-risk rows, or ``(None, None)``.
    """
    if node.policy is None:
        return None, None
    by_arm = np.column_stack(
        [
            np.split(fluctuation.targeted.arms[_policy_arm(code)], live)[position]
            for code in range(node.policy.shape[1])
        ]
    )
    return by_arm, np.where(node.at_risk, _carried(node.policy, by_arm), _FILLER)


'''
    + s[end:]
)
rep(
    '''    return scaler.unscale_levels(np.column_stack([cell[0].targeted for cell in steps]))''',
    '''    return scaler.unscale_levels(np.column_stack([cell[0].value for cell in steps]))''',
)
rep(
    '''    cumulative_unbounded: dict[str, FloatArray],
    cumulative: dict[str, FloatArray],
    plan_of: dict[str, Plan],
    index: int,
) -> RegimenFit:''',
    '''    cumulative_unbounded: dict[str, FloatArray],
    cumulative: dict[str, FloatArray],
    numerators: dict[str, FloatArray | None],
    plan_of: dict[str, Plan],
    index: int,
) -> RegimenFit:''',
)
rep(
    '''    psi = float(np.average(cell_steps[0].targeted, weights=data.weights))
    influence = cell_steps[0].targeted - psi''',
    '''    psi = float(np.average(cell_steps[0].value, weights=data.weights))
    influence = cell_steps[0].value - psi''',
)
rep(
    '''        assignment=np.asarray(plan_of[cell.label].values),
        obs_weights=np.asarray(data.weights, dtype=float),
    )''',
    '''        assignment=np.asarray(plan_of[cell.label].values),
        obs_weights=np.asarray(data.weights, dtype=float),
        policy=plan_of[cell.label].policy,
        cumulative_numerator=numerators[cell.label],
    )''',
)
p.write_text(s, encoding="utf-8", newline="\n")
print("ok")
