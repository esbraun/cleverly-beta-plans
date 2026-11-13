# Fix-3 PR 2 implementation review

Diff reviewed: `git diff 88df19e a7b6e17` (main with PR 1 merged, to the PR 2 merge head), in a
detached worktree. Read against plan rev 6 (1.1 item 4, 1.2, 2.6, 3.1, 4, 5.5, 5.6, 6.1, 6.3),
`progress.md` and decision E1.

Counts: **1 blocker, 5 major, 9 minor, 6 nit.**

## What was checked and holds

- **The logit interval** (`influence.py:1135-1150`, `:1168-1203`). The slope is `1/(p(1-p))`, the
  reference is normal, and the range guard runs before the map. SE 0 gives `[psi, psi]`, and a
  non-finite SE gives `(nan, nan)` as before. A hand-built estimate on its bound keeps the identity
  interval. Clustered estimates are excluded (`n_clusters < n`), as are transforms, differences and
  ratios. The default null 0 gives p = 0. The `T24` spy and the duality fixtures pass.
- **The audit's rule against the package.** I rebuilt `make_estimate(...).ci` for 7,259 audit
  records with scale `range_logit`, sampled from all four studies. The package interval agrees with
  `interval_audit.logit_interval` to 2.2e-16, and no `covered_shipped` value flips.
- **Constant-cell detection in the TMLE builder** (`tmle.py:6243-6262`). The arm codes match the
  `reads` codes for 0/1, for 1/2/3 and for string levels ("lo", "mid", "hi"). I checked this by
  hand on a 3-arm fit where one arm holds all events. The ATE contrasts inherit the status, and the
  arms that are not constant keep their intervals. `cross_fit=True` carries the status through
  `_carry_cell_status`. On the composite view, unrecorded rows hold a `NaN` treatment and drop out
  of the detector, as they should.
- **Bands.** A constant-cell member refuses the band. An out-of-range member keeps the old behaviour:
  the logit band refuses it and the identity band reads its plug-in SE. The precedence and restamp
  rules match plan 1.2 (T23).
- **Withheld p-values are `nan`** under both statuses, and contrasts built in `results.py` and in
  the longitudinal `_estimates` inherit both statuses.
- **Owners.** `strata-boundary-mean` closes its pointwise cells at PR 2, as plan 5.5 and 6.2 state.
  It keeps the band cell, which moves to roadmap fix 1 (Fix-2), and `F3-normal-reference` takes the
  pointwise rows as a standing record. The Fix-5 owner text includes the agreed rewording.
- **No compatibility shims** in `src/` (but see n3). No `__setstate__`, aliases or migrations.
- **Tests run** (PYTHONPATH set to the worktree; 4 workers; thread counts 1):
  - `test_small_sample_scale`: 35 passed.
  - `test_interval_audit`, inference-status registry and reach, `test_band_scale`, contrast
    conveniences, `test_support_label`, `test_learned_rule_arms`, `test_study_provenance`:
    655 passed.
  - Red-cell ledger, roadmap layout, support dispositions and rows, documentation links and
    prose, replay-committed, `test_small_sample_reference`: 4,999 passed.

## Blocker

### B1. The built-in `rr`, `or` and `paf` targets show an interval when the arm they read is withheld

**Where:** `src/cleverly/estimators/tmle.py:6243`.

**Problem.** The constant-cell check runs only when `bounds is not None`. The ratio targets declare
no `bounded` kind, so they skip it. They also never pass through `results.inference_status`,
because `target.build` builds them directly.

**Witness.** `canonical-stratified-tmle`, seed 3, n = 500, `estimands=("ey","ate","rr","or","att")`:

| estimand | status | shown interval |
| --- | --- | --- |
| `ey[1][V=2]` | `constant_arm_cell_plugin` | withheld |
| `ate[V=2]` | `constant_arm_cell_plugin` | withheld |
| `att[V=2]` | `constant_arm_cell_plugin` | withheld |
| `rr[V=2]` | `influence_curve` | 1.069 to 1.371 |
| `or[V=2]` | `influence_curve` | 195 to 911 (estimate 422) |

The same happens on a 3-arm fit: `rr[lo vs hi]` is shown while `ey[hi]` is withheld.

