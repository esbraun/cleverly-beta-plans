from pathlib import Path

p = Path("src/cleverly/study.py")
s = p.read_text(encoding="utf-8")


def rep(old, new, count=1):
    global s
    assert s.count(old) == count, (s.count(old), old[:100])
    s = s.replace(old, new)


rep(
    '''    references=("van der Laan & Gruber (2012)",),
)


@dataclass(frozen=True)
class ExplicitAdjustmentProvider:''',
    '''    references=("van der Laan & Gruber (2012)",),
)

#: The identification of a regimen set with a known policy node.  Positivity is required
#: wherever the plan puts mass, which at a policy node is every arm the policy can draw,
#: and the policy history excludes the current arm, so Assumption 2 of Díaz, Williams,
#: Hoffman and Schenck (2023) suffices.
_LONGITUDINAL_POLICY_IDENTIFICATION = Identification(
    assumptions=(
        *_LONGITUDINAL_IDENTIFICATION.assumptions[:3],
        "sequential positivity for treatment and remaining under observation, wherever a "
        "regimen or its known policy puts mass",
        "each policy density is known and fixed before the fit, and reads the history "
        "before its node but not the treatment at that node",
    ),
    required_nuisances=_LONGITUDINAL_IDENTIFICATION.required_nuisances,
    dr_condition=_LONGITUDINAL_IDENTIFICATION.dr_condition,
    references=(
        "van der Laan & Gruber (2012)",
        "Díaz, Williams, Hoffman & Schenck (2023)",
    ),
)


@dataclass(frozen=True)
class ExplicitAdjustmentProvider:''',
)
rep(
    '''            identification=_LONGITUDINAL_IDENTIFICATION,
            provider=self,''',
    '''            identification=(
                _LONGITUDINAL_POLICY_IDENTIFICATION
                if declares_policy(regimens)
                else _LONGITUDINAL_IDENTIFICATION
            ),
            provider=self,''',
)
p.write_text(s, encoding="utf-8", newline="\n")

p = Path("src/cleverly/longitudinal/regimen.py")
s = p.read_text(encoding="utf-8")
rep(
    '''def _plans(regimens: Any) -> tuple[tuple[object, Any], ...]:''',
    '''def declares_policy(regimens: Any) -> bool:
    """Whether any plan of a ``regimens=`` argument holds a known policy node.

    Reads the plans by the table of :func:`refuse_regimen_rules`, and refuses nothing: a
    plan this cannot read holds no policy node.

    Parameters
    ----------
    regimens : Any
        The ``regimens=`` argument of a fit or of a longitudinal estimand.

    Returns
    -------
    bool
        ``True`` when some node of some plan is a
        :class:`~cleverly.interventions.Stochastic` node.
    """
    for label, plan in _plans(regimens):
        try:
            nodes = _plan_nodes(label, plan)
        except DataError:
            continue
        if any(isinstance(node, Stochastic) for node in ((plan,) if nodes is None else nodes)):
            return True
    return False


def _plans(regimens: Any) -> tuple[tuple[object, Any], ...]:''',
)
rep(
    '''    "RegimenSpec",
    "refuse_regimen_rules",''',
    '''    "RegimenSpec",
    "declares_policy",
    "refuse_regimen_rules",''',
)
p.write_text(s, encoding="utf-8", newline="\n")
print("ok")
