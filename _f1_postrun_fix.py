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
    "docs/technical-reference/method-evidence/stochastic-categorical-longitudinal-tmle.md",
    [
        (
            "follow the plan, while `lmtp` pools over every arm. These pairs and the two contrasts therefore\n"
            "differ by up to about $9 \\times 10^{-3}$ per sample. They are read under the default paired\n"
            "margins,",
            "follow the plan, while `lmtp` pools over every arm. For `low` and the two contrasts the mean\n"
            "absolute paired difference is about $9 \\times 10^{-3}$, and the largest is 0.040 to 0.042. For\n"
            "`taper` they are $2.3 \\times 10^{-3}$ and 0.017. For `mix` the mean paired difference is\n"
            "$4.9 \\times 10^{-11}$, and the largest is $6.3 \\times 10^{-10}$. The pairs are read under the\n"
            "default paired margins,",
        ),
        (
            "The `power` cell is red. The contrast is -0.0488, and its reported standard error at n = 4,000\n"
            "is about 0.0237. A two-sided 5% test therefore has power near 0.54 at the declared size, and the\n"
            "cell measured 0.5575. Its bias is inside the margin and its coverage is 0.9475.",
            "The `power` cell is red because it is underpowered at its declared size. Its n = 4,000 was\n"
            "copied from the categorical study, where the contrast is 0.125. Here the contrast is -0.0488,\n"
            "and the exact power of a two-sided 5% test is 0.5365. Exact power 0.80 needs n = 7,460. The cell\n"
            "measured 0.5575, and its 99% interval contains the exact power. Its bias is inside the margin\n"
            "and its coverage is 0.9475.",
        ),
        (
            "| the power cell is red by design | its declared size gives a power near 0.54. The `F1-power-design` owner holds it, and the `type_i_error` cell of the same law passes |",
            "| the power cell is underpowered at its declared size | the size was copied from a study with a contrast 2.56 times larger, so the exact power is 0.5365. The `F1-power-design` owner holds it. The `type_i_error` cell, on the null variant of the law, passes |",
        ),
        (
            "| `low`, `taper` and both contrasts pair to about $9 \\times 10^{-3}$ only |",
            "| `low`, `taper` and both contrasts are not exactness pairs | the mean absolute paired difference is about $9 \\times 10^{-3}$ for `low` and the contrasts, with a largest of 0.040 to 0.042, and $2.3 \\times 10^{-3}$ for `taper`, with a largest of 0.017.",
        ),
    ],
)
# the limits row now has an extra cell boundary; fix the remainder of that row
p = Path("docs/technical-reference/method-evidence/stochastic-categorical-longitudinal-tmle.md")
s = p.read_text(encoding="utf-8")
old = "with a largest of 0.017. `lmtp` pools label nodes over every arm, and this package fits them on the followers. Only `ey_regimen[mix]` is an exactness pair |"
old0 = "with a largest of 0.017. | `lmtp` pools label nodes over every arm, and this package fits them on the followers. Only `ey_regimen[mix]` is an exactness pair |"
assert s.count(old0) == 1
s = s.replace(old0, "with a largest of 0.017. `lmtp` pools label nodes over every arm, and this package fits them on the followers. Only `ey_regimen[mix]` is an exactness pair |")
p.write_text(s, encoding="utf-8", newline="\n")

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