**Why it blocks.** The texts promise the opposite:

- The status reasons (`_inference_status.py:681`, `:709`) say "A contrast or ratio that reads such
  an estimate takes this status too".
- So do `inference.md:75` and `:198`, `scope-and-refusals.md:140`,
  `architecture-invariants.md:234`, and the reader pages (`workflow.md:185`,
  `results-assessment.md:38`: "or for the effects that use it").

The interval that is shown is the near-certain interval built on an SE that leaves the constant
arm out. Hiding that interval is the whole point of the status.

**Fix.** In `_estimates_for`, compute `constant` for every arm-axis target that has `reads`,
whenever `data.family == "binomial"`, whether or not the target has `bounds`. Give a target
without `bounds` the constant-cell status by precedence: `bounded_status` with `bounds=None`
returns early today, so either add a separate branch or pass `constant_cell` through a helper
that ignores the range. Also propagate `out_of_range_plugin` from any withheld arm mean in `out`
whose arm the ratio reads. A ratio of a mean at 0 or 1 should inherit, as the text says.

Add a nonzero witness: the seed-3 fit with `rr` and `or` requested asserts both are withheld. Add a
mutation control in which the check is gated on `bounds` again and the test fails.

## Major

### M1. Regime, learned-rule, policy and IPSI means skip the constant-cell check

**Where:** `tmle.py:6245`.

**Problem.** The check reads only `target.parameter_axis == "arm"`. A static regime on a discrete
treatment is the arm mean under another name, but it gets no status.

**Witness.** n = 600, binary treatment, every treated row has `Y = 1`,
`interventions=[Static(1), Static(0)]`:

- `ey_regime[always 1]` = 0.9995 with shown CI (0.99944, 0.99955) and plug-in SE 2.9e-5.
- `ate_regime[...]` is shown too.
- The same data through `ey1` is withheld.

Learned rules, stochastic regimes and IPSI tilts on a discrete treatment carry the same defect in
proportion to the mass they put on the constant arm.

**Fix.** Choose one:

1. For a discrete treatment, flag a regime-axis estimate when any arm with positive regime mass
   over the rows the estimate reads is constant. The regime values are already on the context
   (`regimes.values` and `policies.design`).
2. Restrict the claim. Say in the status record, `inference.md` (Small-sample scale and the status
   table), `scope-and-refusals.md:140` and F41 that only treatment-arm targets are checked. Then
   add an explicit refusal or warning for the other axes, or record the gap under F41.

Option 1 is the one consistent with "refuse unsupported compositions explicitly". Either way, add
a `Static(1)` witness.

### M2. The audit cannot detect a bounded-mean row it was never told about

**Where:** `tests/studies/evidence/interval_audit.py:363-412` and
`tests/unit/test_interval_audit.py:45-58`.

**Problem.** `test_every_declared_bounded_mean_row_is_audited` checks only the rows each `Audit`
declares. Two gaps follow.

1. **No completeness check.** Nothing in the fast tier checks that a declaration covers every
   bounded-mean row of its study. Nothing checks that the 129 studies left out of `AUDITS` hold no
   bounded-mean row whose verdict could flip. The 133-study screen in `progress.md` is a hand
   reading, and it is not committed.
2. **A concrete omission.** `_pricing_audit` audits the truth rows only. The 11 package
   `interval_calibration/*__correctly_specified` cells of `mtp-pricing` are bounded means: levels
   of a binary outcome at about 0.6, with 2,000 to 7,200 rows each. None of them is audited.

My recomputation of those 11 cells is verdict-neutral, which is luck rather than design:

| cell | identity coverage | logit coverage |
| --- | ---: | ---: |
| `up_learned_classifier_tau5` | 0.9340 | 0.9369 |
| `up_learned_density_tau5` | 0.9610 | 0.9655 (already red on over-coverage) |
| the other nine | moves of 0.0002 to 0.0015 | |

**Fix.**

- Commit the screen as an artifact, for example `tests/canonical/interval-audit-screen.csv`. Give
  one row per registered study with the bounded-mean row and cell counts, the largest change in
  coverage, and the verdict flips.
- Add a fast test that reads it and fails when a registered study is missing from it. Have the
  test recompute the bounded-mean set from the study module's estimand and cell metadata, so a new
  study or a new cell cannot slip past.
