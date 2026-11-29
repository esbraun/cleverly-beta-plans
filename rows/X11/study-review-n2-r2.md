# X11 (n2) study design re-review: `learned-rule-ovb-limits` (r2)

Reviewed: `claude/x11-n2-study` at `274fd3b` (`/home/user/cleverly-tmle-n2s`), diff from
`640abbc`, against the first review (`study-review-n2.md`), the runner brief
(`runner-brief-n2-study.md`), `guide/studies.md` and `docs/development/method-benchmarking.md`.
Scope: are the fixes for the first review correct and complete, and do they add any defect.

**Verdict: not ready for the pilot.** The B1 clamp gate, the M1 interval, the M2 primary
sizing and the M3 necessity reading are correct. Two new defects block, though. First, the
pilot's own refusal check fails by construction on every row with no refusals. Second, the
accounting of withheld rows turns S5, and through it the whole necessity family, red as soon as
any one property fit anywhere records a failure.

Counts: **2 blocker, 2 major, 5 minor, 5 nit.**

The design test passes at `274fd3b` (46 passed, 7 pilot checks skipped, `-n 2`, 38 s). Ruff
check and format are clean. Probe scripts are in
`/tmp/claude-0/-home-user/29cbd1d7-040c-5eb2-854c-e5b7734d535d/scratchpad/r2/`:

- `acct_probe.py`: the shared accounting on the smoke rows, with S5 `z0` withheld on 6% of draws
  and one synthetic S1 failure record.
- `pilot_check.py`: the seven pilot checks on an idealized pilot table.

The fold t-ratio figures come from the builder's `tprobe_s5.json` (300 S5 draws) and
`tprobe1.json` (12 draws per cell), both in the same scratchpad. Nothing declared was drawn.

## Answers to the questions asked

1. **Coverage conditional on being reported.** It is a valid basis for the claim the registry
   comment makes ("licenses the limits where the package reports them",
   `learned_rule_ovb_limits.py:155`). The run measures P(cover | reported) directly at the
   study's law, so the selection on the fold t-ratio is inside the measurement, not assumed
   away. Truncating at t ≤ 2 removes the draws with the smallest ν̂_v, so it most likely makes
   the reported limits conservative rather than liberal. The measurement has two limits. The
   pooled band can hide a failure just past the cutoff. And the licence reaches laws where the
   refusal share differs. Only the t-ratio bins speak to either, and no reading of them is
   declared (M1).

   **S5 gated by the property phase alone** is acceptable under the repository rules. The grid
   reads property cells (`method-benchmarking.md:768-770`), and the guide's "size primaries at
   1,000 or more" governs primaries that exist. Every primary leg is weaker than its property
   counterpart at the same 4,000 draws: SE band [0.80, 1.20] against [0.93, 1.07], coverage
   floor 0.90 against the band [0.92, 0.98], and the same bias rule. The registering change must
   word S5's sentence without a primary count (m4).
2. **The bins** (2,3], (3,4] and above 4. At the probe rates they are well populated for S5
   `z0` only: (2,3] 22.7%, (3,4] 45.3%, above 4 26.7% of draws, so about 900, 1,800 and 1,070
   of 4,000. S5 `z1` puts about 50 draws in (2,3] and 200 in (3,4]. Every other gated row has a
   smallest t-ratio of 4.5 (S6 natural course) to 18 (S4 marginal) in 12 draws, so its first two
   bins are empty. The reading is not defined: no verdict reads it, and `RED_CELL_READINGS` has
   no entry for it (M1).
3. **The builder's two flagged risks** are both real. The withheld-row accounting is a blocker
   (B2). The missing refusal clause in `PROPERTY_RULES` will break the all-study property
   differential at registration (M2). Fix both before the run.
4. **m2 (level 0.95)** is not needed before the run (m3).
5. **The other fixes.**
   - M2: correct. The primary phase runs 4,000 draws, counted over 22 primary rows in the
     product.
   - M3: correct in substance, with a noise caveat (m2).
   - B1: the clamp reading and its mutation test are correct.
   - M1: the interval through `bound_limits`, with the own side clamped, is correct.
   - Seeds: tested and fine.
   - Brief: it needs refreshing (m5).

