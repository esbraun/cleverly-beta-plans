# X2 S1 `replicate-weight-tmle`: design review 5 (revision 82446c9cc)

**Verdict: queue after one small fix (S1).** The round-4 fixes for S1, N3 and N4 are correct, and
the targeted tests pass (62 passed, `/tmp/claude-0/x2-s1-dr5/tests.log`). The N2 reporting-only
switch goes too far: a row in a reporting-only cell no longer reads its SE-ratio interval at all.
The switch is also made per cell, so it can take the G0 gate away from a well-powered arm.

Counts: 0 blockers, 1 should-fix, 1 nit. S1 changes the declaration's reading.

## Checks

| item | result |
| --- | --- |
| Fallback red reading (round-4 S1) | Fixed. `power_shortfall_red(row, status, oracle, a)` now requires `finite_sample_red`, so an interval wholly outside [oracle(1−a), oracle(1+a)] stays a defect suspect. `calibration_failure` has lost its fallback exemption, so the df floor reads a fallback A15 row. `RED_READING`, the driver docstring and the witnesses (above-band, below-band, below 0.93) agree. |
| Family false-red statement | Correct. `family_false_red(..., reporting_only=)` drops those cells, which is right because they have no G0 gate. `sizing` passes the reporting-only cells. The post-pilot test recomputes `G0_REPORTING_ONLY` and the stated false red from the committed files. |
| `g0_gated` column | It is set on gated positives only: `1.0`, or `0.0` when the cell is in `G0_REPORTING_ONLY`. The verdict then reads `within band or not gated`. The test witness (SE ratio 1.3: red when gated, green when reporting-only) shows that the switch works. |
| Can a correct cell reach the switch? | Only rarely. It needs a fallback, which happened in about 4 of 40 correct pilots at the 60,000 cap. It then needs a designed pass below 0.5. But the switch is made per cell (see S1). |
| N3 (shards) | Correct. `PILOT_ROUTE["shards"]` says to rebalance `SHARD_PLAN` by cell or add a shard; neither moves a count or a seed, and no cell falls back for it. The test checks the text. |
| N4 (merge test) | Correct. `test_the_declared_merge_joins_every_checkpoint_where_the_declared_run_reads_it` runs declared shards with the guards and `PILOT_READ` stood in. It checks that the merge claims the driver's resume-key scratch, under `merged_shards` with the right shard list and argv, and that the declared run reads every property key from the joined checkpoints, with fitting refused and the one failure record joined. |

## S1 (should-fix): reporting-only drops every SE-ratio reading, and it switches whole cells; changes the declaration

**Evidence.**

- **The interval is ignored.** In properties, the verdict becomes `ratio.within(band) or not gated`.
  A reporting-only row whose SE-ratio interval is wholly above 1.07 or wholly below 0.93 is
  therefore green, with no defect reading. The new witness shows exactly this: a ratio of 1.3 reads
  green. guide/studies.md "Red cells" makes such intervals defect suspects.
- **The df floor goes silent.** `calibration_failure` starts from `row["passed"]`, so in a
  reporting-only A15 an interval wholly below 0.93 with good coverage never fires the df floor. Only
  the coverage clause still reaches it, through G1.
- **Strong arms lose their gate.** The switch reads the cell's designed pass, which is the product
  over up to 5 counted arms. A15 (R) BRR, at a centre of about 0.978 and a pass of about 1, would
  lose its G0 gate because sibling arms are weak. That is a correct, well-powered arm that should
  stay gated.

**Smallest fix.**

1. Apply the floor per arm, to each arm's own designed pass (`g0_pass_at`), and key the
   reporting-only set by cell and arm.
2. In a reporting-only row, keep G0's defect clause as a gate rather than dropping it: the row is
   red, and a defect suspect, when its SE-ratio interval lies wholly outside
   [oracle(1−a), oracle(1+a)] or wholly outside [0.93, 1.07]. Only the "inside the band" requirement
   is waived.
3. Have `calibration_failure` read the G0 interval directly, not `row["passed"]`.
4. Turn the 1.3 witness into "red as a defect suspect", and add an in-allowance witness, for example
   an interval [0.935, 0.96] reading green while reporting-only.

## Nit

N1: a reporting-only cell still runs at its capped count (A15 or A31m near 60,000) for a G0 that no
longer gates. Stating its cost in the declaration is enough; no change is needed.

## Resolution

Commit `e259c9fb1` on `claude/project-thread-xe2yph` (pushed).

| finding | status | resolution |
| --- | --- | --- |
| S1 | fixed | The floor reads each counted arm's own `g0_pass_at` (`reporting_only_arms`), and `G0_REPORTING_ONLY` is keyed `cell__arm` with that arm's identity rows. A reporting-only row waives only "inside the band": `g0_defect` keeps it red, and a defect suspect, when its interval lies wholly outside [oracle (1 - a), oracle (1 + a)] or wholly outside [0.93, 1.07], and G1 and G2 still gate. `calibration_failure` reads the intervals, not `passed`. The witness reads a 1.3 ratio as a red defect suspect, an edge interval near 0.94 as green, and an interval wholly below the allowance band as a defect; the A15 bootstrap arm at 0.935 is the only arm made reporting-only. |
| N1 | fixed | The declaration states the cost: at the 60,000 cap about 19.8 CPU-h for A15 and 28.7 for A31m, against 13.4 and 19.9 at the planned counts. |
