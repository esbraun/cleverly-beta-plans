from pathlib import Path

ROOT = Path("C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x15/docs")


def edit(rel: str, pairs: list[tuple[str, str]]) -> None:
    path = ROOT / rel
    text = path.read_bytes().decode("utf-8")
    for old, new in pairs:
        assert text.count(old) == 1, (rel, old[:70])
        text = text.replace(old, new)
    path.write_bytes(text.encode("utf-8"))


edit(
    "roadmap.md",
    [
        (
            """score is known. Hahn (1998) gives a smaller ATT bound for a known score than for an unknown one. By
the remainder algebra""",
            """score is known. Hahn (1998) gives a smaller ATT bound for a known score than for an unknown one.

By the remainder algebra""",
        )
    ],
)
edit(
    "technical-reference/point-treatment-tmle.md",
    [
        (
            """the empirical-process term. The remainder is zero for any $\\bar Q$, and the ATC is the mirror
image. The curve is not the efficient one when the score is known.""",
            """the empirical-process term. The remainder is zero for any $\\bar Q$, and the ATC is the mirror
image.

The curve is not the efficient one when the score is known.""",
        ),
        (
            """$g_n=g_0$. The remainder is a product of the ratio error and the outcome error, so it is zero, and
the shipped curve at $(\\bar Q_\\infty,g_0)$ is exact.""",
            """$g_n=g_0$. The remainder is a product of the ratio error and the outcome error, so it is zero.
The shipped curve at $(\\bar Q_\\infty,g_0)$ is therefore exact.""",
        ),
    ],
)
edit(
    "technical-reference/longitudinal-tmle.md",
    [
        (
            """regression with every factor declared returns the truth, with and without declared censoring. It
also checks that a declared factor and a learner that returns it give one fit, for a modified
treatment policy, a held survival design, competing risks and a time-to-event container. The
""",
            """regression with every factor declared returns the truth, with and without declared censoring. It
also checks four compositions: a modified treatment policy, a held survival design, competing risks
and a time-to-event container. In each one, a declared factor and a learner that returns it give
one fit. The
""",
        )
    ],
)
print("ok")
