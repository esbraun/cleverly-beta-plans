# X376 Per-arm outcome-adaptive C-TMLE stops with a plain ValueError when no recorded row misses its outcome

Opened on 2026-12-28 from the second fix of batch E ([report](https://github.com/esbraun/cleverly-beta-plans/blob/901c72850d0f074251141054700b7435dbd0b312/rows/X248/batch-e-fix-report.md), "Open questions"). This page is the short plan.

## Finding

Where the treatment and the outcome are missing on the same rows, no row with a recorded treatment misses its outcome. The missingness model that the per-arm design reads then has one class and cannot be fitted. `CTMLE` (`src/cleverly/estimators/ctmle.py`, the check that uses `_recorded_nonrespondents`) raises `ValueError("inside the sample: no recorded row has a missing outcome, ...")`. Every other refusal of this kind is a `CapabilityError` with a reason code.

`effect.available_methods()` already lists the method as unavailable there, with the reason `invalid_declaration` and the same text (batch E, cleverly-tmle PR 1360). So the list and the fit give one reason under two kinds of error.

Rank S4: nothing is fitted and the text is right. Code that catches `CapabilityError` misses it.

## Reproduction

`test_coincident_missingness_requires_recorded_nonrespondents` in `tests/unit/test_causal_study.py` holds the current `ValueError`.

## Fix

Raise the listing's refusal when the whole recorded sample has no such row. Keep the `ValueError` for a drawn training fold that has none while the sample has some, or give it the same type: read what the neighbouring fold checks raise, and follow them.

## Acceptance

- The fit, `planned_fits` and the list give one reason code and one text.
- A sample with such rows fits as before, bit for bit.
- The changed test fails on the old code.
