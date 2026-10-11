from pathlib import Path


def edit(path, pairs):
    p = Path(path)
    s = p.read_text(encoding="utf-8")
    for old, new in pairs:
        assert s.count(old) == 1, (path, old[:70])
        s = s.replace(old, new)
    p.write_text(s, encoding="utf-8", newline="\n")


edit(
    "tests/studies/evidence/descriptions.py",
    [
        (
            '    "mix": "the contrast of the known policy mix against the label low",',
            '    "mix": (\n        "the known policy mix, as its contrast against low, and as its mean in "\n        "randomizer_projection"\n    ),',
        )
    ],
)
page = "docs/technical-reference/method-evidence/stochastic-categorical-longitudinal-tmle.md"
edit(
    page,
    [
        (
            "stated. The one-sided 99% bootstrap upper bound of the ratio of their spreads must lie below one.",
            "stated. The one-sided 99% bootstrap upper bound of the ratio of their spreads must lie below one.\n"
            "These two cells read `ey_regimen[mix]`. Every other `mix` cell reads `ate_regimen[mix vs low]`.\n\n"
            "The `power` cell is red. The contrast is -0.0488, and its reported standard error at n = 4,000\n"
            "is about 0.0237. A two-sided 5% test therefore has power near 0.54 at the declared size, and the\n"
            "cell measured 0.5575. Its bias is inside the margin and its coverage is 0.9475. The study was\n"
            "declared `gated`. By its declared red-cell route it was re-registered under `reporting`, with the\n"
            "owner row `F1-power-design`, and the run repeated with no other change. The repeat reproduced every\n"
            "artifact of the first run.",
        ),
        (
            "| one law, two nodes and three levels | the evidence covers one finite law with policies fixed before the run |",
            "| one law, two nodes and three levels | the evidence covers one finite law with policies fixed before the run |\n"
            "| the power cell is red by design | its declared size gives a power near 0.54. The `F1-power-design` owner holds it, and the `type_i_error` cell of the same law passes |",
        ),
    ],
)
print("ok")
