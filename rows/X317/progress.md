# X317 progress

## Current state

- State: plan not started.
- Branches: none.
- Open PRs: none.
- Running jobs: none.
- Open decisions: none.
- Next step: write the plan.

## The question

The seven `G42.*` rows (`StructuralNestedMean`) are the only regimen rows with `targets=None`, so every
regimen mean and contrast of such a fit takes its label from the configuration alone. They sit in
`UNDECLARED` of cleverly-tmle `tests/unit/test_measured_target_inventory.py`.

1. A regimen mean is linear in the fitted blips. Decide whether a passing coefficient cell covers such a
   mean, or whether only a mean or contrast with its own gated cell counts, as in X221's rule
   ([plan.md](../X221/plan.md) section 2).
2. Map the primary scenarios and calibration cells of the studies the rows cite, as X221 Part B did in
   `tests/end_of_study_targets.py`.
3. Declare, extend the mutations, update the tutorials that print a label (model-based-over-time does).

## Log

One dated entry per step, newest last.

- 2026-12-23: row opened.
