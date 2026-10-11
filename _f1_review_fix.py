from pathlib import Path


def edit(path, pairs):
    p = Path(path)
    s = p.read_text(encoding="utf-8")
    for old, new in pairs:
        assert s.count(old) == 1, (path, old[:70])
        s = s.replace(old, new)
    p.write_text(s, encoding="utf-8", newline="\n")


edit(
    "docs/technical-reference/longitudinal-tmle.md",
    [
        (
            "| node regression | covariate history, on the rows that stay on the plan |",
            "| node regression | covariate history, plus the arms of earlier policy nodes, on the rows that stay on the plan |",
        ),
        (
            "Mutations M1 to M9 each move the estimate\nor the curve by more than $10^{-4}$.",
            "Mutations M1 to M7 each move the estimate\nor the curve away from the oracle by more than $10^{-4}$. M8 and M9 each fail the targeting\nwitness by more than $10^{-4}$: the carried mean against its longhand, and the solved score.",
        ),
        (
            "smoke run paired the policy mean to within $2 \\times 10^{-10}$ on three replicates. The gate is\n$10^{-6}$.",
            "smoke run, which is not committed, must pair the policy mean to within the declared gate of\n$10^{-6}$. The study's committed primary rows will carry the measured pairs.",
        ),
        (
            "| contrasts, bands, `longitudinal_truncation_curve` | none; they read the stacked curves and the frozen plans | `tests/unit/test_longitudinal_policy_plumbing.py` replays a policy fit |",
            "| contrasts, bands, `longitudinal_truncation_curve` | none; they read the stacked curves and the frozen plans | `tests/unit/test_longitudinal_policy_plumbing.py` replays a policy fit under truncation. The `simultaneous_coverage` cell of the registered study measures the band, and its run is pending |",
        ),
        (
            "| `tests/unit/test_pooled_longitudinal_policy_targeting.py` recomputes the stitch by hand and holds three mutations |",
            "| `tests/unit/test_pooled_longitudinal_policy_targeting.py` recomputes the stitch by hand. Three mutations fail it or the pooled score: a per-fold fluctuation, an observed-arm carry in the fold recursion, and per-level blocks moved to other rows |",
        ),
        (
            "| `tests/unit/test_longitudinal_policy_msm.py`, at one and at five folds |",
            "| `tests/unit/test_longitudinal_policy_msm.py`, at one and at five folds, under the identity and logit links, and over survival cells |",
        ),
    ],
)
edit(
    "docs/technical-reference/evidence.md",
    [
        (
            "the pooled cross-fitted longhand and three mutations in `tests/unit/test_pooled_longitudinal_policy_targeting.py`;",
            "the pooled cross-fitted longhand in `tests/unit/test_pooled_longitudinal_policy_targeting.py`, with a per-fold fluctuation, an observed-arm fold carry and moved per-level blocks as its mutations;",
        ),
        (
            "a projection over policy cells and the policy-cell carry at one and five folds in `tests/unit/test_longitudinal_policy_msm.py`;",
            "a projection over policy cells, the policy-cell carry, and logit and survival reductions at one and five folds in `tests/unit/test_longitudinal_policy_msm.py`;",
        ),
    ],
)
edit(
    "docs/technical-reference/natural-extension-verdicts.md",
    [
        (
            "| shipped, for a known policy density that does not read the natural value $A_t$ |",
            "| implemented, for a known policy density that does not read the natural value $A_t$. Its registered study is declared and not yet run |",
        )
    ],
)
edit(
    "docs/technical-reference/scope-and-refusals.md",
    [
        (
            "and the clever covariate is the ratio of the policy to the bounded mechanism |",
            "and the clever covariate is the ratio of the policy to the bounded mechanism. Exact-law tests cover it, and its registered study is declared and not yet run |",
        )
    ],
)
edit(
    "src/cleverly/validation/longitudinal.py",
    [
        (
            "    present on a competing-risk fit only.",
            "    present on a competing-risk fit only.  So a policy that is one-hot on one sample, and so\n    resolves as a rule, and not on another changes which columns the report has.",
        )
    ],
)
edit(
    "tests/studies/canonical_stochastic_categorical_ltmle.py",
    [
        (
            "that pair is read under the default margins.",
            "that pair is read under the default margins.  ``low`` differs the same way, so ``low`` and both\ncontrasts pair only to about ``9e-3`` at n = 2,000 in the smoke run, and none of the three is\nan exactness witness.  The study page states this limit.",
        )
    ],
)
print("ok")
