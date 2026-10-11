from pathlib import Path


def edit(path, pairs):
    p = Path(path)
    s = p.read_text(encoding="utf-8")
    for old, new in pairs:
        assert s.count(old) == 1, (path, old[:80])
        s = s.replace(old, new)
    p.write_text(s, encoding="utf-8", newline="\n")


CAUSE = (
    "The cell is underpowered at its declared size. Its n = 4,000 was copied from the categorical "
    "study, where the contrast is 0.125. Here the contrast is -0.0488, and the exact power is "
    "0.5365. Exact power 0.80 needs n = 7,460"
)

edit(
    "docs/technical-reference/longitudinal-tmle.md",
    [
        (
            "replications it pairs to $4.9 \\times 10^{-11}$. The `low` mean and the two contrasts pair to about\n"
            "$9 \\times 10^{-3}$ per sample only, because `lmtp` pools label nodes over every arm. The",
            "replications its mean paired difference is $4.9 \\times 10^{-11}$, and the largest is\n"
            "$6.3 \\times 10^{-10}$. The `low` mean and the two contrasts are not exactness pairs, because\n"
            "`lmtp` pools label nodes over every arm. Their mean absolute paired difference is about\n"
            "$9 \\times 10^{-3}$, and the largest is 0.042. The",
        )
    ],
)
edit(
    "docs/technical-reference/method-evidence/validation-grid.md",
    [
        (
            "the policy mean pairs to 4.9e-11, and the `low` and contrast rows to about 9e-3 per sample",
            "the policy mean has a mean paired difference of 4.9e-11 and a largest of 6.3e-10; the `low` and contrast rows have a mean absolute difference of about 9e-3 and a largest of 0.042",
        ),
        (
            "the power cell is red by design under `reporting`",
            "the power cell is red under `reporting`, underpowered at its declared size (exact power 0.5365)",
        ),
    ],
)
edit(
    "docs/technical-reference/evidence.md",
    [
        (
            "29/30 cells; the power cell is red by design |",
            "29/30 cells. The power cell is underpowered at its declared size: its n = 4,000 was copied from the categorical study, and its exact power is 0.5365 |",
        )
    ],
)
edit(
    "docs/roadmap.md",
    [
        (
            "reading `underpowered by design`. The contrast is -0.0488, and its reported standard error at n = 4,000 is about 0.0237, so a two-sided 5% test has power about 0.54. The cell rejects at 0.5575 (99% interval 0.511 to 0.603) against a floor of 0.80. Its bias is inside the margin and its coverage is 0.9475. The `type_i_error` cell of the same law passes.",
            "reading `underpowered at its declared size`. Its n = 4,000 was copied from `canonical-categorical-ltmle`, where the contrast is 0.125. Here the contrast is -0.0488, so the exact power of a two-sided 5% test is 0.5365, and exact power 0.80 needs n = 7,460. The cell rejects at 0.5575 (99% interval 0.511 to 0.603) against a floor of 0.80, and that interval contains the exact power ([`tests/unit/test_stochastic_categorical_ltmle_design.py`](https://github.com/esbraun/cleverly-tmle/blob/main/tests/unit/test_stochastic_categorical_ltmle_design.py)). Its bias is inside the margin and its coverage is 0.9475. The `type_i_error` cell, on the null variant of the law, passes.",
        ),
        (
            "The `F1-power-design` owner holds the power cell of the known-policy study, whose declared size\ngives it a power near 0.54.",
            "The `F1-power-design` owner holds the power cell of the known-policy study, whose declared size\ngives it an exact power of 0.5365.",
        ),
    ],
)
edit(
    "docs/technical-reference/index.md",
    [
        (
            "categorical studies, a reporting [known-policy](method-evidence/stochastic-categorical-longitudinal-tmle.md) study;",
            "categorical studies, and a reporting [known-policy](method-evidence/stochastic-categorical-longitudinal-tmle.md) study;",
        )
    ],
)
edit(
    "tests/studies/canonical_stochastic_categorical_ltmle.py",
    [
        (
            "that pair is read under the default margins.  ``low`` differs the same way, so ``low`` and both\n"
            "contrasts pair only to about ``9e-3`` at n = 2,000 in the smoke run, and none of the three is\n"
            "an exactness witness.",
            "that pair is read under the default margins.  ``low`` differs the same way, so neither ``low``\n"
            "nor either contrast is an exactness witness.  In the committed run their mean absolute paired\n"
            "difference is about ``9e-3`` with a largest of 0.042, and ``taper``'s is ``2.3e-3`` with a\n"
            "largest of 0.017.",
        ),
        (
            "its reported standard error at n = 4,000 is about 0.0237, so a two-sided 5% test has power\n"
            "about 0.54 by design.  The cell reads as a finite-sample limit of its declared size, so by",
            "its reported standard error at n = 4,000 is about 0.0237.  The cell is underpowered at its\n"
            "declared size: n = 4,000 was copied from the categorical study, whose contrast is 0.125, and\n"
            "the exact power here is 0.5365.  The cell reads as a finite-sample limit of that size, so by",
        ),
    ],
)
print("ok")
