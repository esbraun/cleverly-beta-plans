"""M1 and L2 edits for the X15 post-run review. Run from the worktree root."""

from pathlib import Path


def ed(path, pairs):
    p = Path(path)
    s = p.read_bytes().decode("utf-8")
    for a, b in pairs:
        assert s.count(a) == 1, (path, a[:70], s.count(a))
        s = s.replace(a, b)
    p.write_bytes(s.encode("utf-8"))


GAP = (
    "With `delta=`, a declaration supplies the treatment mechanism `g_A` only. The fit still "
    "estimates the observation mechanism `g_Delta`. With a wrong outcome regression, the "
    "remainder of the randomized missing-outcome construction is then linear in the error of "
    "`g_A g_Delta`, not a product of two errors. That term sits in the step at equation (21) of "
    "the proof in Díaz and van der Laan (2017), Appendix A.1. A known `g_A` does not remove it, "
    "because `g_Delta` is estimated. A simulation with a known `g_A`, a wrong outcome regression "
    "and a slowly converging observation mechanism measured coverage of 0.85 at n = 16,000, with "
    "a bias that grows with n. So a declared `g_A` alone does not establish the interval of this "
    "route. The interval is established when the outcome regression and the observation "
    "mechanism are both consistent. This is a gap in the theory, not in the evidence."
)

ed(
    "docs/technical-reference/dr-tmle/theorem.md",
    [
        (
            """Every reduction and both `reduced_crossfit` settings admit a declared mechanism. The nested
construction reuses `g_0` in every inner fold, because a declared mechanism does not depend on the
rows a model saw. An `evaluation=` companion must declare the same columns. The registered
[known-mechanism DR-TMLE study](../method-evidence/known-mechanism-dr-tmle.md) pairs each guard
with R `drtmle` (`gn=`) at a wrong outcome regression.
""",
            """Every reduction and both `reduced_crossfit` settings admit a declared mechanism. The nested
construction reuses `g_0` in every inner fold, because a declared mechanism does not depend on the
rows a model saw. An `evaluation=` companion must declare the same columns. The registered
[known-mechanism DR-TMLE study](../method-evidence/known-mechanism-dr-tmle.md) pairs each guard
with R `drtmle` (`gn=`) at a wrong outcome regression.

The statements above are for complete data. """
            + GAP
            + """ A guarded fit with `delta=` on declared data refuses `n_bootstrap=` for the same
reason: a full-refit bootstrap resamples the same estimator, so its range would carry the same
bias.
""",
        ),
        (
            "Randomization by design: `randomized=True`, or a declared known mechanism, which can depend on `W`.",
            "Randomization by design: `randomized=True`, or a declared known mechanism, which can depend on `W`. A declared mechanism supplies `g_A` only, so it does not establish the interval when the outcome regression is wrong ([a known treatment mechanism](#a-known-treatment-mechanism)).",
        ),
    ],
)

ed(
    "docs/technical-reference/method-evidence/known-mechanism-dr-tmle.md",
    [
        (
            "| complete data, in sample, with the univariate reduction | the cross-fitted, nested, bivariate and missing-data paths have exact-law evidence only |",
            "| complete data, in sample, with the univariate reduction | the cross-fitted, nested and bivariate paths have exact-law evidence only |\n"
            "| no missing-outcome path | with `delta=`, the fit still estimates the observation mechanism. With a wrong outcome regression, the interval of that route is not established, because its remainder is linear in the observation mechanism's error. This is a gap in the theory, not in the evidence. See [a known treatment mechanism](../dr-tmle/theorem.md#a-known-treatment-mechanism) |",
        ),
        (
            "[three declared limits;",
            "[three declared limits;",
        )
        if False
        else ("This study measures the known-mechanism case only.", "This study measures the complete-data known-mechanism case only."),
    ],
)

ed(
    "src/cleverly/estimators/drtmle.py",
    [
        (
            """        :meth:`~cleverly.data.CausalData.from_frame`; the fit then reads the declaration in
        place of the treatment learner, at every ``delta=`` setting.  Without either, a""",
            """        :meth:`~cleverly.data.CausalData.from_frame`; the fit then reads the declaration in
        place of the treatment learner, at every ``delta=`` setting.  The declaration
        supplies the treatment mechanism only: the observation mechanism is still estimated,
        so with a wrong outcome regression the interval of this construction is not
        established (the remainder is linear in the observation mechanism's error), and a
        guarded fit refuses ``n_bootstrap=``.  Without either, a""",
        ),
    ],
)

ed(
    "docs/technical-reference/longitudinal-tmle.md",
    [],
)
print("ok")
