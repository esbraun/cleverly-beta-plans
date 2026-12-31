Working projections in declared units

At seed 388, the conditional slope at 310 ± .5 kelvin and the logit interaction recover
their original inference. So does the validation fold with the large modifier. In the
two-stratum example 18 of 60 draws fail, down from 42. The stratum slope and the
contrast selecting it recover the same interval. For 315 + Z at seed 405 the lower limit
moves from −.150471 to −.230999 with 16 recovered draws. For 305 + Z at seed 398 the
upper limit moves from −.003101 to .072555 with 29 recovered draws, so the interval
includes zero. The analytic estimates and surviving draws are unchanged.

Docs-waiver: docs/technical-reference/conditional-effects.md: The identification, conditional moment equations and rule for singular strata remain valid. The numerical rule is in msm-projections.md.
Docs-waiver: docs/technical-reference/point-treatment-tmle.md: The fold estimator and targeting equations are unchanged. The projection section in msm-projections.md describes the subset check.
Docs-waiver: docs/user-guide/conditional-effects.md: The declared effect scales and user workflow are unchanged.
Docs-waiver: docs/user-guide/longitudinal-estimators.md: The public node declarations and reported features are unchanged.
Docs-waiver: docs/user-guide/refutation.md: The placebo operation and the distinction between computed and exact references are unchanged.

JK1 at 315 + Z, seed 388, keeps all 40 refits. Columns 3, 13, 23, 24 and 29 fail
the raw check on their own weighted solve matrices. The slope stays −.03923007440532007.
Each interval endpoint moves by about 6.91e-12. The other 35 columns are byte-identical.
