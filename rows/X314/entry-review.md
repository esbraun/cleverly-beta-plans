Needs another review. 1 blocker, 1 major, 0 minor, 0 nit.

## Scope and verified paths

Static review of `codex/x314-treatment`, `04b0e427194..6d5a3e7b3e6`,
against rev 7 and targeting-repair.md. Covered estimators/_treatment_policy.py,
_nuisance.py, drtmle.py, reduced.py and tmle.py at entry and refit, plus
test_treatment_policy.py and test_treatment_raw_predictions.py. The parent
reports 15 and 5 checks passing respectively. No runs under the hold. Replay
and public error handling have separate reviews.

- The route and guard switch preserves other routes. Automatic and equal
  explicit pairs remain distinct. A .004 upper carrier stays .004 under
  auto and moves to .1 under (.1,.8), rebuilding .9 for its complement.
  Independent arms retain separate projections.
- Known laws use the companion's own declaration and reuse the fitting
  declaration across training folds. Working copies retain the marker.
  A weighted sample-law tilt with a guard still meets the existing refusal
  at drtmle.py:1867-1869. The TiltedPropensity unit check only tests copying.
- Working g enters the qr and bivariate designs and signed gr2 quotient on
  initial fits and refits. Partial family replacement keeps omitted arrays
  and policy. A recorded failure in any repeat hides the first evaluation.
- The shared prediction changes separate optional batches and preserve the
  default clipping route. Both test files are additive. No shared threshold,
  exemption, allowed failure or validation floor changed in scope.

## Findings

1. **Blocker** in reduced.py:789-802, 1407-1419. Fold k predicts the
   training slab on all n rows with or without evaluation. _treatment_policy.py
   fills excluded rows from production. Thus changing just a held-out row's
   production g from .2 to .8 changes every required qr slab prediction by
   .6/n for a predictor returning the batch mean of the index. Even a
   rowwise predictor that raises outside its domain can abort on an unused
   slab row. Later slicing in the treatment dispatch cannot undo either
   effect. Restrict each policy slab prediction to positive-weight training
   rows outside k before calling the model, scatter into inert storage and
   avoid quotient arithmetic on excluded rows in _roles. Keep this mask
   independent of the observed-arm qr training mask. Pin both evaluation
   settings on initial and partial refits with an excluded-only perturbation
   and a batch-sensitive prediction spy.
2. **Major** in reduced.py:1140-1178, 1420-1430 and _nuisance.py:1617-1639.
   Each stratum model predicts all positive-weight evaluation rows before
   stitching. With strata A and B and evaluation only in B, an A regression
   raising on B's index discards a valid B companion even though none of
   A's predictions would be used. This affects pooled and foldwise fits.
   Intersect the optional mask with the current stratum before prediction,
   skip empty batches and record the stratum on a genuine failure. Apply
   the same stratum restriction to slab predictions in finding 1. Test
   an out-of-stratum exception and the corresponding in-stratum failure,
   verifying unchanged production and the correct companion disposition.

## Response

| Finding | Adoption |
| --- | --- |
| 1 | c5061766c05 masks slab batches before prediction and excludes unused quotient rows. a5575dda2b1 tests excluded rows, partial refits, zero weights and signed quotient. |
| 2 | c5061766c05 masks stratum predictions and records genuine failures. a5575dda2b1 checks pooled and foldwise isolation and disposition. |

All 25 fixed policy, raw prediction and isolation checks passed with these changes.