- Add the `mtp-pricing` property cells to `_pricing_audit`, or state in the screen why they are
  left out.

### M3. The audit's rule is never checked against the package

**Where:** `tests/studies/evidence/interval_audit.py:104-130`.

**Problem.** `test_the_shipped_columns_are_recomputed_exactly` re-runs `interval_audit.shipped`,
the same function that wrote the file. If the package interval changed, for example a t reference
in PR 3 or a slope change, the audit would keep certifying a "shipped" verdict that the package no
longer ships.

**Fix.** Add a fast test that builds `make_estimate(..., scale="level", bounds=(0, 1))` with each
record's estimate and SE. Run it on a deterministic sample of records from every audit plus the
edge cases (an estimate within 1e-12 of a bound, and SE 0). Assert that `ci` matches
`logit_interval` to 1e-12, that `covered_shipped` agrees, and that `wald_test(0)` agrees with
`logit_rejects`. I ran this by hand on 7,259 records with 0 mismatches. Committing it as a test
turns the audit into a check of the package.

### M4. The scope page says longitudinal fits take the constant-arm-cell status

**Where:** `docs/technical-reference/scope-and-refusals.md:140`.

**Problem.** The row reads "an arm mean of a TMLE-family or longitudinal fit whose treatment arm
holds a single outcome value". The longitudinal `_estimates` applies only the range check
(`estimator.py:4130-4135`). Its constant-outcome status is `constant_node_plugin`, which is a
different trigger.

**Fix.** Write "an arm mean of a point-treatment TMLE-family fit". Keep the out-of-range clause for
both families. Fold this into the B1 and M1 text changes: after those fixes, the row should list
exactly the targets that are checked.

### M5. Support row `T13` still quotes the replaced identity coverage as a shipped limit

**Where:** `src/cleverly/_support_rows.py:2492-2499` and
`tests/studies/evidence/support_dispositions.py:202`, `:212`.

**Problem.** The relabel to `F3-normal-reference` keeps "coverage 0.9170". A user reading the
support limits of a stratified binary-outcome fit is told the package covers 0.917. The shipped
interval covers 0.950 on the same rows (`interval-audit.parquet`). The second limit (0.9056 to
0.9344) mixes the cells of the replaced interval in the same way. Plan 6.1 lists these limits
among the texts to update.

**Fix.** Do one of these:

- State the shipped reading, sourced from the audit: "coverage 0.950 under the shipped logit
  interval; the committed identity rows read 0.9170 (`F3-normal-reference`, a standing record)".
- Drop `F3-normal-reference` from `LIMIT_OWNERS`, since it gates nothing, and keep the
  shortfall text only where the shipped interval falls short.

## Minor

### m1. The detector's inputs and the other estimator families have no witness

**Where:** `tmle.py:6249-6255`; plan 4, T18a.

**Problem.** There is no mutation control for `weights=data.weights` or `observed=data.observed` at
the builder call. Dropping either leaves every test green. Dropping `observed` would let an
unobserved row's filled outcome break constancy and hide a refusal. T18a also asks for witnesses
on stratified DR-TMLE, the composite fit, multi-arm MAR and a discrete-level MSM. Only TMLE has
one.

**Fix.** Add two small-n fits:

- A weighted fit in which a zero-weight row of the constant arm holds the other outcome value.
- A missing-outcome fit in which an unobserved row does the same.

Each asserts the status, with a mutation that drops the argument. Add one DRTMLE and one composite
witness. The multi-arm case works (checked by hand) but has no test.

### m2. The "custom target" test never fits a custom target

**Where:** `tests/unit/test_small_sample_scale.py:630-651`.

**Problem.** The test calls `make_estimate` directly. Removing `if builtin:` at `tmle.py:6239`
leaves it green. T25 asks for a custom target built inside the TMLE loop.

**Fix.** Register a custom `Target` with `bounded=None`, fit it on the gaussian frame, and assert
that its `outcome_family is None`.

### m3. The `out_of_range_plugin` reason is wrong for differences and clustered estimates in PR 2

**Where:** `influence.py:1830` (`make_estimate` applies `bounded_status` to every estimate with
`bounds`) and `_inference_status.py:703-712`.

