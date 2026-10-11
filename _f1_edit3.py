from pathlib import Path

p = Path("src/cleverly/longitudinal/estimator.py")
s = p.read_text(encoding="utf-8")


def rep(old, new):
    global s
    assert s.count(old) == 1, old[:90]
    s = s.replace(old, new)


rep(
    '''    retained: list[Plan] = []
    for plan in plans:
        values = np.array(plan.values, copy=True)
        values.setflags(write=False)
        retained.append(Plan(plan.regimen, values))
    return tuple(retained)''',
    '''    retained: list[Plan] = []
    for plan in plans:
        values = np.array(plan.values, copy=True)
        values.setflags(write=False)
        policy = tuple(None if entry is None else _frozen(entry) for entry in plan.policy)
        retained.append(replace(plan, values=values, policy=policy))
    return tuple(retained)


def _frozen(array: FloatArray) -> FloatArray:
    """A read-only copy of ``array``."""
    copied = np.array(array, copy=True)
    copied.setflags(write=False)
    return copied


def _plan_fingerprint(plan: Plan) -> str:
    """Digest the arms a plan assigned this sample, and its policy densities when it has any.

    A plan without a policy node digests ``values`` alone, exactly as before policies
    existed, and so does a plan whose every policy node collapsed to a rule.  A policy
    plan's ``values`` hold the observed codes, so two policies with the same support would
    otherwise share a digest.  Each policy entry is digested in node order, and
    :func:`~cleverly.provenance.fingerprint_array` hashes a ``None`` entry as a marker, so
    moving a policy to another node changes the digest.
    """
    if not plan.has_policy:
        return fingerprint_array(plan.values)
    return fingerprint_array(plan.values, *plan.policy)''',
)
rep(
    '''    msm_fingerprint: str | None = None

    def describe(self, *, contrast: bool) -> list[str]:''',
    '''    msm_fingerprint: str | None = None
    #: ``(label, nodes)`` per regimen with a policy node whose density was one-hot on every
    #: reachable row.  Such a node was resolved as the rule it equals, and the fit ran that
    #: rule's code.  Empty when no policy node collapsed.
    policy_point_mass_nodes: tuple[tuple[str, tuple[int, ...]], ...] = ()

    def describe(self, *, contrast: bool) -> list[str]:''',
)
rep(
    '''            for label, digest in self.plan_fingerprints:
                if label in dynamic:
                    lines.append(f"  assigned arms, {label}: {digest}")''',
    '''            for label, digest in self.plan_fingerprints:
                if label in dynamic:
                    lines.append(f"  assigned arms, {label}: {digest}")
        policies = [
            regimen.label
            for regimen in self.regimens
            if isinstance(regimen, DynamicRegimen) and regimen.has_policy
        ]
        if policies:
            lines.append(
                "  a 'q' is a known policy q_t(a | H_t) read off [W, L_1, ..., L_t] and the "
                "earlier treatments; each unit draws its arm there, and the plan's units are "
                "those whose observed arm the policy can draw"
            )
        for label, nodes in self.policy_point_mass_nodes:
            listed = ", ".join(str(node) for node in nodes)
            lines.append(
                f"  policy {label}: one-hot at node(s) {listed}, so resolved as the rule it equals"
            )''',
)
rep(
    '''        "h['L2'] > 0), rule_kind='known')], with DynamicRegimen from cleverly.longitudinal"
    ),''',
    '''        "h['L2'] > 0), rule_kind='known')], with DynamicRegimen from cleverly.longitudinal. "
        "A node that draws its arm from a known distribution is a Stochastic node in that "
        "plan: DynamicRegimen('mix', (Stochastic(q1, 'q1', density_kind='known'), 'low'))"
    ),''',
)
rep(
    '''        "longitudinal fit. LTMLE takes binary and categorical nodes, and a regimen "
        "assigns one label per unit at each node. A shift needs a conditional density of "''',
    '''        "longitudinal fit. LTMLE takes binary and categorical nodes, and a regimen "
        "assigns a label, a rule or a known policy over the levels at each node. A shift "
        "needs a conditional density of "''',
)
rep(
    '''            plan_fingerprints=tuple((plan.label, fingerprint_array(plan.values)) for plan in plans),''',
    '''            plan_fingerprints=tuple((plan.label, _plan_fingerprint(plan)) for plan in plans),
            policy_point_mass_nodes=tuple(
                (plan.label, plan.point_mass_nodes) for plan in plans if plan.point_mass_nodes
            ),''',
)
p.write_text(s, encoding="utf-8", newline="\n")
