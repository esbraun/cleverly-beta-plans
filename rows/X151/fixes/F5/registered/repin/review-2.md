# Design review 2 of the re-pin at ATT_ARM_FLOOR = 24 (Opus, 2026-12-16, confirming)

Narrow repeat of review 1. Reviewed tmle 779c639e..9b25b9a3 on `claude/x151-f5-floor24` against
Eric's three decisions of 2026-12-16. `plan --shards 4` and
`pytest -q -n 2 tests/unit/test_sparse_arm_support.py` (20 passed) run at 9b25b9a3.

## What checks out

- **Decision 1 (E1).** `ATT_POOL` holds the eight cells; `ATT_FILED` = mix6_noid, ATT6_0.9_noid,
  SATT0.015_3, SATT0.02_4, run at D7's `R` as reported cells; `ATT_POOL_D7` (12) is judged and
  reported under `att_reported`, with the eight cells' pooled `[F_att, 4F_att/3)` band. The pool
  keeps 0.945, Holm 0.01, CP99 >= 0.92, merge 1000.
- **Rule 1'** matches `d7_select.judge`: bands `[F,2F)`, `[2F,4F)`, `[4F,inf)`, `[F,4F/3)` at
  `F_att` = 24, at least 200 supported fits, `binom.cdf(x, n, 0.935)`, one Holm family at 0.01 over
  every tested band of every cell (18 bands over 8 cells, against D7's 27 over 12). It reads each
  cell's first `N` replicates. The witness `test_att_rule1_rejects_one_undercovered_cell_band`
  fails one band at 0.88 and passes the all-covered case.
- **Inputs.** `att_rule1` equals `select-3b952a27cf_17bbd63c2b.json` candidate 24.0 band for band
  on all eight cells (0 mismatches). `N` agrees with `att_pool`, and `att_pool`'s `(n1, x1)` and
  `(n2, x2)` equal `att_rule1`'s `[F,2F)` and `[2F,4F)` + `[4F,inf)`.
- **Forecast simulation.** Jeffreys predictive per band at D7's count, Holm on sorted p-values.
  Its all-steps test agrees exactly with Holm's first-step test here (0.97441 both). On D7's
  data the eight cells read `[F,2F)` 6840/7191 = 0.951, `[2F,inf)` 15728/16634 = 0.9455, and the
  lowest per-cell band 0.936 (SATT0.02_3, p = 0.57 against 0.935).
- **Decision 2.** `FAMILY_BAR` stays 0.95. ct_equal100 and iid_equal100_noid run at 4,000 and
  iid_equal100 at 8,000. `test_the_family_forecast_is_the_stated_one` replaces the xfail.
- **Decision 3.** The k=6 and steep-tail families are reported cells, read by rule 4'.
- **Numbers agree with the code.** The plan prints family 0.8880, att_rule1 0.9744, att_pool
  0.9749 (23,821 expected), rule3a att 0.9838, stratum arm 0.9857, 172,400 replicates, and core
  8.0 core-hours (4 x 218 units, 42,600 replicates). The docstring states each of these.
- **No gate threshold was lowered.** The unit test's per-reading floor for the stated readings is
  0.97, not 0.98. That is a forecast assertion, not a gate. Listing `stratum arm` there is
  unnecessary at 0.986, but harmless.
- **Review 1's minors.** m1: the `ATT_POOL` comment lists all eight cells. m2: stated. m3: the
  first-`N` design weights are declared. m5: the 360 fits are stated. m6: the clustered stratum
  is marked report-only. m4: see M1 below.

## Findings

- **M1 (should-fix): the `att_weight` mutation cannot fail to fire at F_att = 24 (review 1's
  m4, not addressed).**
  - The control reads `mix6_noid` ATT and fires when the mutated supported coverage's 99% CP
    lower end is under 0.92. At 24 the shipped rule supports about 265 of 3,600 mix6 ATT fits:
    D7 shows 92.6% of the cell's ATT fits under 24. At that count even a 0.943 point gives a lower
    end of 0.896. D7's sibling ATT6_0.9_noid reads 244/258, lower end 0.899.
  - So if the mutation changed nothing, the reading would still "fire". Its forecast power of
    1.0000 measures the cell's small supported count, not the mutation.
  - E1 makes this starker, because mix6's shipped ATT (0.879) is now itself an unclaimed, filed
    reading. The cell is still the right law for this control. It is the only ATT law with mass
    under 24: the eight claimed cells hold 0.0 to 2.4% of their ATT fits there.
  - Fix: fire on the fits the mutation newly supports, that is, labelled under the shipped rule
    and supported under `att_weight_`. That set is disjoint from the shipped supported set, and
    empty when the mutation has no effect. Require it to hold at least `MIN_SUPPORTED` fits (or a
    declared share of the cell) and its 99% CP upper end to be under 0.935, or its lower end under
    0.92.
  - Proxy from D7's units: the raw interval covers 0.829 on mix6's ATT fits under 24 (ATT6:
    0.824). On about 3,300 fits that gives power near 1, so pooling mix6 and ATT6 (7,200
    replicates) is optional.
  - Update `mutation_power`'s development reading to that set. Have the smoke confirm the
    newly supported count, which was m4's ask.
- **m1: no remediation table.** `review-1.md` has no table of finding, adopted or rejected,
  section and reason ("Revising a plan"). Append one that maps B2/M1-M5/m1-m6 to the E1, FAMILY_BAR
  and 2x-R changes.
- **m2: the twelve-cell near-floor band.** Decision 1 asks to report "the 12-cell pool and the
  [F,4F/3) band". `att_reported` gives the twelve-cell pool and the eight-cell `[F_att, 4F_att/3)`
  band (D7: 449/464 = 0.968). It does not give the twelve-cell band that review 1's M2 quoted
  (0.933). Add it with `members=ATT_POOL_D7`, so the run reads the number the decision was made on.
- **m3: the runner brief is stale.** `registered/runner-brief.md` gives 140,000 replicates, 6.5
  core-hours and 177-178 units per shard; the code gives 172,400, 8.0 and 218. Its "must show"
  pins dict lacks `ATT_ARM_FLOOR: 24.0`, which `PINS` now prints, so a literal runner would stop.
  Update it before `RUN` is set.
- **m4: a docstring line in `att_rule1_pass`.** It says "the run reads the same replicates of the
  same law". The run draws its own stream (`sparse-arm-support|<cell>`), so it reads the same
  number of replicates. Fixing the supported count at D7's is an approximation. That is
  immaterial: the tested bands closest to the 200 minimum hold 266 and 274 fits. Reword.

Verdict: CHANGES

## Remediation (tmle 210b5f3f)

| finding | resolution |
| --- | --- |
| M1 | `att_weight` reads only the fits labelled under the shipped rule that the mutation supports, at least `ATT_WEIGHT_MIN` = 200; development reading D7's mix6_noid ATT under 24 (3,335 of 3,600, raw coverage 0.829); power about 1.0. Witness `test_att_weight_reads_only_the_fits_it_newly_supports`. The summary prints the newly supported count, which the smoke reads. |
| m1 | Remediation table added to review 1. |
| m2 | D7's twelve-cell `[F_att, 4F_att/3)` band is reported. |
| m3 | `registered/runner-brief.md`: 172,400 replicates, 8.0 core-hours, 218 units a core shard, `ATT_ARM_FLOOR: 24.0` in the pins line. |
| m4 | Docstring reworded (same number of replicates, own seed stream). |
