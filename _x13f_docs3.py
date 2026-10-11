from pathlib import Path

ROOT = Path(r"C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x13")


def edit(rel: str, old: str, new: str, count: int = 1) -> None:
    p = ROOT / rel
    s = p.read_text(encoding="utf-8")
    assert s.count(old) == count, (rel, old[:70], s.count(old))
    p.write_bytes(s.replace(old, new).encode("utf-8"))


B = "docs/technical-reference/method-evidence/cross-fitted-point-treatment-survival.md"
edit(
    B,
    """A probe on fresh draws, with the study's own fit and bound, separates a defect from a
finite-sample cost. It measured the mean reported standard error over the bound in each design.""",
    """The update is pooled by construction. Each outer fold fits an untargeted recursion, the fit
stitches the held-out predictions, and one fluctuation for each node is solved over every follower
([`_pooled_targeting`](https://github.com/esbraun/cleverly-tmle/blob/main/src/cleverly/longitudinal/sequential.py)).
So a fold-local update is not a candidate. The diagnostic
[`tests/diagnostics/x13_crossfit_three_arm/`](https://github.com/esbraun/cleverly-tmle/tree/main/tests/diagnostics/x13_crossfit_three_arm)
refits the cell's configuration on fresh draws, with the study's own fit and bound. It separates a
mis-scaled curve, a wrong truth or a wrong bound from a finite-sample cost. Its module records the
seeds and the command. It reads the mean reported standard error over the bound in each design.""",
)
edit(
    B,
    """The in-sample fit reaches the bound, so the truth and the bound are right. The excess falls when
the training folds grow, and it nearly disappears at n = 8,000. A fold-local update or a
mis-scaled curve would keep it at every size.""",
    """The in-sample fit reaches the bound, so the truth and the bound are right. The excess falls when
the training folds grow, and it nearly disappears at n = 8,000. A mis-scaled curve would keep it
at every size.""",
)
R = "docs/roadmap.md"
edit(
    R,
    """A probe on fresh draws put its reported standard error over the bound at "
    "1.0003 in sample, 1.082 at five folds and 1.055 at ten folds at n = 2,000, and 1.0085 at "
    "five folds at n = 8,000, so the excess is the finite-sample cost of cross-fitting saturated "
    "cell means. The owner closes when a re-declared cell, with its size or replications "
    "declared before its run, passes. Until then each cell stays published red under "
    "`reporting` |""".replace('"\n    "', ""),
    """A diagnostic on fresh draws "
    "([`tests/diagnostics/x13_crossfit_three_arm/`](https://github.com/esbraun/cleverly-tmle/tree/main/tests/diagnostics/x13_crossfit_three_arm)) "
    "put its reported standard error over the bound at 1.0003 in sample, 1.082 at five folds and "
    "1.055 at ten folds at n = 2,000, and 1.0085 at five folds at n = 8,000, so the excess is the "
    "finite-sample cost of cross-fitting saturated cell means. The owner closes when a cell is "
    "re-declared with its size and replication count chosen before its run by a stated sizing "
    "rule, such as a pass probability of at least 0.90 under exact calibration, and that cell "
    "passes. A larger run that happens to pass does not close it. Until then each cell stays "
    "published red under `reporting` |""".replace('"\n    "', ""),
)
