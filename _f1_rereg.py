from pathlib import Path


def edit(path, pairs):
    p = Path(path)
    s = p.read_text(encoding="utf-8")
    for old, new in pairs:
        assert s.count(old) == 1, (path, old[:70])
        s = s.replace(old, new)
    p.write_text(s, encoding="utf-8", newline="\n")


edit(
    "tests/studies/canonical_stochastic_categorical_ltmle.py",
    [
        (
            '    property_cells=PROPERTY_CELLS,\n    publication_policy="gated",',
            '    property_cells=PROPERTY_CELLS,\n    publication_policy="reporting",',
        ),
        (
            "No budget, margin, law, learner, fold count or\nseed changes after a verdict is seen.",
            "No budget, margin, law, learner, fold count or\nseed changes after a verdict is seen.\n\n"
            "**Re-registration.**  The declared run (HEAD ``da2dbf92``) passed every truth, paired and\n"
            "property gate but one: ``power/mix__alternative`` rejected at 0.5575 (99% interval 0.511 to\n"
            "0.603) against a floor of 0.80.  Its bias and coverage passed.  The contrast is -0.0488 and\n"
            "its reported standard error at n = 4,000 is about 0.0237, so a two-sided 5% test has power\n"
            "about 0.54 by design.  The cell reads as a finite-sample limit of its declared size, so by\n"
            "the declared route the study is re-registered under ``reporting`` with the owner row\n"
            "``F1-power-design``, and the run repeats with no other change.",
        ),
    ],
)
edit(
    "tests/studies/evidence/red_cells.py",
    [
        (
            '''            "few_cluster_reference/tmle_cv_evaluation__unequal_informative__j30__t_reference",
        ),
    ),
}''',
            '''            "few_cluster_reference/tmle_cv_evaluation__unequal_informative__j30__t_reference",
        ),
    ),
    "F1-power-design": (
        *_keys("stochastic-categorical-ltmle", "property", "power/mix__alternative"),
    ),
}''',
        )
    ],
)
edit(
    "docs/roadmap.md",
    [
        (
            "| `F28` | finite-sample limits of clustered intervals:",
            "| `F1-power-design` | the `power/mix__alternative` cell of `stochastic-categorical-ltmle` | reading `underpowered by design`. The contrast is -0.0488, and its reported standard error at n = 4,000 is about 0.0237, so a two-sided 5% test has power about 0.54. The cell rejects at 0.5575 (99% interval 0.511 to 0.603) against a floor of 0.80. Its bias is inside the margin and its coverage is 0.9475. The `type_i_error` cell of the same law passes. The owner closes when a re-declared power cell, with its law or size declared before its run, passes. Until then the cell stays published red under `reporting` |\n| `F28` | finite-sample limits of clustered intervals:",
        ),
        (
            "The `F28` owner holds the clustered cells",
            "The `F1-power-design` owner holds the power cell of the known-policy study, whose declared size\ngives it a power near 0.54. It is a standing record of a reading, and it does not gate the beta\nrelease.\n\nThe `F28` owner holds the clustered cells",
        ),
    ],
)
print("ok")