## Blockers

### B1. The pilot's refusal check fails on every row that refuses nothing, and the family product with it

- Where: `tests/unit/test_learned_rule_ovb_limits_design.py:868-893` (`refusal_pass` and
  `test_no_gated_row_refuses_its_limits_beyond_its_bound`), and `:800`
  (`product *= refusal_pass(row)` in
  `test_the_gated_family_reaches_the_target_at_the_pilots_spreads`).
- What: `refusal_pass` takes the refusal rate at the upper 90% Clopper-Pearson bound of the
  pilot. Zero refusals in 400 draws give 1 − 0.1^(1/400) = 0.00574. At R = 4,000 the gate passes
  only when at most 24 draws refuse, so that its 99% upper bound is below 0.01. A rate of
  0.00574 gives that with probability 0.638, against the check's required 0.99. All 22 gated
  rows outside S5 therefore fail the per-row check, and the family product picks up a factor of
  0.638^22 ≈ 5e-5.
- Measured: `pilot_check.py` builds an idealized pilot table: SE ratio 1, c = 0.72 (upper
  0.75), bias 0.02, zero refusals off S5, and 22/400 on S5 `z0`. On that table
  `test_no_gated_row_refuses_its_limits_beyond_its_bound` fails, listing every S1 to S4, S6 and
  S7 row at 0.638, and `test_the_gated_family_reaches_the_target_at_the_pilots_spreads` fails.
  The other five pilot checks pass.
- S5 is fragile too. The check passes only when the pilot reads at most 23 of 400 refusals
  (5.75%). At the probe rate of 5.3% (16 of 300) the pilot check fails with probability about
  0.36, and about 0.53 at 6%. The run's gate itself is safe at 5.3%: it passes with probability
  above 0.99999 at a true rate of 0.07, and 0.965 at 0.08.
- Failure scenario: the runner commits the pilot and reports two failing design tests. Stage 2
  cannot start until the X11 thread changes the sizing rule after seeing the pilot.
- Fix (changes the declaration). Size the gate and its check together, before the pilot:
  - Off S5: 400 pilot draws cannot certify a rate below about 0.006. Either raise the bound to
    0.015 (the check then gives 0.9996 at zero refusals, and the gate's threshold becomes 40 of
    4,000), or evaluate `refusal_pass` at the pilot's point rate pooled with the probe draws,
    and say so in the docstring.
  - S5: either raise the bound to 0.12 (the pilot check then passes up to 30 of 400 refusals),
    or read the pilot rate pooled with the 300 frozen-code probe draws.
  - Add a unit case for `refusal_pass` at zero refusals and at the S5 probe rate, so the fast
    tier pins the arithmetic.

### B2. Withheld rows are counted as lost replicates, so one recorded property failure anywhere turns S5 and the whole necessity family red

- Where: `tests/studies/learned_rule_ovb_limits_properties.py:354-368` (`reported_rows` adds the
  withheld count to `failed_replicates`), `:610-612` (no `SUMMARY_ROWS`). Driver:
  `tests/canonical/regenerate.py:2168-2182`. Accounting:
  `tests/studies/evidence/property_failures.py:3050-3085` and the bound leg at `:2658-2668`. The
  necessity rule's group is `family` (`property_verdicts.py:3086`). The design test that encodes
  the approach is `test_learned_rule_ovb_limits_design.py:1036-1058`.
- What: `summarize_properties` publishes each cell's `failed_replicates` as recorded failures
  plus withheld rows. With no failure record, `property_accounting` returns early, and the
  verdicts are as declared. With one record, from any cell, it walks every scored summary row
  with `ctx.k(row) > 0`, and `ctx.k` reads that inflated column. Every S5 `z0` row then has
  k ≈ 240 of 4,000 against `allowed(0.01, 4000) = 40`, so its bound leg reads
  `bound exceeded` and `correct_properties` sets it red.
  - The S5 `level_mask` pairs are in `rule_bound_necessity`, which is grouped by family. Their
    red sets `property_passed` false on every necessity row. Every gated cell's registry row
    needs that family (`LIMIT_ROWS`, `learned_rule_ovb_limits.py:149-156`), so all seven are
    withheld.
  - The clause candidates also read the raw rows, NaN-SE withheld rows included, because the
    module declares no `SUMMARY_ROWS`. So even a correctly counted k would not reproduce the
    complete case (F18).