**Problem.** A clustered level at 0 now takes the status.
`tests/unit/test_support_label.py:443-447` shows it overriding `few_cluster_plugin`. So does a
difference at ±1. Yet their intervals in PR 2 are identity or t, which are defined there. The
reason says "The interval is formed on a scale that maps that range onto the real line", which is
false for these estimates.

**Fix.** Either apply the direct trigger only where `_range_scale()` is not `None` (and let
differences inherit it from their arms), or reword the reason to cover both cases: "the estimate
lies on or outside its range, where the logit interval is undefined and the identity interval
leaves the range". Plan 1.2 allows either.

### m4. An unclustered-looking estimate can lose its t reference

**Where:** `influence.py:1147`.

**Problem.** `_range_scale` tests only `n_clusters < n`. An estimate with `reference_df` set and
`n_clusters == n` reads normal on the logit scale and drops its t. That happens with singleton
clusters, where a stratum with fewer than 40 clusters still gets a t from `ClusterReference`.

**Fix.** Add `or self.reference_df is not None` to the exclusion, so any estimate with a t reference
keeps today's interval. Add a test with singleton clusters.

### m5. `_narrow_bands` disagrees with `band_member`

**Where:** `src/cleverly/study.py:2981`.

**Problem.** `_narrow_bands` filters on `supplies_inference`, so an out-of-range member is dropped
when a `CausalStudy` narrows a band. The engine's own identity band kept that member, and the
architecture-invariants row "a band" says it stays.

**Fix.** Use `band_member` there, or document the exception.

### m6. The stratified constant-cell scan is hand-coded and never re-run

**Where:** `interval_audit.py:293-337`.

**Problem.** The `reads` rule (`label.startswith(f"v{stratum}_") and label != ...`) and the
`package` kind set are hand-written. A bug in either changes which rows are withheld, and the fast
tier trusts the committed `trigger` column.

**Fix.** Add a fast test that redraws a few replicates without fitting: replicate 829 of the
`v2_ate__stratified` payload, and a few that are not flagged. Assert that the scan reproduces the
committed triggers. Derive the `package` kinds from the study's role metadata, not a literal set.

### m7. Two audited study pages say nothing about the audit

**Where:** `docs/technical-reference/method-evidence/mtp-pricing.md` and the composite study's
page.

**Problem.** Plan 6.1 asks every audited study page to give the shipped-interval verdicts. Only the
roadmap owner texts quote the audit for `mtp-pricing` (0.933 and 0.935) and the composite study
(0.926).

**Fix.** Add one sentence and a link to the audit file on each page.

### m8. "as Fix-5 agreed" names an internal thread on a contributor page

**Where:** `docs/roadmap.md:543`.

**Problem.** The roadmap's own numbering makes fix 3 heavy inverse weights and fix 5 study-design
faults, so "Fix-5" reads as the wrong fix.

**Fix.** Write "as the owner of fix 3 agreed", or drop the clause and keep the reason: the audit
recomputes the level rows exactly.

### m9. The pointwise joint controls changed meaning and are not declared

**Where:** `tests/studies/evidence/simultaneous.py:143-150`, `:278-292`.

**Problem.** `pointwise_scale` now reads `interval_scale`, so the
`simultaneous_coverage/*__pointwise_joint_control` reading of a bounded-mean family moves to the
logit scale. The committed control rows were written on the identity scale. They are controls,
not gated cells, but this is a moved reading that the audit neither recomputes nor declares.

**Fix.** List these controls in the screen from M2 as "not gated, moved reading", or recompute them
in the audit.

## Nit

### n1. The interval and the test disagree at a bound in float arithmetic

**Where:** `influence.py:1214-1225`. With `psi = 0.999999999999` and `se = 0.1`, `ci == (0.0, 1.0)`
contains 0, yet `wald_test(0).pvalue == 0`. **Fix:** state the float edge in the docstring, or clip
the shown interval to the open range.

### n2. The band-containment claim holds only for the logit band

**Where:** `docs/technical-reference/inference.md`, Small-sample scale, first paragraph. "The band's
slice contains the pointwise interval" is true only for `band_scale="logit"`, the default.
**Fix:** say so.

### n3. A golden-copy accommodation instead of regenerated golden copies

