from pathlib import Path

ROOT = Path("C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x15/docs")


def edit(rel: str, pairs: list[tuple[str, str]]) -> None:
    path = ROOT / rel
    text = path.read_bytes().decode("utf-8")
    assert "\r\n" not in text, rel
    for old, new in pairs:
        assert text.count(old) == 1, (rel, old[:70])
        text = text.replace(old, new)
    path.write_bytes(text.encode("utf-8"))


edit(
    "technical-reference/natural-extension-verdicts.md",
    [
        (
            "This page records the source audit of thirteen compositions that the package refused or did not\n",
            "This page records the source audit of fourteen compositions that the package refused or did not\n",
        ),
        (
            """| shipped | [known treatment mechanism](point-treatment-tmle.md#known-treatment-mechanism) |

## The conditions each part inherits
""",
            """| shipped | [known treatment mechanism](point-treatment-tmle.md#known-treatment-mechanism) |
| (n) a discrete `policies=` fit, or a modified treatment policy at a categorical `LTMLE` node, on a declared mechanism | none; the refusals are removed | Díaz, Williams, Hoffman and Schenck (2023), Section 4 (the discrete formula) and Theorem 3, page 853 | the degenerate estimator $g_n=g_0$: the remainder is a product of the ratio error and the outcome error, so it is zero, and the shipped curve at $(\\bar Q_\\infty,g_0)$ is exact | none. The ratio $g^d/g$ is the only place the fit reads $g$, and the plug-in reads the observed treatment | shipped | [known treatment mechanism](point-treatment-tmle.md#known-treatment-mechanism) |

## The conditions each part inherits
""",
        ),
        (
            """| (m) | a declared mechanism equal to the design mechanism; positivity of $g_0$ on the arms $q_\\delta$ charges; the conditions of the known-regime TMLE |
""",
            """| (m) | a declared mechanism equal to the design mechanism; positivity of $g_0$ on the arms $q_\\delta$ charges; the conditions of the known-regime TMLE |
| (n) | a declared mechanism equal to the design mechanism; positivity of $g_0$ on every level the policy sends a unit to; the Theorem 3 conditions of the outcome regression |
""",
        ),
    ],
)

edit(
    "technical-reference/evidence.md",
    [
        (
            """| the declaration and a learner that returns it give the same fit, also nested and bootstrapped; the curve""",
            """| the declaration and a learner that returns it give the same fit, also nested, bootstrapped, at three arms and for a discrete modified treatment policy; the curve""",
        ),
        (
            """the bound rule fires; `subset` carries and `with_treatment` drops the declaration | coverage |""",
            """the bound rule fires; `subset` carries and `with_treatment` drops the declaration; each simulated-confounding cell declares the flipped mechanism and fits no treatment learner | coverage |""",
        ),
        (
            """a perturbed node moves the clever covariate from that node on; a dropped censoring declaration moves the estimate; the refusals fire before any learner | coverage |""",
            """a perturbed node moves the clever covariate from that node on; a dropped censoring declaration moves the estimate; a declared factor and a learner that returns it give one fit for a modified treatment policy, a held survival design, competing risks and a time-to-event container; a regimen that a declared zero leaves unidentified and the other refusals fire before any learner | coverage |""",
        ),
    ],
)
print("ok")