- Measured: `acct_probe.py` uses the smoke's `property-harness-check.csv.gz`, replicated to 200
  draws, with S5 `z0` withheld on 12 draws and one synthetic `DataError` record on S1 replicate
  150. The accounting gives every S5 `z0` calibration and `level_mask` row
  `failed = 12, allowed = 2` (60 for the necessity rows read together), `bound exceeded`, and
  `correct_properties` sets the `level_mask` control rows from passed to failed. Without the
  record, the accounting is empty.
- Reachability: the failure bound of 0.01 exists to tolerate such failures. Any recordable error
  in about 42,000 property fits triggers this, including the study's own `LimitRefused` from
  `control_centers` (m1). The brief forbids a rerun, so a run that meets one failure cannot be
  read as declared.
- Fix (changes the declaration). Keep refusals out of the failure accounting:
  - Have `reported_rows` lower each cell's `requested_replicates` by its withheld count instead
    of raising `failed_replicates`. Check that `require_accounted` accepts this; the withheld
    ids are absent, so the id check may need the withheld ids passed through. Otherwise carry
    the withheld count in its own column and keep `failed_replicates` for recorded failures.
  - Declare `SUMMARY_ROWS = reported_rows`, so the clause candidates read the same rows as the
    summary.
  - Replace `test_a_withheld_row_is_accounted_as_not_reported` with an end-to-end test of
    `property_accounting` and `correct_properties` on rows with S5 withheld and one synthetic
    record elsewhere. Require that the S5 rows' bound leg reads only the recorded losses, and
    that no `rule_bound_necessity` row turns red.
  - Then the published `failed_replicates` no longer counts refusals as failures on the page.

## Major

### M1. The conditional coverage by fold t-ratio is the only evidence near the refusal cutoff, and it has no declared reading

- Where: `learned_rule_ovb_limits_properties.py:175-178` (`T_BINS`) and `:550-566`
  (`conditional_coverage`, "No verdict reads it"). `RED_CELL_READINGS`
  (`learned_rule_ovb_limits.py:170-217`) has no entry. The page row is at
  `learned-rule-ovb-limits.md:106`.
- What: the gated coverage band pools all reported draws. Suppose S5 `z0` covers 0.90 in (2,3],
  which holds about 23% of its reported draws, and 0.95 elsewhere. The pooled coverage is then
  about 0.939, and its 99% Clopper-Pearson interval at about 3,780 draws, [0.929, 0.949], sits
  inside [0.92, 0.98]. The row passes, and the registry licenses limits at t just above 2 at
  every law in scope, including laws where far more draws sit near the cutoff.
  - The bins are the only reader of this. They publish two-sided `covered` only, with no
    interval and no one-sided reading, while the claim is per one-sided limit. They fill
    usefully only on S5 `z0` (about 900 / 1,800 / 1,070 draws), and thinly on S5 `z1` (about
    50 / 200).
  - Left undeclared, a low bin would be read after the run, a forking path the guide's
    red-cell rule exists to prevent.
- Failure scenario: (2,3] reads 0.90 with 900 draws (99% upper about 0.925). The S5 row is
  registered, and the page either narrates the low bin ad hoc or omits it.
- Fix (changes the declaration):
  - Publish each bin's draws, two-sided coverage with its 99% Clopper-Pearson interval, and the
    one-sided coverage of the reported limit (`limit_covers`).
  - Declare a reading in `RED_CELL_READINGS` and on the page. For example: on a gated row whose
    (2,3] bin holds at least 300 draws, a 99% interval for its two-sided coverage below 0.92, or
    a one-sided upper bound below 0.975 − 0.02, withholds the cell's registry row as a defect
    suspect in the cutoff (`FOLD_T_MIN`), diagnosed before any rerun. Or declare it a gating
    conjunct of S5's positives.
  - State on the page that S5's coverage is coverage among the fits that report limits, and
    give the refused share beside it.

