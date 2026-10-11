from pathlib import Path

ROOT = Path(r"C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x13")


def edit(rel: str, old: str, new: str, count: int = 1) -> None:
    p = ROOT / rel
    s = p.read_text(encoding="utf-8")
    assert s.count(old) == count, (rel, old[:70], s.count(old))
    p.write_bytes(s.replace(old, new).encode("utf-8"))


V = "src/cleverly/validation/longitudinal.py"
edit(
    V,
    """LONGITUDINAL_CONSTANT_TARGET = (
    "every follower holds the same 0 or 1 target, regression is that value"
)
""",
    """LONGITUDINAL_CONSTANT_TARGET = (
    "every follower holds the same 0 or 1 target, regression is that value"
)

#: A training fold of a cross-fitted fit held one target value, 0 or 1, at the node while the
#: sample did not.  That fold's regression is the value, so the fold fitted no learner and
#: its held-out rows start the pooled fluctuation there.  The node's model row stays, from the
#: folds that did fit, and the omission names the folds.
LONGITUDINAL_CONSTANT_TARGET_IN_FOLD = "a training fold held one 0 or 1 target, its regression is that"
""",
)
edit(
    V,
    """    horizon : int or None
        The horizon of a survival outcome role, else ``None``.
    \"\"\"

    role: str
    time: int | None
    reason: str
    regimen: str | None = None
    cause: str | None = None
    horizon: int | None = None
""",
    """    horizon : int or None
        The horizon of a survival outcome role, else ``None``.
    folds : tuple of int
        The one-based outer folds the omission applies to, for a fold-level reason. Empty
        otherwise.
    \"\"\"

    role: str
    time: int | None
    reason: str
    regimen: str | None = None
    cause: str | None = None
    horizon: int | None = None
    folds: tuple[int, ...] = ()
""",
)
edit(
    V,
    """                continue
            report = (
                _binary_report(
                    name,""",
    """                continue
            if step.constant_folds:
                omissions.append(
                    LongitudinalNuisanceOmission(
                        role,
                        step.time,
                        LONGITUDINAL_CONSTANT_TARGET_IN_FOLD,
                        regimen=fit.regimen.label,
                        cause=fit.cause,
                        horizon=fit.horizon if result.data.is_survival else None,
                        folds=step.constant_folds,
                    )
                )
            report = (
                _binary_report(
                    name,""",
)
A = "src/cleverly/assessment.py"
edit(
    A,
    """    LONGITUDINAL_CONSTANT_TARGET,
    LONGITUDINAL_HELD_DECISION,""",
    """    LONGITUDINAL_CONSTANT_TARGET,
    LONGITUDINAL_CONSTANT_TARGET_IN_FOLD,
    LONGITUDINAL_HELD_DECISION,""",
)
edit(
    A,
    """    "LONGITUDINAL_CONSTANT_TARGET",
    "LONGITUDINAL_HELD_DECISION",""",
    """    "LONGITUDINAL_CONSTANT_TARGET",
    "LONGITUDINAL_CONSTANT_TARGET_IN_FOLD",
    "LONGITUDINAL_HELD_DECISION",""",
)
# Status reason: the band leaves the parameter out.
S = "src/cleverly/_inference_status.py"
edit(
    S,
    """                "plug-in standard error leaves that node's variance out. A contrast, a "
                "restricted mean or a band that reads such a parameter takes this status "
                "too. The plug-in standard error remains as a diagnostic under \"""",
    """                "plug-in standard error leaves that node's variance out. A contrast or a "
                "restricted mean that reads such a parameter takes this status too, and the "
                "simultaneous band leaves it out. The plug-in standard error remains as a "
                "diagnostic under \"""",
)
