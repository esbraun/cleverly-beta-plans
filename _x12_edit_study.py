from pathlib import Path

p = Path("src/cleverly/study.py")
t = p.read_text(encoding="utf-8")


def sub(old, new):
    global t
    assert old in t, old[:90]
    t = t.replace(old, new, 1)


sub(
    '''    outcome_family : {"auto", "gaussian", "binomial"}
        Outcome family used by the sequential regressions.

    See Also
    --------
    PointTreatment : The same declaration for treatment given once.''',
    '''    outcome_family : {"auto", "gaussian", "binomial"}
        Outcome family used by the sequential regressions.
    continuous_treatment : sequence of str
        The treatment nodes that hold a continuous dose.  Each such node takes a modified
        treatment policy, such as :class:`~cleverly.interventions.Shift`.

    See Also
    --------
    PointTreatment : The same declaration for treatment given once.''',
)
sub(
    '''    weights_estimated: bool = False
    outcome_family: Family = "auto"

    def __post_init__(self) -> None:
        object.__setattr__(self, "treatment", tuple(self.treatment))''',
    '''    weights_estimated: bool = False
    outcome_family: Family = "auto"
    continuous_treatment: Sequence[str] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, "continuous_treatment", tuple(self.continuous_treatment))
        object.__setattr__(self, "treatment", tuple(self.treatment))''',
)
sub(
    '''            weights_estimated=self.weights_estimated,
            family=self.outcome_family,
        )

    def _outcome_roles(self) -> tuple[tuple[str, ...], tuple[str, ...]]:''',
    '''            weights_estimated=self.weights_estimated,
            family=self.outcome_family,
            continuous_treatment=self.continuous_treatment,
        )

    def _outcome_roles(self) -> tuple[tuple[str, ...], tuple[str, ...]]:''',
)
sub(
    '''            ("outcome event nodes", events, tuple(data.event_names)),
            ("outcome causes", causes, tuple(data.cause_labels)),
        )''',
    '''            ("outcome event nodes", events, tuple(data.event_names)),
            ("outcome causes", causes, tuple(data.cause_labels)),
            (
                "continuous_treatment",
                tuple(self.continuous_treatment),
                tuple(
                    name
                    for time, name in enumerate(data.treatment_names, start=1)
                    if data.is_continuous_node(time)
                ),
            ),
        )''',
)
sub(
    '''@dataclass(frozen=True)
class ExplicitAdjustmentProvider:''',
    '''#: The identification of a regimen set with a modified treatment policy node.  Díaz,
#: Williams, Hoffman and Schenck (2023), Theorem 1: under their Assumption 3 (strong
#: sequential randomization) the functional identifies the LMTP, and under Assumption 2
#: alone the same functional is the LMTP-SI.  One number, two readings.
_LONGITUDINAL_MTP_IDENTIFICATION = Identification(
    assumptions=(
        *_LONGITUDINAL_IDENTIFICATION.assumptions[:2],
        "sequential exchangeability of the natural treatment and the outcome given the "
        "recorded history (Díaz et al. 2023, Assumption 3) identifies the modified treatment "
        "policy effect; under exchangeability given the history before each node alone "
        "(Assumption 2) the same number is the LMTP-SI of their Theorem 1 (i)",
        "positivity: the dose a policy assigns, d(a_t, h_t), lies in the support of A_t given "
        "h_t wherever a_t does (Assumption 1), and so does remaining under observation",
        "each policy is known and fixed before the fit, and on a continuous node it is "
        "piecewise smooth invertible (Assumption 4); a policy reads the history and the "
        "unit's own treatment at its node, and its earlier treatment columns stand for the "
        "intervened values",
    ),
    required_nuisances=_LONGITUDINAL_IDENTIFICATION.required_nuisances,
    dr_condition=(
        "the remainder is a sum over nodes of the products of the density ratio error and "
        "the outcome regression error (Díaz et al. 2023, Theorem 3), with bounded ratios"
    ),
    references=("Díaz, Williams, Hoffman & Schenck (2023)",),
)


@dataclass(frozen=True)
class ExplicitAdjustmentProvider:''',
)
sub(
    '''            identification=(
                _LONGITUDINAL_POLICY_IDENTIFICATION
                if declares_policy(regimens)
                else _LONGITUDINAL_IDENTIFICATION
            ),''',
    '''            identification=(
                _LONGITUDINAL_MTP_IDENTIFICATION
                if declares_mtp(regimens)
                else _LONGITUDINAL_POLICY_IDENTIFICATION
                if declares_policy(regimens)
                else _LONGITUDINAL_IDENTIFICATION
            ),''',
)
sub(
    "from .longitudinal.regimen import declares_policy",
    "from .longitudinal.regimen import declares_mtp, declares_policy",
)
p.write_text(t, encoding="utf-8")

p = Path("src/cleverly/longitudinal/regimen.py")
t = p.read_text(encoding="utf-8")
old = '''def _plans(regimens: Any) -> tuple[tuple[object, Any], ...]:'''
new = '''def declares_mtp(regimens: Any) -> bool:
    """Whether any plan of a ``regimens=`` argument holds a modified treatment policy.

    Parameters
    ----------
    regimens : Any
        The ``regimens=`` argument of a fit or of a longitudinal estimand.

    Returns
    -------
    bool
        ``True`` when some node of some plan is a policy object, such as
        :class:`~cleverly.interventions.Shift`.
    """
    for label, plan in _plans(regimens):
        try:
            nodes = _plan_nodes(label, plan)
        except DataError:
            continue
        if any(_is_mtp(node) for node in ((plan,) if nodes is None else nodes)):
            return True
    return False


def _plans(regimens: Any) -> tuple[tuple[object, Any], ...]:'''
assert old in t
t = t.replace(old, new, 1)
t = t.replace('''    "declares_policy",''', '''    "declares_mtp",
    "declares_policy",''', 1)
p.write_text(t, encoding="utf-8")
print("ok")
