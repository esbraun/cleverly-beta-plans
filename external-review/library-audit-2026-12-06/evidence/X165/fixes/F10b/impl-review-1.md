# F10b implementation review 1 (Opus medium, 2026-12-10)

Diff reviewed: tmle `claude/x165-f10b` c9da6c5a..2da4de85 (few-fold refusal, `repeats` with the median
rule). Remediated in 224f047a.

Checks run by the reviewer: targeted structural, support, refutation, EconML parity, model-check,
cell-floor design and serialization tests (366 passed); `repeats=1` vs c9da6c5a at 5, 10 and 1
folds bit-identical (estimates, variance, df, curves, labels, coefficients, folds, band critical
value, fingerprint, contrast); 2-fold 11-split fit vs hand eq. 3.14 exact (estimate, variance, central
curve; contrast is the median of per-split contrasts; band via `median_bands`; label experimental;
serialize round-trip).

## Blockers

None.

## Major

1. Subset and clustered bootstrap refits of a *valid* fit were refused: compacting frozen fold
   labels on a subset drops a fold, so a 5-fold, 8-cluster fit's 250-row subset refit realized 4
   folds and tripped the floor (with a wrong remedy). Fixed: refuter-internal frozen splits carry a
   private marker that skips the floor; the public `refit(frozen_folds=...)` still refuses 2-4
   folds. Tests: clustered subset and bootstrap_stability refutes run on a 5-fold fit; public refit
   refuses; all three fail with the fix stashed.

## Minor (all fixed)

1. `check_model` ignored a user `n_splits` on a repeated fit: now defaults to None and refuses a
   conflicting value.
2. Joint `psi_curve` docstring: columns come from each coefficient's own central split.
3. Refusal message reworded to Remark 3.1 (few folds do worse than moderate K) plus the measured
   floor of 5.
4. Redraw pool: shared across splits (commented, recorded per split); replacement seeds skip any
   planned or drawn seed.
5. Df of a repeated fit is the minimum reference df over splits, matching LTMLE (no action).
6. Two-cluster cross-fitted case restored with `repeats=11` (single split refuses; repeated runs,
   no interval).
7. Model-check 2-fold size test regained calibration, n_splits and difference-equality assertions.
8. The study hook `_pilot_fold_floor` (lets the F10 pilot's 2-fold arms through) declared
   result-neutral in `tests/canonical/provenance-revisions.md`.

## Validation gaming

None found. The floor is lowered only where a test measures the 2-fold setting itself (EconML
parity on EconML's own 2-fold split, the cell-floor design test, the model-check 2-fold controls),
each scoped and commented. Constants pinned (5 folds, 11 splits); mutation control present; no
tolerance loosened; no artifact regenerated. `refute.py` seed change leaves structural fits' old
value and touches no non-structural fit, so no registered result moves.
