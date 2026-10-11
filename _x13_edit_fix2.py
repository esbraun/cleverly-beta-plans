from pathlib import Path

p = Path("src/cleverly/longitudinal/sequential.py")
s = p.read_text(encoding="utf-8")


def sub(old, new, count=1):
    global s
    assert s.count(old) == count, (old[:80], s.count(old))
    s = s.replace(old, new)


sub('''    censoring_diagnostics : tuple of tuple of SuperLearnerDiagnostics
        Learner diagnostics from each censoring node and fitted fold.
    """
''', '''    censoring_diagnostics : tuple of tuple of SuperLearnerDiagnostics
        Learner diagnostics from each censoring node and fitted fold.
    policy_numerators : dict of str to dict of int to FloatArray
        Ratio numerators of the modified treatment policy nodes, by plan and node.
    densities : dict of int to ConditionalDensity
        Out-of-fold conditional densities of the continuous nodes.
    no_censoring_nodes : tuple of int
        Censoring nodes with no censored unit in the eligible sample.
    no_censoring_folds : dict of int to tuple of int
        By censoring node, the training folds with no censored unit.
    """
''')
sub('''    densities: dict[int, ConditionalDensity] = field(default_factory=dict)

    def cumulative(''', '''    densities: dict[int, ConditionalDensity] = field(default_factory=dict)
    #: The censoring nodes, counted from one, at which no eligible unit was censored.  The
    #: eligible sample is the rows at risk before the node, with positive weight.  Such a
    #: node's factor is exactly one at every plan, and no learner is fitted there
    #: (``survtmle`` sets ``G_dC = 1`` at ``t = 1`` and has a ``noCens`` branch for the same
    #: case).  The nuisance report shows an omission in place of a model row.
    no_censoring_nodes: tuple[int, ...] = ()
    #: By censoring node, counted from one, the one-based training folds of a cross-fitted
    #: fit that held no censored unit while the eligible sample did.  Each such fold predicts
    #: retention exactly one, which is its empirical rate, and fits no learner.
    no_censoring_folds: dict[int, tuple[int, ...]] = field(default_factory=dict)

    def cumulative(''')
sub('''    numerators: dict[str, dict[int, FloatArray]] = {
        plan.label: {} for plan in plans if plan.has_mtp
    }
    densities: dict[int, ConditionalDensity] = {}
''', '''    numerators: dict[str, dict[int, FloatArray]] = {
        plan.label: {} for plan in plans if plan.has_mtp
    }
    densities: dict[int, ConditionalDensity] = {}
    no_censoring_nodes: list[int] = []
    no_censoring_folds: dict[int, tuple[int, ...]] = {}
''')
sub('''        stayed = np.where(at_risk, data.uncensored[:, time - 1].astype(float), 0.0)
        censor_designs = {''', '''        stayed = np.where(at_risk, data.uncensored[:, time - 1].astype(float), 0.0)
        # No eligible unit was censored at this node, so the retention factor is exactly
        # one and the learner has a constant target, which a standard classifier refuses.
        # This is the first node of every default integer grid.
        eligible = at_risk & (data.weights > 0.0)
        if not np.any(eligible & ~data.uncensored[:, time - 1]):
            censoring.append({plan.label: np.ones(data.n) for plan in plans})
            censoring_observed.append(np.ones(data.n))
            censoring_diagnostics.append(())
            no_censoring_nodes.append(time)
            continue
        censor_designs = {''')
sub('''        with phase("mechanism_fit"):
            predictions, diagnostics = cross_fit_predictions(
                censoring_learner,
                data.history_design(time, include_current=True),
                stayed,
                data.weights,
                folds,
                task="classification",
                predict_designs=censor_prediction_designs,
                fit_mask=at_risk,
                groups=data.cluster,
                clip=(0.0, 1.0),
                n_jobs=n_jobs,
            )
        censoring_observed.append''', '''        constant_folds: list[int] = []
        with phase("mechanism_fit"):
            predictions, diagnostics = cross_fit_predictions(
                censoring_learner,
                data.history_design(time, include_current=True),
                stayed,
                data.weights,
                folds,
                task="classification",
                predict_designs=censor_prediction_designs,
                fit_mask=at_risk,
                groups=data.cluster,
                clip=(0.0, 1.0),
                n_jobs=n_jobs,
                constant_folds=constant_folds,
            )
        if constant_folds:
            no_censoring_folds[time] = tuple(sorted(constant_folds))
        censoring_observed.append''')
sub('''        tuple(censoring_diagnostics),
        numerators,
        densities,
    )
''', '''        tuple(censoring_diagnostics),
        numerators,
        densities,
        tuple(no_censoring_nodes),
        no_censoring_folds,
    )
''')
p.write_bytes(s.encode("utf-8"))
