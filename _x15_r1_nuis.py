from pathlib import Path

ROOT = Path("C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x15/src/cleverly")


def edit(rel: str, pairs: list[tuple[str, str]]) -> None:
    path = ROOT / rel
    text = path.read_bytes().decode("utf-8")
    for old, new in pairs:
        assert text.count(old) == 1, (rel, old[:70])
        text = text.replace(old, new)
    path.write_bytes(text.encode("utf-8"))


edit(
    "estimators/_nuisance.py",
    [
        (
            """                mechanism_known=True,
            )
    elif fit_treatment:""",
            """                mechanism_known=True,
            )
        if policies:
            # The discrete formula reads g only in the ratio g^d / g, and the plug-in reads
            # the observed treatment, so a known g is the degenerate estimate g_n = g0: the
            # product remainder is zero and the shipped curve is exact.  The classifier route
            # learns the ratio, and the preflight refuses it beside a declaration.
            policy_set = PolicySet.evaluate(
                tuple(policies), data, propensity=propensity.values, reference=policy_reference
            )
    elif fit_treatment:""",
        ),
        (
            """    declaration and marked known, so that its targeting solves no mechanism equation.  A
    companion's propensity is the companion's own declaration in every fold.""",
            """    declaration and marked known, so that its targeting solves no mechanism equation.  A
    discrete modified treatment policy is evaluated at the declaration, as at a fitted
    mechanism.  A companion's propensity is the companion's own declaration in every fold.""",
        ),
    ],
)
print("ok")
