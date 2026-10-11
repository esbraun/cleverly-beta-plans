from pathlib import Path
p = Path("src/cleverly/longitudinal/regimen.py")
s = p.read_text(encoding="utf-8")
def rep(old, new):
    global s
    assert s.count(old) == 1, old[:80]
    s = s.replace(old, new)
rep('''        nodes = _plan_nodes(label, plan)
        if any(callable(node) for node in ((plan,) if nodes is None else nodes)):
            # ``refuse`` runs ``check`` first, so every refusal of a rule is the shared one.
            _RULE_DECLARATION.refuse(kind)
        else:
            _RULE_DECLARATION.check(kind)
''', '''        nodes = _plan_nodes(label, plan)
        entries = (plan,) if nodes is None else nodes
        if any(callable(node) for node in entries):
            # ``refuse`` runs ``check`` first, so every refusal of a rule is the shared one.
            _RULE_DECLARATION.refuse(kind)
        else:
            _RULE_DECLARATION.check(kind)
        # Each policy node carries its own declaration, which the point-treatment
        # ``Stochastic`` check reads, so the two cannot refuse one policy differently.
        refuse_regime_densities(node for node in entries if isinstance(node, Stochastic))
''')
rep('''    kind: FunctionKind | None = plan.rule_kind if isinstance(plan, DynamicRegimen) else None
    nodes = _nodes(label, plan, n_times)
    if any(callable(node) for node in nodes):
        return DynamicRegimen(label, nodes, rule_kind=kind)''', '''    kind: FunctionKind | None = plan.rule_kind if isinstance(plan, DynamicRegimen) else None
    nodes = _nodes(label, plan, n_times)
    if any(callable(node) or isinstance(node, Stochastic) for node in nodes):
        return DynamicRegimen(label, nodes, rule_kind=kind)''')
rep('''        if not (callable(plan) or isinstance(plan, _LABEL_TYPES)):
            raise DataError(
                f"regimen {label!r} must be a treatment label, a rule d_t(H_t), or a "
                f"sequence of {n_times} of either; got {plan!r}"
            )
        # A rule gets the broadcast that a scalar arm gets.''', '''        if not (callable(plan) or isinstance(plan, (Stochastic, *_LABEL_TYPES))):
            raise DataError(
                f"regimen {label!r} must be a treatment label, a rule d_t(H_t), a known "
                f"policy Stochastic(q, name, density_kind='known'), or a sequence of "
                f"{n_times} of these; got {plan!r}"
            )
        # A rule or a policy gets the broadcast that a scalar arm gets.''')
p.write_text(s, encoding="utf-8", newline="\n")
