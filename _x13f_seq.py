from pathlib import Path

ROOT = Path(r"C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x13")


def edit(rel: str, old: str, new: str, count: int = 1) -> None:
    p = ROOT / rel
    s = p.read_text(encoding="utf-8")
    assert s.count(old) == count, (rel, old[:70], s.count(old))
    p.write_bytes(s.replace(old, new).encode("utf-8"))


Q = "src/cleverly/longitudinal/sequential.py"
# SequentialStep gets the folds whose training rows read a constant target.
edit(
    Q,
    """    #: What the node regression was fitted to, where that is not ``pseudo_outcome``.""",
    """    #: On a cross-fitted fit, the one-based outer folds whose training rows held one target
    #: value, 0 or 1, at this node while the sample did not.  Each such fold's regression is
    #: that value (:func:`constant_target`), and the nuisance report records the folds.
    constant_folds: tuple[int, ...] = ()
    #: What the node regression was fitted to, where that is not ``pseudo_outcome``.""",
    count=1,
)
edit(
    Q,
    """def _targeted_step(
    node: NodeInputs, fluctuation: Fluctuation, *, regression_target: FloatArray | None
) -> SequentialStep:""",
    """def _targeted_step(
    node: NodeInputs,
    fluctuation: Fluctuation,
    *,
    regression_target: FloatArray | None,
    constant_folds: tuple[int, ...] = (),
) -> SequentialStep:""",
)
edit(
    Q,
    """        regression_target=regression_target,
        marginal=marginal,
        targeted_by_arm=by_arm,
        initial_by_arm=node.initial_by_arm,
    )""",
    """        regression_target=regression_target,
        marginal=marginal,
        targeted_by_arm=by_arm,
        initial_by_arm=node.initial_by_arm,
        constant_folds=constant_folds,
    )""",
)
edit(
    Q,
    """    initial_by_arm : dict of int to FloatArray
        At each policy node, row ``i``'s ``(K_t,)`` per-arm predictions from the fold that
        held row ``i`` out.  ``initial`` at that node is the observed-arm column of it.
        Empty on a plan without a policy node.
    \"\"\"

    initial: dict[int, FloatArray]
    regression_target: dict[int, FloatArray]
    diagnostics: dict[int, tuple[SuperLearnerDiagnostics, ...]]
    initial_by_arm: dict[int, FloatArray] = field(default_factory=dict)
""",
    """    initial_by_arm : dict of int to FloatArray
        At each policy node, row ``i``'s ``(K_t,)`` per-arm predictions from the fold that
        held row ``i`` out.  ``initial`` at that node is the observed-arm column of it.
        Empty on a plan without a policy node.
    constant_folds : dict of int to tuple of int
        By node, the one-based outer folds whose training rows held one target value, 0 or
        1, so that the fold's regression is that value.  A node with no such fold is absent.
    \"\"\"

    initial: dict[int, FloatArray]
    regression_target: dict[int, FloatArray]
    diagnostics: dict[int, tuple[SuperLearnerDiagnostics, ...]]
    initial_by_arm: dict[int, FloatArray] = field(default_factory=dict)
    constant_folds: dict[int, tuple[int, ...]] = field(default_factory=dict)
""",
)
edit(
    Q,
    """_FoldOutputs = dict[
    int,
    tuple[FloatArray, FloatArray, tuple[SuperLearnerDiagnostics, ...], FloatArray | None],
]""",
    """_FoldOutputs = dict[
    int,
    tuple[FloatArray, FloatArray, tuple[SuperLearnerDiagnostics, ...], FloatArray | None, bool],
]""",
)
edit(
    Q,
    """        outputs[time] = (
            node.initial[test],
            node.pseudo_outcome[test],
            node.learner_diagnostics,
            None if node.initial_by_arm is None else node.initial_by_arm[test],
        )""",
    """        outputs[time] = (
            node.initial[test],
            node.pseudo_outcome[test],
            node.learner_diagnostics,
            None if node.initial_by_arm is None else node.initial_by_arm[test],
            constant_target(node.pseudo_outcome, node.fitted_on) is not None,
        )""",
)
edit(
    Q,
    """        for test, outputs, _ in outcomes:
            for time, (held_out, target, fold_diagnostics, arms) in outputs[position].items():
                initial[time][test] = held_out
                regression_target[time][test] = target
                diagnostics[time].extend(fold_diagnostics)
                if arms is not None:
                    by_arm[time][test] = arms
        stitched.append(
            StitchedInitial(
                initial=initial,
                regression_target=regression_target,
                diagnostics={time: tuple(values) for time, values in diagnostics.items()},
                initial_by_arm=by_arm,
            )
        )""",
    """        constant_folds: dict[int, list[int]] = {}
        for fold, (test, outputs, _) in enumerate(outcomes):
            for time, (held_out, target, fold_diagnostics, arms, constant) in outputs[
                position
            ].items():
                initial[time][test] = held_out
                regression_target[time][test] = target
                diagnostics[time].extend(fold_diagnostics)
                if arms is not None:
                    by_arm[time][test] = arms
                if constant:
                    constant_folds.setdefault(time, []).append(fold + 1)
        stitched.append(
            StitchedInitial(
                initial=initial,
                regression_target=regression_target,
                diagnostics={time: tuple(values) for time, values in diagnostics.items()},
                initial_by_arm=by_arm,
                constant_folds={time: tuple(folds) for time, folds in constant_folds.items()},
            )
        )""",
)
edit(
    Q,
    """        step = _targeted_step(node, fluctuation, regression_target=stitched.regression_target[time])""",
    """        step = _targeted_step(
            node,
            fluctuation,
            regression_target=stitched.regression_target[time],
            constant_folds=stitched.constant_folds.get(time, ()),
        )""",
)
# constant_nodes(fit)
edit(
    Q,
    """def constant_target(target: FloatArray, fitted_on: BoolArray) -> float | None:""",
    """def constant_nodes(fit: RegimenFit) -> tuple[int, ...]:
    \"\"\"The nodes of ``fit`` whose regression read a constant 0 or 1 over the whole sample.

    The target is the one the regression was fitted to: the untargeted recursion's on a
    cross-fitted fit, else the pseudo-outcome.  A non-empty answer gives every parameter
    that reads ``fit`` the ``"constant_node_plugin"`` status, because each such node's term
    of the influence curve is identically zero.

    Parameters
    ----------
    fit : RegimenFit
        One regimen's fit at one cause and horizon.

    Returns
    -------
    tuple of int
        The one-based nodes, in time order.
    \"\"\"
    return tuple(
        step.time
        for step in fit.steps
        if constant_target(
            step.pseudo_outcome if step.regression_target is None else step.regression_target,
            step.trained_on,
        )
        is not None
    )


def constant_target(target: FloatArray, fitted_on: BoolArray) -> float | None:""",
)
