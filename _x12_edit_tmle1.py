from pathlib import Path

p = Path("src/cleverly/estimators/tmle.py")
t = p.read_text(encoding="utf-8")


def sub(old, new, count=1):
    global t
    assert t.count(old) >= 1, old[:90]
    t = t.replace(old, new, count)


sub(
    "from ..interventions import Incremental, IPSISet, RegimeSet, Shift, PolicySet, as_interventions",
    "from ..interventions import (\n    Incremental,\n    IPSISet,\n    Policy,\n    PolicySet,\n"
    "    RegimeSet,\n    RiskRatioTilt,\n    as_interventions,\n)\n"
    "from ..interventions.policy import refuse_policy_declarations",
)
sub(
    '        refuse_mixed_interventions(self.policies, kind="policy", holder="policies=")\n',
    '        refuse_mixed_interventions(self.policies, kind="policy", holder="policies=")\n'
    "        refuse_policy_declarations(self.policies)\n"
    "        _refuse_mixed_tilts(self.policies)\n",
)
sub(
    """                "rather than by arm. docs/roadmap.md F17 tracks this stop."
            )
        if self.msm is not None and self.reference is not None:""",
    """                "rather than by arm. docs/roadmap.md F17 tracks this stop."
                + (
                    " A working model over modified treatment policies is fitted by LTMLE "
                    "with one node: LTMLE(regimens={...}, msm=MSM(...))."
                    if self.policies
                    else ""
                )
            )
        if self.msm is not None and self.reference is not None:""",
)
sub(
    """        if self.policies:
            return "policy"
        if self.incremental:""",
    """        if self.policies:
            return "rr_tilt" if _all_tilts(self.policies) else "policy"
        if self.incremental:""",
)
p.write_text(t, encoding="utf-8")
print("ok")
