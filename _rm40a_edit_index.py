root = "C:/Users/erics/Documents/Projects/cleverly-tmle-beta-rm40a/"
path = "docs/technical-reference/dr-tmle/index.md"
T = "theorem.md#the-conditioning-terms-are-linear-in-one-error"
reps = [
    (
        """The reported interval is valid **conditional on** the practitioner obtaining adequate primary and
reduced-regression fits. Those are rate conditions on estimated functions. They are not verifiable
from a fit's own output, and **numerical score convergence does not verify them**. Read
[solved scores do not establish nuisance consistency](diagnostics.md#solved-scores-do-not-establish-nuisance-consistency),
which is the single most important page in this section.""",
        f"""The reported interval is valid **conditional on** Theorem 1's conditions. Those are rate
conditions on estimated functions. They are not verifiable from a fit's own output, and
**numerical score convergence does not verify them**. With one nuisance wrong, adequate fits are
not enough: [the conditioning terms]({T}) decide. Read
[solved scores do not establish nuisance consistency](diagnostics.md#solved-scores-do-not-establish-nuisance-consistency),
which is the single most important page in this section.

The interval is valid when both nuisances are consistent, under DR-TMLE's own reduced-regression
and solve conditions. With one nuisance inconsistent, the two extra equations remove the part of
the first-order remainder that is a function of the consistent nuisance. The rest can stay first
order. The one-wrong interval is valid for a declared known mechanism and conservative for a
correctly specified parametric mechanism. With a data-adaptive learner for the consistent
nuisance it is not established ([the case table]({T})).""",
    ),
    (
        """not aim at a smaller error for `Ψ̂`. It aims at asymptotic linearity when one primary nuisance is
inconsistent, so its interval needs weaker conditions.""",
        f"""not aim at a smaller error for `Ψ̂`. It removes the part of the first-order remainder that is
a function of the consistent nuisance. The interval is established with one wrong nuisance only
in the cases [the theorem]({T}) lists.""",
    ),
    (
        """Ordinary TMLE is **doubly robust for consistency and singly robust for inference**, and that
distinction is the whole of what this variant is for.""",
        """Ordinary TMLE is **doubly robust for consistency and singly robust for inference**. DR-TMLE
narrows that gap. It closes it only in the cases the theorem lists.""",
    ),
    (
        """DR-TMLE solves two further score equations, built from reduced-dimension regressions, so that valid
inference can survive one inconsistent primary nuisance.""",
        """DR-TMLE solves two further score equations, built from reduced-dimension regressions. They remove
the part of that first-order remainder that is a function of the consistent nuisance. The part
that is not, `R_{3,n}` or `R̃_{5,n}`, can stay first order.""",
    ),
    (
        """| you doubt one nuisance and still want an interval | an interval entitled to be believed under weaker conditions | the reduced regressions are refitted inside the alternation, so a fit costs several rounds of several regressions |
| both nuisances are consistent | nothing you need. The corrections converge to zero and the curve converges to the efficient curve | the extra cost, for no gain. This is the case the variant is not for |
| you want a narrower interval | this is not that. The union model it stays valid over is larger than the model it is efficient in | the corrected curve is the estimator's own influence function and not the efficient one |""",
        """| you doubt one nuisance and still want an interval | an interval that is valid for a known mechanism and conservative for a correctly specified parametric mechanism. With a data-adaptive learner it is not established | the reduced regressions are refitted inside the alternation, so a fit costs several rounds of several regressions |
| both nuisances are consistent | nothing you need. The corrections converge to zero and the curve converges to the efficient curve | the extra cost. The corrections add cost and no asymptotic gain here |
| you want a narrower interval | this is not that | the corrected curve is the estimator's own influence function and not the efficient one |""",
    ),
    (
        """for**. That fixed dimension is the whole argument: the reduced regressions can be estimated fast
enough whether or not the primary nuisances can.""",
        """for**. That fixed dimension makes the reduced regressions estimable at a univariate rate. It does
not control the conditioning term, which conditions on the true nuisance as well
([the theorem]({T})).""".replace("{T}", T),
    ),
    (
        """**One guard removes the whole first-order remainder; two over-correct.** Each extra equation
subtracts a projection of $R_2$. Where both projections are onto all of $\\sigma(W)$, either one
recovers the whole of it, so the pair leaves exactly $-R_2$. That is arithmetic on a finite-support
law rather than a defect. Asymptotically at most one of the two errors fails to vanish, so at most
one projection is non-negligible, which is why both are solved by default.""",
        f"""**On a finite law whose consistent nuisance separates every cell, one guard removes the whole
first-order remainder; two over-correct.** Each extra equation subtracts a projection of $R_2$.
Where both projections are onto all of $\\sigma(W)$, either one recovers the whole of it, so the
pair leaves exactly $-R_2$. That is arithmetic on a finite-support law rather than a defect. On a
continuous law one guard removes the projection on $\\sigma(\\hat g)$ only, and the conditioning
term can remain. [The theorem]({T}) lists when it vanishes. Both equations are solved by
default, because a fit does not know which nuisance is wrong. With one nuisance consistent, the
correction built from its residual tends to zero (Appendix C), so the pair costs nothing
asymptotically.""",
    ),
    (
        """that it has since been checked against Theorem 1's own appendices at a nonzero $Q_r$, and against a
perturbation of the law where in each half of the union model the corrected curve is the efficient
influence function row for row.""",
        """that it has since been checked against Theorem 1's own appendices at a nonzero $Q_r$, and against a
perturbation of the law where in each half of the union model the corrected curve is the efficient
influence function row for row. These exact laws let the consistent nuisance separate every cell,
so the conditioning term is zero on them. `tests/unit/test_conditioning_remainder_drtmle.py` adds
a law where it is not.""",
    ),
]
s = open(root + path, encoding="utf8").read()
for a, b in reps:
    assert s.count(a) == 1, a[:70]
    s = s.replace(a, b)
open(root + path, "w", encoding="utf8", newline="\n").write(s)
print("ok")