### M2. The refusal gate is not a declared clause, and the withheld flag is a numeric column, so the all-study property differential cannot agree at registration

- Where: `PROPERTY_RULES` (`learned_rule_ovb_limits_properties.py:603-612`) holds the shared
  calibration rule plus the bias clause, and nothing for `refusal_verdicts` (`:524-547`).
  `reported_rows` keys on `withheld == 1` (`:361`). The differential is
  `tests/canonical/property_differential.py:122-131`, whose subjects are every registered study
  with committed `property-replicates.parquet`; its extra-column kinds are at
  `property_failures.py:3314-3319` and `:3764-3803`.
- What: once the study registers, the differential summarizes perturbed rows with
  `summarize_properties` and requires `PROPERTY_RULES` to give the same `passed`.
  `extra_perturbations` scales, shifts and floors every numeric column outside
  `REPLICATE_COLUMNS`, `withheld` included (scale ×4, shift +4).
  - Withheld values of 4 or 5 no longer equal 1. So refused rows, with their NaN standard
    errors, enter the "reported" rows: the summary either raises or moves.
  - Wherever the refusal gate alone flips a positive, the rule, which has no refusal clause,
    disagrees. The same holds on the committed rows if the real run reads a refusal rate over
    its bound.
- Failure scenario: the registering change fails the fast tier. It then needs a post-run edit
  of the declared verdict code, which the manifest records as a different module from the one
  that ran.
- Fix (no change to any declared number): key withheld rows on the `refusal` text column, or on
  `withheld.astype(int) != 0` together with a NaN `std_error`. Add the refusal gate as a
  declared clause, a proportion clause on the withheld share against `REFUSAL_BOUNDS` and
  applied to the gated positives, or declare the case in the differential's `REASONS`. Run
  `property_differential` on a synthetic subject of this module before the run.

## Minor

### m1. A control that borrows a refused parameter's scale loses the whole draw as a recorded failure

`_learned_rule_ovb_limits_law.py:1214-1219` raises `LimitRefused` when `stratum_share` (S4) or
`difference_*` (S6) reads the value's `nu_limit`, and that value refused while the parameter
itself did not. In the property phase that is a recorded failure of every cell of the draw, not
a withheld pair. With B2 unfixed it triggers B2. In the pilot it raises out of `Pool.map` and
stops the block (`learned_rule_ovb_limits_pilot.py`, `_one`). The rate is near zero at these
laws: the S4 marginal and the S6 value show t-ratios of 12 to 18. Fix: withhold the pairs of
that control (both arms) and keep the parameter's calibration rows, or document that the draw
is a recorded failure and list it in the brief.

### m2. The necessity-positive power check reads the pilot bias as if it were exact

`test_each_necessity_positive_is_equivalent_with_power_at_its_pilot_bias`
(`test_learned_rule_ovb_limits_design.py:859-865`) and `_pilot_necessity_family` (`:836-846`)
plug in |b̂|. Power of at least 0.99 at R = 4,000 needs |b| below about 0.17, while the pilot's
b̂ has an SD near 0.05. The calibration rows guard this (`bias < 0.25 − Z/√draws`, `:821-829`);
the necessity positives do not. Fix: evaluate at |b̂| + 1.28/√draws, as m1 of the first review
did for c.

### m3. Level 0.95 (first review m2) is not needed before the run, but the page should say which level was read

The clamp and the logit compression bind more often at z = 1.645, but the clamp only moves
limits outward, and the gate's level 0.975 is the consistent two-sided reading. A diagnostic
at 0.95 would cost a third `bounds_at` per parameter. Fix: one sentence on the page that every
verdict was read at `level=0.975`, and that a licence at the default 0.95 rests on the same
centre, SE and interval rule. Add the diagnostic only if the registry sentence will name a
level.

### m4. S5's registry sentence must not cite a primary phase

The precedent's sentence (`_interpretation.py:1412-1417`) cites its primary replications. S5
has none. The page says so (`learned-rule-ovb-limits.md:71-72`), but nothing ties the future
sentence to it. Fix: note in `LIMIT_ROWS`'s comment and in the plan that S5's sentence names
the property phase, its refusal rate and its conditional reading (M1).

