# X151-F1 D1 result (2026-12-07)

- Run: plans `ea367704`, cleverly-tmle `7fec4e78`, clean trees; 168,000 replicates in two shards
  (results branches `claude/x151-f1-d1-results-shard1` at `1c8ee66b`, `-shard2` at `4d901fb0`);
  1 errored replicate (ctk4_equal40), 37 LTMLE boundary replicates (0.92% of ltmle_re+_ltmle5).
- Selection: `d1_select.py` on both shards. Output: `d1_select-output.txt`, `d1_select.json.gz`.
- Verdict: **none passes rules 1 and 2.** Per plan section 4 the D1 table returns to plan review
  with a remediation proposal; nothing is implemented and no cell is rerun.

## What failed, for the leading candidates

Failures fall in four groups (details in `d1_select.json.gz`, `r2_fail`):

1. **Real undercoverage no candidate fixes.** `iid_mix6` (propensity 0.9 in 6 of 100 clusters):
   ATT covers 0.77 to 0.79 (SE ratio 0.67 to 0.73) for every candidate; the ATE 0.91 to 0.95.
   `ctk4_equal40` (4 treated clusters of 40): ATE and EY1 cover 0.89 to 0.90 with SE ratio 1.66
   (the SE is wide; the reference df is the shortfall). `ltmle_re+_ltmle5` contrast covers
   0.923 to 0.926 (coverage floor 0.92 not met at its lower bound).
2. **Conservative-side reds under G1.** `iid_floor9`, `iid_floor10` (X151-F3), `ct_equal40` and
   `ctk20_equal40` read SE ratios 1.11 to 1.14 with coverage 0.95 to 0.97. Rule 2(a)'s per-candidate
   skip does not apply where V3t or a mode moves the interval.
3. **A selection-code defect.** Rule 2(b) fails readings whose bootstrap SE-ratio upper end is
   NaN ("hi nan"), e.g. `iid_lnorm1_J30` covering 0.956 to 0.964. That is a reading bug, not a
   coverage failure; it must be fixed and declared before any re-selection, without touching any
   threshold.
4. **Today's rule (V0/raw)** fails 88 readings, confirming F1 (giant0.5 to 0.9, re+ fewlarge 0.84,
   ct+ designs, LTMLE and JK1 giant0.5).

The rT mode does its job where it was aimed: `re+_fewlarge` ATE rT covers 0.961 against 0.911
without it.

## Next

Two families of candidate (rev 1 to 3: design counts and leverage-weighted variances; rev 4: the
IK reference df with a pretest) have now been tried and neither passes. Under the project's model
rules this qualifies for a Fable medium plan of the fix, handed back to Opus for review.
