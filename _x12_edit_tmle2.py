from pathlib import Path

p = Path("src/cleverly/estimators/tmle.py")
t = p.read_text(encoding="utf-8")


def sub(old, new, count=1):
    global t
    assert t.count(old) >= 1, old[:90]
    t = t.replace(old, new, count)


start = t.index("    def _check_shifts(self, data: CausalData) -> None:")
end = t.index("        if data.is_continuous_treatment and not self.policies and self.msm is None:", start)
t = (
    t[:start]
    + '''    def _check_policies(self, data: CausalData) -> None:
        """Refuse a policy the treatment cannot carry, and a dose with no policy declared.

        Both directions matter.  A policy reads the treatment that a unit received,
        :math:`d(A, W)`.  On a continuous treatment its density ratio is Equation (3) of
        Díaz, Williams, Hoffman and Schenck (2023); on a categorical one it is their discrete
        formula, and a policy must map levels to levels.  A risk-ratio tilt sets a binary
        treatment coded 0 and 1.  A ``Rule`` is :math:`d(W)`, a different policy.  A
        continuous treatment with no ``policies=`` has no estimand at all, since every
        registered arm-indexed target names a level it has none of.
        """
        if self.policies and any(isinstance(item, RiskRatioTilt) for item in self.policies):
            levels = [] if data.is_continuous_treatment else list(data.treatment_levels)
            if data.is_continuous_treatment or sorted(float(level) for level in levels) != [
                0.0,
                1.0,
            ]:
                raise DataError(
                    f"RiskRatioTilt sets a binary treatment coded 0 and 1, but "
                    f"{data.treatment_name} "
                    + (
                        "is continuous"
                        if data.is_continuous_treatment
                        else f"has levels {levels}"
                    )
                    + ". It is lmtp's ipsi(), which keeps a treated unit treated with "
                    "probability delta and otherwise sets it to 0"
                )
'''
    + t[end:]
)
sub("        self._check_shifts(data)\n", "        self._check_policies(data)\n")
sub(
    """            treatment_kind=(
                ("continuous" if self.policies else "discrete")
                if treatment_kind is None
                else treatment_kind
            ),""",
    """            treatment_kind=(
                _default_treatment_kind(self.policies) if treatment_kind is None else treatment_kind
            ),""",
)
sub(
    '''    def _reference_shift(self) -> float:
        """The shift code contrasts are taken against, from ``reference=`` and the names.

        Defaults to the first declared shift rather than to the natural course, which is''',
    '''    def _reference_shift(self) -> float:
        """The policy code contrasts are taken against, from ``reference=`` and the names.

        Defaults to the first declared policy rather than to the natural course, which is''',
)
sub(
    """        names = [shift.name for shift in self.policies]
        if self.reference is None:
            return 0.0
        if str(self.reference) not in names:
            raise DataError(f"reference={self.reference!r} is not one of the shifts {names}")""",
    """        names = [policy.name for policy in self.policies]
        if self.reference is None:
            return 0.0
        if str(self.reference) not in names:
            raise DataError(f"reference={self.reference!r} is not one of the policies {names}")""",
)
# module-level helpers, placed before the class definition of TMLE
anchor = "\n\nclass TMLE:"
helpers = '''


def _all_tilts(policies: Sequence[object]) -> bool:
    """Whether every declared policy is a risk-ratio tilt, which has its own estimands."""
    return bool(policies) and all(isinstance(item, RiskRatioTilt) for item in policies)


def _refuse_mixed_tilts(policies: Sequence[object]) -> None:
    """Refuse a fit that declares risk-ratio tilts beside other policies.

    A tilt reports ``ey_rr_tilt`` and ``ate_rr_tilt``, its own estimand names, which is the
    X19 requirement that it is not reported under another policy's name.  One fit reports
    one parameter axis, so the two kinds are fitted separately.
    """
    tilts = [isinstance(item, RiskRatioTilt) for item in policies]
    if any(tilts) and not all(tilts):
        raise CapabilityError(
            "policies= holds RiskRatioTilt beside other policies. A risk-ratio tilt reports "
            "its own estimands, ey_rr_tilt and ate_rr_tilt, and one fit reports one parameter "
            "axis. Fit the tilts and the other policies separately; RiskRatioTilt(1.0) is the "
            "natural course a tilt fit contrasts against"
        )


def _default_treatment_kind(policies: Sequence[object]) -> str:
    """The treatment kind ``policies=`` declares when ``treatment_kind=`` is not passed.

    A risk-ratio tilt and a label map declare a categorical treatment.  Every other policy
    moves a dose and so declares a continuous one.  No declared policy is a discrete fit.
    """
    from ..interventions import ModifiedPolicy

    if not policies:
        return "discrete"
    categorical = all(
        isinstance(item, RiskRatioTilt)
        or (isinstance(item, ModifiedPolicy) and item.apply is not None)
        for item in policies
    )
    return "discrete" if categorical else "continuous"
'''
idx = t.index(anchor)
t = t[:idx] + helpers + t[idx:]
p.write_text(t, encoding="utf-8")
print("ok")