### m5. The runner brief needs refreshing after the fixes

- Stage 1 names `274fd3b` (`runner-brief-n2-study.md:28`) and the smoke on it (`:42-43`). Both
  move with B1, B2, M1 and M2. Re-smoke with `--property-harness-check` on the new head.
- Stage 2's commit list (`:110-113`) omits the primary phase's `failure-accounting.csv`, which
  a primary `LimitRefused` writes (`tests/studies/evidence/failures.py:65`). Add it, or say
  "every file the run wrote, including".
- Stage 1 tells the runner what to report when a pilot test fails, but not that the two
  refusal checks may fail by design until B1 is fixed. After B1, no change is needed.

## Nit

- **n1.** `learned_rule_ovb_limits.py:34-37`: the module docstring still says the primary phase
  is "sized at the guide's floor of 1,000 as a multiple of 400". It is 4,000, and S5 has none.
- **n2.** `test_learned_rule_ovb_limits_design.py:611`: "the primary phase's 26 performance
  tests". The code counts `len(PRIMARY_ROWS)`, which is 22.
- **n3.** `_learned_rule_ovb_limits_law.py:139-142` and `learned-rule-ovb-limits.md:65-70`:
  "18 of 300" is the count of draws with any S5 refusal. `z0` refused on 16 (5.3%) and `z1` on
  2 (0.7%) of the 300 in `tprobe_s5.json`. "Every other gated cell refused none" is right, but
  S5 `z1` also refuses, and the page should say so.
- **n4.** S5's rows read about 3,780 reported draws, not 4,000. The family product sizes them at
  `PROPERTY_REPLICATES` (row pass 0.9990 against 0.9981 at c = 0.756). Size them at
  R·(1 − refusal rate).
- **n5.** `runner-brief-n2-study.md:49`: the keepalive asks for "the log tail". The guide asks
  for one short status line per check.

## Fixes confirmed correct

- **B1 (clamp).** `end_reading` (`_learned_rule_ovb_limits_law.py:986-1060`) rebuilds the
  clamp on the end's own side from the package's scales (`_end_scales`). It checks
  `limit_clamped` against the rebuilt read, with a tie tolerance, and reproduces the reported
  limit to 1e-10. The mutation test (`test_the_gate_rebuilds_the_clamp_and_records_it`)
  covers a binding clamp, a missing flag, a spurious flag and the unclamped read. `clamped`
  reaches the primary harness, the property rows and `clamp_rate`, and the clamp's reading
  (diagnose above 0.01) is declared.
- **M1 (interval).** Each positive's and each inflated control's interval is
  `bound_limits(..., sided="one")` about the end's centre, with the own side clamped. The pilot
  draw checks that the own side equals the reported limit on every cell. The primary rows carry
  the same interval.
- **M2 (primary sizing).** 4,000 draws on the 22 primary rows, whose bias, coverage-floor and
  sanity-band legs are modelled in `primary_pass` as `performance._cell` reads them. They are in
  the declared family product (`:608-640`). At bias 0.15 the primary family passes with more
  than 0.997.
- **M3 (necessity positive).** The pilot bias enters `_necessity_power`, a power check of at
  least 0.99 exists, and the n = 8,000 second-order reading is declared in code and on the
  page. Noise caveat: m2.
- **B2 parts that are right.** Refusals are read from `limit_refusal` at both strengths, and
  must agree across strengths. A refused parameter keeps its truth and is withheld on every
  row, and both arms of a pair together. The primary phase records `LimitRefused` as a
  `DataError`. The pilot records refusal keys and t-ratios. The harness reads t-ratios by
  wrapping `ov.fold_norm_precision`, which `omitted_variable.py:2362` calls through the module
  global, so the wrap sees the package's own numbers. The pilot draw asserts t > 2 on every
  cross-fitted reading.
- **m1, m3, m5, n1, n2, n4 of the first review** are addressed as described. The seed root
  `20891284` passes every disjointness test, including the newly tested claim of n2.