**Where:** `tests/unit/test_support_label.py:193`. `kept.pop("interval_scale", "identity")` works
around golden copies that lack the new key. **Fix:** regenerate the golden copies, in line with
the CLAUDE.md compatibility rule.

### n4. The Brown-Cai-DasGupta link points at "Multiple testing"

**Where:** `inference.md` (Small-sample scale) links `references.md#multiple-testing`, where the
entry sits for historical reasons. **Fix:** consider moving the entry under an intervals heading.

### n5. A `NaN` estimate takes `out_of_range_plugin`

**Where:** `influence.py:188-193` (`outside_bounds`). A `NaN` estimate gets a reason that says "lies
on or outside". **Fix:** guard with `math.isfinite`, or mention `NaN` in the reason.

### n6. "In a subgroup" undersells the trigger

**Where:** `workflow.md:184` and `results-assessment.md:37`. The trigger also fires on the whole
sample, when an arm has no events at all. **Fix:** write "in the data or in a subgroup".

## Notes (not findings)

- **`variance="policy_weighted"` (Fix-5)** is not on main. By construction the logit interval
  reads `std_error`, so it composes with any variance option. When Fix-5 lands, the `mtp-pricing`
  audit still describes the default variance (it uses the committed SEs). Whichever PR merges
  second must restate the owner text, as `progress.md` already records.
- **`learned-rule-arms` and T45** are being reworked separately. As committed, the ledger hook in
  `red_cells.red_rows` flags only cells that pass on the identity interval and fail on the logit
  one. A cell that flips the other way, red to green, stays red under its old owner. That is
  consistent with `F3-normal-reference`, but the new reporting policy should state it.

## Remediation

The fixes are on cleverly-tmle `fix3-pr2`, pushed to `claude/project-thread-ehxpx0`. They start
from `0473cca` and end at `cb534e6`.

| finding | outcome | commit |
| --- | --- | --- |
| B1 | **Fixed.** The arm check now runs on every binomial estimate that records `reads`, or is a coefficient, whether or not it has `bounds`. `bounded_status` no longer returns early when `bounds` is `None`. A ratio or `paf` that reads an arm mean outside (0, 1) inherits `out_of_range_plugin`. Witness: on seed 3, `rr[V=2]` and `or[V=2]` are withheld. A mutation that drops the check on unbounded targets brings their intervals back | `37049c9` |
| M1 | **Fixed by extending the check.** `_arms_read_by_code` derives the arms each estimate reads from the regime densities, the IPSI tilt factors, the policy ratios and moved masks, and the learned rule, all restricted to rows with positive weight that are observed. A natural course, meaning equal tilt factors or a policy that moves no row, reads no arm, because its curve is `Y - psi`. Working-model and projection coefficients read every arm when the treatment is discrete. There are witnesses for each axis, plus a mutation that removes the detector. **Learned-rule-arms fits:** the change can only add a status, and only when an arm cell is constant or a mean lies outside (0, 1). Estimates and SEs do not change. In `learned-rule-arms` the arm outcome means are 0.37 to 0.59, with at least 564 rows per arm at n = 2,000, so a constant cell has probability about 0. The committed fits cannot change | `37049c9`, `81ea598` |
| M2 | **Fixed.** `tests/canonical/interval-audit-screen.csv` holds the screen of every registered study, recomputed from its committed rows, with a disposition for each: audited, rerun (`learned-rule-arms`), declared with a reason, or neutral. Fast tests check that the screen lists every registered study, that each row recomputes, and that every flip is audited or explained | `5949d1d`, plus the merge follow-up |
| M3 | **Fixed.** A fast test builds `make_estimate(..., bounds=(0, 1))` for sampled audit records and for edge cases. It checks `ci`, the coverage and `wald_test` against `logit_interval` and `logit_rejects` | `5949d1d` |
| M4 | **Fixed.** The scope page now reads "an arm mean of a point-treatment TMLE-family fit" | `a504c9b` |
| M5 | **Fixed.** T13 states the shipped coverage first (0.950 and 0.9496), then the replaced identity reading as history | `a504c9b` |
| m1 | **Fixed.** Mutations that drop `weights` or `observed` from the detector fail. DR-TMLE and composite fits have witnesses | `37049c9` |
| m2 | **Fixed.** A custom target is registered through `cleverly.targets.register`, fitted, and shown to carry no family and no df | `37049c9` |
| m3 | **Reworded rather than restricted.** The `out_of_range_plugin` reason now says the logit is undefined at a bound, and that an identity interval of a difference or a clustered estimate would reach past the range. A clustered level at 0 stays withheld, because its identity interval would reach below 0 | `37049c9` |
| m4 | **Fixed.** `_range_scale` excludes any estimate with `reference_df`. There is a singleton-cluster t witness | `37049c9` |
| m5 | **Fixed.** `_narrow_bands` uses `band_member`. A test checks that a narrowed band keeps an out-of-range member | `37049c9` |
| m6 | **Fixed in part.** A fast test redraws replicate 829 and its neighbours without fitting and recovers the committed trigger. The package kinds stay a declared set (`STRATIFIED_PACKAGE_KINDS`), because the role metadata cannot separate the package's `both_wrong` from the hand-built `marginal_fluctuation` | `5949d1d` |
| m7 | **Fixed.** The mtp-pricing and composite DR-TMLE pages each have an audit paragraph that links the parquet | `a504c9b` |
| m8 | **Fixed.** The roadmap now reads "as the owner of fix 3 agreed" | `a504c9b` |
| m9 | **Fixed.** The screen counts each study's pointwise joint controls in a `pointwise_joint_controls` column. These controls are not gated, and their reading moved | `5949d1d` |
| n1 | **Documented, not changed.** The `ci` docstring states the float edge at a bound. Clipping would hide a real limit | `37049c9` |
| n2 | **Fixed.** The band claim is stated for the logit band only | `a504c9b` |
| n3 | **Fixed.** The golden copy carries `interval_scale`, and the accommodation is gone | `37049c9` |
| n4 | **Fixed.** A new `references.md#intervals-for-a-proportion` section holds the Brown-Cai-DasGupta reference | `a504c9b` |
| n5 | **Fixed.** `outside_bounds` is False for NaN, so a NaN estimate no longer takes `out_of_range_plugin` | `37049c9` |
| n6 | **Fixed.** The text now reads "in the data or in a subgroup" | `a504c9b` |

