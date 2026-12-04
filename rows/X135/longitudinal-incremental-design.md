# X135 (3): the `npcausal` comparator of `longitudinal-incremental` (design, 2026-12-03)

Code: cleverly-tmle branch `claude/project-thread-nybilo` @ bcd8598d: the record hooks in
`tests/studies/canonical_longitudinal_incremental.py` (`COMPARATOR_DECLARATION`, `MUTATIONS`,
`REFERENCE_ENVIRONMENT`, `PARITY`, `reference_columns`, `reference_sample`, the docstring's
"comparator run" paragraph), the manifest's pending reason, `provenance-revisions.md`,
`tests/unit/test_longitudinal_incremental_reference.py`. Runner, adapter and image unchanged
(`npcausal_longitudinal_incremental/run_study.R`, `npcausal_ipsi_adapter.R`,
`npcausal_incremental/Dockerfile`, `cleverly-npcausal:0.1.0-56a5ac1`).

## State before this change

X19 S1 registered `longitudinal-incremental` (IPSI one-step, Kennedy 2019, law A, three nodes,
deltas 0.5, 1, 2; scenarios `ipsi_folds_2`, `ipsi_folds_5`; 1,000 replicates at n = 96,000) on Python
evidence with `npcausal` 0.1.0 pending. The pre-declaration gates (`gates.py`, `gates.csv`) ran R on
three replicates of each scenario, the forced empty-cell replicate and law Ax: every estimate,
influence value and SE agrees to at most 6.7e-15, 2.5e-12, 7e-16. The full paired run (old item 9a)
never ran: the first attempt died for memory at n = 96,000 (the pinned bootstrap matrix, about 19 GB,
since streamed), then X19 moved the Python regeneration to the cloud and the R phase was left.

## Design

- **Reference-only** on the committed subject rows (X59 machinery). The full regeneration would also
  recompute about 60 CPU-h of Python properties that nothing changed.
- **Inputs.** `reference_sample` re-draws the replicate and refits the subject only for
  `result.folds.assignment` (7 s and 17 s per fit in the cloud); the refit reproduces the committed
  rows exactly (checked on replicate 0 of both scenarios; fast test on `ipsi_folds_2`). Columns:
  `fold`, `W, A1, L2, A2, L3, A3, Y`, `design__mutation`. One scenario per archive, which
  `run_study.R` already handles (`split` by scenario).
- **Gate.** G1 (estimate and SE within 1e-6, every paired replicate) on all five estimands of both
  scenarios; `reference_replicates` 1,000 each (every replicate: the margins verdict and G1 then read
  the full record). The record's own `PAIRING_GATE` (1e-10) stays the gates' tolerance; the parity
  table records each maximum, which the registration compares with it.
- **Mutations** (`CLEVERLY_X19_MUTATION`, input side): `moved_folds` (fold vector rolled by one
  row, so R cross-fits on a different partition; a different partition moved the tilted estimates
  by 4e-5 to 1e-4 in a cleverly probe on replicate 0, and the natural course not at all; reading:
  some `estimate` row of each scenario moves >= 1e-5) and `swapped_history` (L2 and L3 exchanged;
  probe moves 0.08 to 0.09; reading: every tilted `estimate` row moves >= 1e-5). The probe is
  cleverly itself, which agrees with `npcausal` to 1e-12, so it predicts R's move.

## Cost

Python inputs: 2,000 refits, about 7 cloud CPU-h. R: 2,000 `ipsi` calls at about 85 s each
(`timing.csv`, measured on the laptop), about 47 local CPU-h. Memory per R worker at n = 96,000 is
unmeasured since the bootstrap fix: the smoke measures the peak (`docker stats`), and the brief sets
`--reference-jobs` to fit the 24 GB Docker VM. Wall about 4 to 8 h. Stop rule 80 local CPU-h; under
Eric's 24 h laptop cap.

## Open for the design review

1. Is `moved_folds` strong enough at 1e-5 on one replicate's evidence (4e-5 minimum)? The smoke reads
   it on its prefix replicates.
2. Is pairing all 1,000 replicates right, or should a prefix be sized (the record's statistical claim
   is already carried by the exact gates)?
3. Anything in the reference-only path that breaks with this runner (memory per worker, `chunk_lines`
   tuned for two scenarios per replicate, int8 columns).
