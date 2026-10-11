"""L2, L4 and grid edits for the X15 post-run review. Run from the worktree root."""

from pathlib import Path


def ed(path, pairs):
    p = Path(path)
    s = p.read_bytes().decode("utf-8")
    for a, b in pairs:
        assert s.count(a) == 1, (path, a[:70], s.count(a))
        s = s.replace(a, b)
    p.write_bytes(s.encode("utf-8"))


ed(
    "docs/technical-reference/longitudinal-tmle.md",
    [
        (
            """With the treatment declared and the censoring estimated, the usual double-robust conditions apply
to the censoring factor alone. That is the common SMART analysis.""",
            """With the treatment declared and the censoring estimated, the censoring factor must be consistent.
That is the common SMART analysis. With a wrong outcome regression, the interval is conservative
for a correctly specified parametric censoring model. It is not established for a flexible
censoring learner.""",
        ),
    ],
)

ed(
    "docs/technical-reference/method-evidence/known-node-mechanisms-ltmle.md",
    [
        (
            """factor with a logistic regression on $(L_0, A_1)$. That is the usual SMART analysis, where the
double-robust condition applies to the censoring factor only. Each cell must be unbiased, cover
at the floor and report a standard error inside the SE-ratio screen.""",
            """factor with a logistic regression on $(L_0, A_1)$, which is correctly specified for this law.
That is the usual SMART analysis. With a wrong outcome regression, its interval is conservative
for a correct parametric censoring model, and it is not established for a flexible learner. Each
cell must be unbiased, cover at the floor and report a standard error inside the SE-ratio screen.""",
        ),
    ],
)

ed(
    "docs/technical-reference/method-evidence/validation-grid.md",
    [
        (
            "[three declared limits; a declared mechanism only, complete data in sample with the univariate reduction, and one wrong outcome regression](known-mechanism-dr-tmle.md#limitations)",
            "[four declared limits; a declared mechanism only, complete data in sample with the univariate reduction, one wrong outcome regression, and no missing-outcome path, whose interval the theory does not establish](known-mechanism-dr-tmle.md#limitations)",
        ),
    ],
)

ed(
    "docs/technical-reference/index.md",
    [
        (
            "[DR-TMLE contract](dr-tmle/theorem.md#a-known-treatment-mechanism); van der Laan & Gruber (2012), Benkeser et al. (2017) |",
            "[DR-TMLE contract](dr-tmle/theorem.md#a-known-treatment-mechanism); Moore & van der Laan (2009), van der Laan & Gruber (2012), Benkeser et al. (2017) |",
        ),
    ],
)
print("ok")
