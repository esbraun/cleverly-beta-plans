# X165-F10 plan review 3 (sign-off of rev 3)

Opus 5.5 medium, 2026-12-09. Verdict: **ready with changes**. Rev 3 addresses all 13 review-2
findings; the `DataError` unification fits the code (`DataError` defaults to `INVALID_DECLARATION`;
the study pool records `DataError` and stops on `CapabilityError`; `_refit` rewraps only
`DataError`; F1 tests using `_refused` need a `DataError` variant, which the plan moves with the
fix). The `k_eff` definition, unit and exact 99% boundary interval are correct.

1. Major. Sequential search contradicts the Rule: at K every [K', 2K') band for K' >= K runs, with
   its own c; one c cannot meet two overlapping mass rules.
2. Major. The family is every cell the Rule reads jointly (all bands >= K, both records), not one
   record and band; per-family 0.95 compounds to about 0.66. Add the guide's fallback for wide
   pilots.
3. Major. A 2K-row balanced cell gives `k_eff` about K/2; tune its size per band (4K-6K for
   [K, 2K), 2K-3K for [K/2, K)).
4. Minor. "Below the floor" should read "below nominal" (the guide's floor is 0.92).
5. Minor. State kept-fit definition, draw-until-R stopping, separate refusal accounting (fold check
   about 6% at `n_folds=2` vs `FAILURE_BOUND = 0.01`), and that `n_folds=2` coverage is conditional
   on the fold check.
6. Nit. `registered_keff.py` counts rows unweighted; note S2W's Kish count stays far above 20.

All applied in rev 4.
