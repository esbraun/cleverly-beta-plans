def edit(p: str, pairs: list[tuple[str, str]]) -> None:
    s = open(p, encoding="utf-8", newline="").read()
    for old, new in pairs:
        assert s.count(old) == 1, (p, old[:80])
        s = s.replace(old, new)
    open(p, "w", encoding="utf-8", newline="").write(s)


edit(
    "docs/technical-reference/evidence.md",
    [
        (
            "the MAR intervals cover one scalar ordinary-TMLE configuration and one binary, one-repeat stacked CV-TMLE configuration. Weighting, clusters, strata, `intermediate=`, joint targeting, and bootstrap remain refused. The stacked fit also refuses bounded-continuous outcomes, supplied folds, fold targeting, fold evaluation, and repeated splits. One outer fold and a stratified fold policy are refused for every cross-fitted fit, and not by this contract |",
            "the MAR intervals cover the ordinary-TMLE fit, with fixed weights and clusters, and one binary, one-repeat stacked CV-TMLE configuration on unweighted iid rows. Strata, `intermediate=`, and bootstrap remain refused. The stacked fit also refuses bounded-continuous outcomes, supplied folds, fold targeting, fold evaluation, and repeated splits. A joint fit's `ey_obs` equals the scalar fit bit for bit (`tests/unit/test_attributable_mar_stack.py`), so the scalar evidence covers it |",
        ),
        (
            "| `par` | `tests/discrete_law.py` | `tests/unit/test_influence_gateaux.py` | none | `IC_par == IC_ey_obs - IC_ey0` on the binary oracle | missing outcomes and controlled intermediates are refused; the exact-law identity is blind to a defect shared by both component curves |",
            "| `par` | `tests/discrete_law.py`, `tests/discrete_law_mar.py` (`par` in its functional; this law is outside the registry walk) | `tests/unit/test_influence_gateaux.py`, `tests/unit/test_influence_gateaux_attributable_mar.py` (all 18 MAR support points, also under two fixed weight functions) | `tests/unit/test_remainder_attributable_mar.py`: the remainder is $R_{\\mathrm{nc}}-R_{a_0}$ to $10^{-12}$, including the product-only case | `IC_par == IC_ey_obs - IC_ey0`; nonzero response-score witnesses on both paths; the variance reads the cross-covariance (dropping it moves the SE by 1.951); ten mutations recorded in the F20 pull request | controlled intermediates and missing-outcome strata are refused. The pointwise curve check sees each residual term at the truth, but the point and remainder checks at the truth do not, so the mutations run away from the truth |",
        ),
        (
            "| `paf` | `tests/discrete_law.py` | `tests/unit/test_influence_gateaux.py` | none | its curve is the delta-method transform of `ey_obs` and the reference-arm mean | defined only for a binary outcome with positive observed risk; small-sample coverage near zero risk is not established |",
            "| `paf` | `tests/discrete_law.py`, `tests/discrete_law_mar.py` | `tests/unit/test_influence_gateaux.py`, `tests/unit/test_influence_gateaux_attributable_mar.py` | the delta-method identity in `tests/unit/test_remainder_attributable_mar.py`, exact to $10^{-12}$ | its curve is the delta-method transform of `ey_obs` and the reference-arm mean; dropping the cross-covariance moves the SE by 1.715 | defined only for a binary outcome with positive observed risk; small-sample coverage near zero risk is not established |",
        ),
    ],
)

edit(
    "docs/technical-reference/index.md",
    [
        (
            "| [`ey_obs`, `par`, `paf`](evidence.md#the-table) exact-law and transformation checks; gated [ordinary](method-evidence/ordinary-missing-outcome-natural-course-tmle.md) and [stacked](method-evidence/stacked-missing-outcome-natural-course-cvtmle.md) missing-outcome natural-course studies |",
            "| [`ey_obs`, `par`, `paf`](evidence.md#the-table) exact-law and transformation checks; gated [ordinary](method-evidence/ordinary-missing-outcome-natural-course-tmle.md) and [stacked](method-evidence/stacked-missing-outcome-natural-course-cvtmle.md) missing-outcome natural-course studies, and the gated [missing-outcome attributable-effect study](method-evidence/missing-outcome-attributable-effects-tmle.md) |",
        ),
        (
            "Díaz, Carone & van der Laan (2016) for the MAR mean; Zheng & van der Laan (2011) and Levy (2018) for its stacked CV-TMLE |",
            "Díaz, Carone & van der Laan (2016) for the MAR mean; Zheng & van der Laan (2011) and Levy (2018) for its stacked CV-TMLE; the [MAR stack](point-treatment-tmle.md#par-and-paf-with-missing-outcomes) for PAR and PAF |",
        ),
        (
            "| R `tmle` 2.1.1 population-mean path with supplied predictions for the ordinary and stacked MAR targets; stochastic-intervention literature |",
            "| R `tmle` 2.1.1 population-mean path with supplied predictions for the ordinary and stacked MAR targets, composed per arm for PAR and PAF; stochastic-intervention literature |",
        ),
    ],
)
