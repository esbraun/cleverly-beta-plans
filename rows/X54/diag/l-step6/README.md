# Step 6 probes for S-l2 and S-l3 (2026-12-22)

Run on cleverly-tmle `claude/x54-l23-code` (`a55df93f`), one cloud core, `PYTHONPATH=.`.

## Lost fits of the estimated configuration (`probe_lost.py 10 10`)

Ten draws of `unequal40` at 10 clusters per design, every configuration. With the package
`GLM` as the estimated censoring model, the censored curve designs lost these fits (the
censoring model at a late node: "a fitted probability is within 1e-13 of 0 or 1" or "the
information matrix is singular", the package GLM refusing at separation):

| design | in-sample estimated | cross-fitted estimated |
| --- | --- | --- |
| k3_l3_censored_end | 0 | 1 |
| k2_l2_censored_survival | 1 | 1 |
| k2_l3_censored_survival | 2 | 4 |
| k3_l2_censored_survival | 0 | 5 |
| k3_l3_censored_survival | 3 | 8 |
| k2_l2_censored_competing | 2 | 4 |
| k2_l3_censored_competing | 3 | 6 |
| k3_l2_censored_competing | 3 | 8 |
| k3_l3_censored_competing | 2 | 9 |

A late node's at-risk set is small, a history cell often holds no censoring event, and the
MLE is not finite there. That is the learner refusing, not the interval failing. Step 6 fits
the estimated censoring model with `SeparationTolerantLogit` (the study's quasibinomial IRLS
with `numerical_separation=True`, the correctly specified main-effects logit, declared
parametric), as S-b's node regressions do. Rerun: no censoring loss on any design.

What remains (both versions) is plan 5.2's expected unfollowed regimens on the
three-level, three-node curve designs at 10 clusters: `adverse` dropped on 1 to 3 of 10 draws,
`middle` on up to 2, `always` once, and `never` refused (the whole draw lost) once on
`k3_l3_censored_competing` cross-fitted. The pilot measures these shares at every count.

## S-l3 working-model truths (`probe_msm_truth.py`)

Three draws at 150 clusters of 40 rows, in-sample known mechanism, every coefficient's
$(\hat\beta - \beta)/\widehat{se}$: mean z within 0.2 of 0 on four designs and three links
(15 to 36 coefficients each), max |z| 1.4 to 1.8 except `k2_l2_censored_competing` (3.8 to 4.2,
one draw; per-coefficient z on four more draws of that design lie within 2.6, no sign pattern).
The fast test checks the truths solve their normal equations and, for the identity link, equal
least squares on the grid.