**Merge of main (Fix-8, #635).** The merge is `c475c89`. On a bounded mean, the remaining score
enters the logit interval and the logit test as `|r_n| f'(psi)`, by the slope that carries the SE,
as plan item 7.5 states. Every other target keeps `z SE + |r_n|`. The band already composed this
way. The composed half-width test, the reworked `TestTheSmallSampleReference`, and the rest of the
merge follow-up are in `cb534e6`:

- `test_a_bounded_mean_adds_the_margin_on_the_logit_scale` checks `ci` against
  `(z se + |r|) / (psi(1 - psi))` on the logit scale. It has a nonzero witness: the slope is at
  least 4, and both the unscaled margin and the margin added on the level scale miss by more than
  1e-9. The p-value reaches alpha at each end.
- A mutation that adds the margin unscaled on the logit scale fails.
- A clustered bounded mean keeps the level-scale margin.
- The other helpers in `test_rule_widened_interval.py` now read the logit scale on bounded means.
- The screen now models the margin. A stopping-rule study's widened property cell adds
  `|residual| * se`, and its truth rows add the half-width beyond `z se` of the committed identity
  interval. Witness cells, whose `covered` column reads a residual share, are skipped. A fast test
  checks that the margin model reproduces every committed `covered` value on both stopping
  studies, and that dropping the margin moves a group.
- The eight studies main registered are screened. `option-stopping-point` moves by at most 0.0044
  and `option-stopping-ltmle` by at most 0.0025, with no flip. The L4 `residual_necessity` pair
  reads 0.9768 widened (99% lower limit 0.9716) and 0.8701 plain (upper limit 0.8805).
  `option-patience` and `option-ratio-trim` flip only on cells that read no package interval,
  and their reasons are recorded.
- The two stopping-study pages, `point-treatment-tmle.md`, `evidence.md` and
  `architecture-invariants.md` state the composition.

**Not done.** `variance="policy_weighted"` (Fix-5) is not on main, so no composition note was
written for it.
