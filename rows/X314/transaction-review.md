Needs another review. 1 blocker, 2 major, 0 minor, 0 nit.

# X314 transaction review

Static inspection of `codex/x314-treatment` from `18f5153dacd` through `54d66b19258`, limited to dispatch, transactions, the complete targeting loop and test_treatment_transaction.py. No checks launched. The owner reports 18 transaction tests passed. The existing hold remains.

## Verified, no finding

- A failed solve with a tiny score unwinds before the next refit, joint split or successful trace append. Both update orders have explicit call prohibitions in the tests. No shared thresholds or exemptions changed.
- Equation (9) uses the production coefficient and each carry's own restricted rows and blocked columns. The path survives refits into closing, which freezes the slabs. A rejected evaluation treatment fold drops that batch and clears subsequent refit inputs.
- The outer restatements, final joint score split and objective count the binary treatment indicator once and the separate indicators individually. The stall and closing cap tests distinguish these exits from failed solves.

## Findings

**T1 blocker. Weighted outcome carries use the wrong fluctuation.** `estimators/targeting.py:1867–1876,2316–2319`, `fluctuation/iterative.py:725–732,1393–1399`, `fluctuation/submodel.py:1628–1639`. With Q alone, foldwise reductions, logistic targeting and target_weights=True, production fits along sign(H) with the magnitude in the weights. An explicit carry pair bypasses that default. The helper supplies H even when the fitting form should use sign(H). At a treated slab probability .25 the prime moves the logit by 4e instead of e before shrinkage. A later qr refit learns from those wrong residuals in either order. Evaluation refuses this combination, training does not. Pass the targeting spec to the helper and derive each carry's fitting columns by the production fitting_form rule, respecting the linear exception and existing refusals. Test a nonzero step through the slab residual and qr refit in both orders. The balanced .5 outcome in `tests/unit/test_treatment_transaction.py:31–57` hides the error.

**T2 major. Outcome failures can be reported as treatment failures.** `estimators/targeting.py:2198–2204,2544–2547,2581–2587`, `estimators/_treatment_transaction.py:62–72,98–104`. At entry the transaction defaults to (9). A failed initial gr1/gr2 evaluation prediction arrives with family but no equation from `estimators/reduced.py:853–854`. A primary outcome prediction failure has no family in the batch record either. Both acquire the treatment label. A failed (8) design construction after qr refit likewise inherits (9), and after (10) it inherits (10). Record family/component at prediction time, map the family on discard, and set the equation before constructing each design. Inject failures before the solver and assert their reported component, equation and stage.

**T3 major. Closing checkpoints report stale outcome scores.** `estimators/targeting.py:3640–3660`, `estimators/_treatment_transaction.py:74–96,118–140`. After a nonidentity closing treatment tilt the checkpoint pairs new g with the preceding outer (8) score and scale and, for bivariate reductions, the old (10) score and scale. A failed subsequent solve exposes those values as last_safe. Even the previous joint objective is absent from this closing snapshot. Recompute the affected diagnostics at the committed pair or explicitly retain and label their earlier vintage alongside current values. Keep the closing decision on its existing ruler. Test a moving closing denominator with unequal residuals followed by a failure and compare the checkpoint to direct sums. The current closing witness leaves g unchanged.

## Response

| Finding | Adoption |
| --- | --- |
| T1 | fe7f55e9267 uses the production fitting form on each carry. Nonzero logistic and linear qr refit checks exercise both orders. |
| T2 | 7409961a85d preserves prediction families and sets equation before design construction. Five prediction and three design failures injected. |
| T3 | 6d5a3e7b3e6 refreshes checkpoint scores, scales and objective at the committed pair. Direct sums check a moving bivariate close followed by outcome failure. The closing ruler stays unchanged. |

At 6d5a3e7b3e6 all 31 transaction and three injected bootstrap checks passed.
