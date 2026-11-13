# Fix-3 PR 1: implementation review and held-out design re-review

Diff `1702164...8a94b61` (branch `claude/project-thread-ehxpx0`), plan rev 4 section 7 item 5,
progress D1-D16. Reviewed 2026-11-13. No estimator was fitted on H1, H2 or H3: every law number
below is an exact sum over the law's support, and the fits used L1 frames.

- **Part 1 verdict: merge after fixes.** No blocker. The two majors that touch the study (M1, M3)
  are study code and tests. M2 needs a decision on what the primary measures.
- **Part 2 verdict: amend, then declare.** The law modules implement 5.2.2 exactly. Before the
  declaration commit: fix M1, add M3's test, settle M2, and clarify m5 in `regenerate.py`.

Counts: blocker 0, major 3, minor 6, nit 3.

## Verified, no finding

- **Shipped interval unchanged.** Base `src` and `tests` were extracted with `git archive` into
  scratch, and the same seeds were fitted under both trees: L1 stratified TMLE
  (`canonical_stratified_tmle.fit_cleverly`), the identity MSM (`canonical_stratified_msm_identity`)
  and the `student` diagnosis fit. On 36 estimates, `psi`, `std_error`, `ci` and `pvalue` agree
  bit for bit. `test_the_df_never_sets_a_status_and_the_ci_does_not_read_it` pins it.
- **Formulas.** `satterthwaite_df` = `2 S^2 / sum (u^2 - mean u^2)^2` = `2K/(1-K/m)`, worked out
  from `sum (u^2-ubar)^2 = Q - S^2/m`. Centred within `rows`, and `inf` when the spread is 0.
  `kish_count` has no floor and gives `inf` for a zero curve. The old helper in `simultaneous.py`
  equals the new default (centred over all rows, flattened).
- **Estimate fields.** `small_sample_df` is `init=False, compare=False, repr=False`, set in
  `__post_init__` (so `replace` recomputes it) from the rows where the curve is non-zero, with
  centring by `covariance_rule`. It is `None` when clustered or when the variance is not positive
  and finite. `effective_df` is `reference_df` on a clustered estimate, `max(nu, 5)` only when the
  family is `"gaussian"`, and `None` otherwise. `ci` does not read it (D2). `interval_scale`
  matches `_wald_interval` (transform, then `log` for a ratio, else identity).
- **delta.py.** `inf` is the normal; `reference_quantile` refuses NaN and df < 1, so `wald_ci`
  inherits the refusal. For `wald_statistic`, see m1.
- **Structural refactor.** At `count == 1` the covariance passed in is `influence_covariance` of
  the same units, so the scale cancels and the old value is `satterthwaite_df` of each unit
  column, clustered too. T11 compares against the old body at 1e-12 over 12 cases.
- **Realistic traces.** `h1_fit` on an L1 `(W, A, Y)` frame: `ey[1]` is level with bounds
  (0, 1), `ate` is a difference with bounds (-1, 1), the rule's interval is range-logit, and the
  limits are close to the shipped ones. `h2_fit` on an L1 frame with a gamma-scaled continuous
  outcome (not H2): bounds `None`, df 79.1 and 197.9, and an identity t interval slightly wider
  than the shipped one.
- **D3 / B-1.** On an L1 frame with cell (A=1, W=0, V=2) removed, `h2_fit` raises
  `DataError("empty_design_cell: ...")`, and `cleverly.validation._failures.recordable` returns
  True, so the harness records a failed fit. Expected rows in the stratum 0 and 1 cells are
  at least 72, so stratum 2 is the only one that empties.
- **(b) D13 accounting.** The `coverage lower leg` clause's candidates are
  `clopper_pearson(hits + j, survivors + k)` for j = 0..k. `property_failures` sets `passed = False`
  when any candidate fails, so the verdict's lower leg is the worst case, which is the plan's
  lower leg over all R. The upper-leg clause has one candidate, `shown_ci_upper`, so it reads
  shown fits only. The paired gain adds lost fits to `c`, which is conservative (the plan is
  silent). This is sound for the verdict, but `falsifiers()` bypasses it (M1).
- **(c) D3** matches B-1 for the verdict: a miss in the lower leg through the accounting, absent
  from the upper leg, and the family product sized at 0.0016. The expectation is not computed in
  code (m4).
- **(d) rare_ate.** The plan is right. At perfect calibration, `two_leg_pass(0.95, withheld=0.0157)`
  = 0.4933 (0.5016 at the exact 0.01558). The 0.8440 in `rev3/rev4_sizing.out` is at coverage
  0.9556, the exploratory reading. Progress "plan discrepancies" is therefore wrong (m6). It does
  not change the cell, which stays reported.
- **(e) Registration.** The score-assessment precedent holds: declared at `3c00484` with no
  registry entry, registered at `41afebd` after its run. `test_study_provenance` parametrizes
  over `registered()` only. The `STUDY.modules` list equals the transitive walk
  (`_required_from`): nothing is missing or extra.
- **Tests and mutations.** 101 passed (reference, design, structural), plus 42 (simultaneous
  cells, cache keys, sparse influence). The `influence.py` and `delta.py` doctests pass. Ruff
  check and format are clean. Three mutations were made, each restored and its sha256
  verified, and `git status` was clean afterwards:
  - dropping the cap in `effective_df` fails `test_the_t_is_opt_in_by_family`;
  - `!= "gaussian"` changed to `== "binomial"` (the t applied to a missing family) fails the same
    test;
  - `_covers` counting withheld fits as shown fails `test_rule_vectors_read_the_rows`.
  T3 and T5 carry their own mutation tests.
- **Docstrings.** Each parameter is written `name : type`. `effective_df` and `interval_scale`
  appear under Attributes with no description, and `small_sample_df` (an `init=False` field) has
  a description there. The numbers in the examples match (6.0, 1.7143, 2.1052).
- **Project rules.** No migration or compatibility code. `_cache_token` now carries the two new
  fields, and cache keys are not compatibility code. Python 3.11+ only (`zip(strict=)`,
  `removeprefix`).
- **Outside the plan.** Nothing. D1 (a separate `small_sample_columns` instead of editing
  `replicate_row`) is a justified departure. T16 tests that function.

### Part 2: held-out laws against 5.2.2 (exact, no fit)

- **H1.** I recomputed it with my own enumeration of the influence-curve atoms rather than the
  module's `kappa_pt`. Truths are `ey[1]` 0.891320, `ate` 0.452176, `ey[0]` 0.439144. `nu_pop`
  is 19.8 and 24.2, and the distances to the nearer bound are 3.05 and 14.67 SE. P(A=1) =
  0.0423, min g = 0.0323, above the default `g_bounds` of 0.0147 (`utils/bounds.py:149`).
  Constant cell in arm 1: 1.92e-4. Sampler and fit (default `g_bounds`, logistic on `(A, W)` and
  on `W`, plain in-sample TMLE) are as declared.
- **H2.** Truths recomputed independently: 3.651050, 1.595838, 2.055211. `nu_pop` is 14.9, 24.4
  and 13.5. The smallest cell holds 6.45 rows on average, and P(any stratum-2 cell empty) =
  0.001558. W given V is sampled by inverse CDF over `P_W_GIVEN_V`, and G by
  `gamma(1.5, scale=theta)`, so `E[Y | A, W, V] = 1.5 pi theta`. `CellMeans` refuses an empty
  cell, including one emptied by zero weights. The model, family and fit match 5.2.2.
- **H3.** Truths: (intercept) 0.6, `a` 0.9, `W` -0.4, exactly Q's stratum-2 coefficients. `nu_pop`
  is 11.7, 33.6 and 8.6. Probabilities are built on L1's support, and the fit is `fit_msm`.
  `DECLARED_WITHHELD` uses 0 against the exact 1.1e-8, which is negligible.
- **Seeds.** 37,000 draws (every group's replicates plus the 1,000 primaries) give 37,000
  distinct seeds. None coincides with any seed actually used by the exploratory scripts
  (770000+, 777000+, 880000+, 990000+, each run R ≤ a few thousand). The primary seeds of all
  seven owner studies (5,000 per scenario) do not overlap. H1, H2 and H3 draw from separate
  label streams (`stream_seed(STUDY, "property_sample", label, r)`, entropy 2026111202), apart
  from each other and from the diagnosis groups.
- **What the driver reads.** Every 5.2.1 and 5.2.2 cell is in `GROUPS` at its declared n and R.
  The four controls per coverage cell are the right candidates for each falsifier
  (`capped_t_binary_control` = identity with the capped t, `logit_t_control` = range-logit with
  the capped t, `kish_control` = identity with `max(K, 5)`), and all four falsifiers of 5.3 are
  in `FALSIFIERS`. The witness reads the constant-cell fits of `boundary_mean_n500_ey1`. The two
  paired gains are present, and `non_h1` is one-sided with its control below 0.90. Gaps: M1, m3
  and m4.
- **Red-cell reading.** `regenerate.py` copies plan 5.4 clause by clause and adds B-1's H2
  handling, so it is the plan's reading. Ambiguity: m5.
- **Design numbers.** The design test recomputes `heldout_design.out` part 2, both sizing files,
  the family product 0.9523 and the no-red chance 0.9061. That chance leaves out the primary's
  red row (M2).

## Findings

### M1 (major): the falsifier table reads the complete-case lower leg, not the declared one

`tests/studies/small_sample_wald_properties.py:499-516` (`_lower_fails`, `_both_pass`), called
from `generate_property_artifacts` as `falsifiers(summarize_properties(rows))`, before any
accounting. `coverage_ci_lower` is the shared interval over the rows present. A failed fit
(H2's empty design cell, about 3 expected) has no row, so it drops out instead of counting as a
miss. Plan 5.1 and B-1 put failed fits in the lower leg as misses over all R. The verdict is
right only because the accounting turns it to worst case, and the falsifier never sees that.

**Failing state.** `ho_hurdle_ey1` with 3 failed fits and 1,870 covers among the 1,997 rows
present. `falsifiers()` reads a 99% lower end of 0.92102 over 1,997 and sets
`leg_failed = False`. The declared lower leg is 0.91949 over 2,000, a fail, and the accounted
verdict is red. So if `kish_control` passes, the df falsifier should fire and does not: PR 2
would ship the moment df for continuous targets, and the red would be read as a defect suspect
instead of a falsification.

**Siblings.**
- `_both_pass` reads the controls the same way. The controls are diagnostic, so the accounting
  never corrects them, and their "passes both" is read complete-case on the same fits.
- The leverage rows' `legs` (`summarize_properties`, `cell.startswith("leverage_")`) are also
  complete-case, and nothing corrects them either.

**Smallest fix.** Read `lower_leg_ci_lower` (already published, computed over
`requested_replicates`) in `_lower_fails` and `_both_pass`, and in the leverage `legs`. Add a
synthetic-rows test with one missing replicate (see M3).

### M2 (major): the primary publishes the shipped interval as this study's verdict, and it will almost surely be red

`tests/studies/small_sample_wald.py:666-702` and `STUDY.implementation =
"cleverly-small-sample-wald"` (`:596`). The primary rows' shared columns hold the shipped
identity-normal interval of `ey[1][V=2]` on the `strata-boundary-mean` law (D4). Its coverage is
0.9247 (plan 2.8). At R = 1,000 the 99% lower end clears 0.92 only with 942 or more covers, a 1.9%
chance, so the primary truth row is red with probability about 0.98.

`red_cells.py` reads truth rows of `performance-tests.csv`, so registration will need an
`OWNERS` entry that plan 5.5 and 6.1 do not list. The row is also labelled as the rule's
implementation while measuring the interval the rule replaces. The designed chance of a red row
(0.09, plan 5.4) does not count it.

(a) For the rule itself, D4 is sound. The registered verdict reads the rule through the gated
`boundary_mean` property cell (same law, n and estimand, R = 2,000), and `primary-rule.csv` is
a record that no verdict reads, as its docstring says. The defect is what the primary publishes,
not where the rule lives.

**Smallest fix** (pick one before declaration):
- (i) Put the rule's interval in the primary's shared columns: `std_error` = plug-in, `ci_*` =
  `rule_lower/upper`, and `covered` = shown and covering. Move the shipped interval to
  `primary-shipped.csv`.
- (ii) Keep the baseline, and declare in `regenerate.py` and the plan that the primary
  `ey[1][V=2]` row is the shipped interval's expected red, owned by `F3-normal-reference`
  (5.5). Add it to 5.4's designed-red statement, and use an implementation label that does not
  name the rule.

### M3 (major): no fast test covers the study's verdict, falsifier, witness or accounting code

There is no test of `summarize_properties`, `cell_readings`, `witness_row`, `falsifiers`,
`gain_lower` in the summary, or `PROPERTY_RULES` (searched across `tests/unit`). The design test
covers sizing, `rule_interval`, `rule_vectors`, `_covers` and the triggers. The 2-replicate
smoke shows this code runs, not that it decides correctly. A swapped leg in `FALSIFIERS`, `fired
= failed or passed`, a witness ceiling read as `<=`, or an upper leg read over all R would all
go unnoticed. Check 3 and the guide ("Declared smoke and exactness gates must be read by code")
need the reading itself to be tested.

**Smallest fix.** Add one test in `test_small_sample_wald_design.py` that builds synthetic rows
for one held-out cell, its controls and the n = 500 witness source, with known counts. Assert:

- both legs pass and fail at counts placed either side of the margins;
- the upper leg is shown-only, with withheld rows excluded;
- each falsifier fires exactly when the leg fails and the control passes, including M1's
  missing-replicate case;
- the paired gain passes at b = 8, c = 0 and fails at 7;
- the witness reads `upper < 0.50`.

Add one mutation control on `FALSIFIERS`.

### m1 (minor): `wald_statistic` and `one_sided_quantile` accept NaN and df < 1

`src/cleverly/inference/delta.py:274` and `:375`. Check 2 and plan 1.1 item 6 say NaN and
df < 1 are refused. `reference_quantile`, and through it `wald_ci`, refuse them.
`wald_statistic`, `two_sided_pvalue` and `one_sided_quantile` return NaN silently, so the
interval and the test disagree on the same df. For df < 1 this predates the PR, but float df
makes NaN reachable. Nothing reaches these functions with NaN in PR 1, and PR 2's
`_plugin_wald_test` will. **Fix:** one `_check_df(df)` used by all four.

### m2 (minor): the auxiliary readings on control rows describe the rule's interval

`small_sample_wald_properties.py:362, 375`. `cell_readings` computes `lower/upper_miss_rate`,
`coverage_80/90/99` and the gain (`rule = covered`) from `rule_vectors`. On a control row,
`covered` is the control's coverage, but the miss rates and the other levels belong to the
rule's interval. So the reported columns of one row mix two intervals. **Fix:** compute these
from the control's candidate on control rows, or leave them NaN there.

### m3 (minor): two leverage readings missing

- Plan 5.2.1 asks for "the paired difference of the two arms' SE ratios". No column computes it,
  although the two fits share draws.
- Plan B-2 says a leverage cell whose SE-ratio interval excludes 1 "is a red row ... proposed
  for an owner". With role `diagnostic`, the red-cell ledger never lists it ("a diagnostic row
  states no verdict"). The smoke's 0.940 makes such a red likely.

**Fix:** add the paired ratio difference with a bootstrap interval on the shared draws. State in
`regenerate.py` that a red leverage `passed` is filed through the coordinator by the row
thread, since the ledger will not force it.

### m4 (minor): H2's failed-fit count is not set against its expectation in code

`regenerate.py:35` gives 3.1 in prose only. Plan B-1: "the count is reported against its exact
expectation". **Fix:** an `expected_failed` summary column, `h2_empty_cell(n) * R` for the H2
cells, beside `failed_replicates`.

### m5 (minor): the declared reading says "SE-ratio interval lies below 0.95"

`regenerate.py:23` copies plan 5.4. An SE ratio is judged against 1 (band [0.93, 1.07]).
"Below 0.95" is either a typo for "below 1" or a stricter rule than the guide's. The guide's
finite-sample route (SE-ratio interval contains 1, coverage consistent with 0.95, no defect,
then `reporting` with an owner) is not stated either. A red that meets it has no declared
destination. **Fix:** before declaration, say "lies entirely below 1" (or confirm 0.95 on
purpose), and add the guide's route or say it is excluded.

### m6 (minor): the progress note "corrects" a right plan number

`progress.md` (plan discrepancies) says plan 5.4's `rare_ate` 0.49 should read 0.84. It should
not: 0.49 is at perfect calibration (0.4933), and 0.8440 is at the exploratory 0.9556. **Fix:**
drop the note, and pin `two_leg_pass(0.95, withheld=0.0157) == 0.4933` in
`test_reported_and_rejected_designs` beside the 0.8440 line, with each labelled.

### Nits

- n1. `small_sample_wald.py:557`: `kish` is always centred, while `nu` and `curve_kurtosis`
  follow `covariance_rule`. On a `second_moment` estimate, `kish_control` and the capped t then
  read differently centred terms. Pass `centered=estimate.covariance_rule == "centered"`.
- n2. `delta.py`: `if df is None or _normal_reference(df)` is redundant.
- n3. `rule_columns` trusts `Group.family`. A gaussian group whose estimate carried bounds would
  silently get the range-logit interval. A one-line assert (`bounds is None` iff
  `family == "gaussian"` for level and difference targets) would catch a misdeclared group at
  smoke.

## Remediation confirmation (2026-11-13, commits `ea45469`, `081d945`)

- **Part 1 verdict: fix.** One new blocker, X1, which the n3 fix introduced. Everything else is
  resolved.
- **Part 2 verdict: amend, then declare.** X1 stops the declared run at the first replicate of
  `logit_msm` and of the held-out H3 group. After the X1 fix, the study is ready to declare.

### X1 (blocker): the n3 family guard refuses every binary working-model coefficient

`tests/studies/small_sample_wald.py:544-552`. An MSM coefficient from `fit_msm` has
`scale == "level"` and `bounds is None` on a binomial outcome, so
`(limits is None) != (family == "gaussian")` is True and `rule_columns` raises `ValueError`.
That error comes from a `tests` module, so `recordable` is False and it is fatal: the run stops.

**Failing state.** A 2-replicate smoke over every non-held-out group (a stream I named
`guard_check`, separate from the study's) stops on the first `logit_msm` replicate with
`msm[a][V=2]: a binomial group's level or difference target has no bounds; the group's family
is misdeclared`. H3 (`ho_logit_msm`) uses the same `fit_msm` and the same binomial declaration,
so it would stop the same way; I did not fit it. One fit of each of the other groups shows the
guard does not fire there: boundary, rare, identity MSM, student and both lognormal laws,
composite, MAR multi-arm, `drtmle_v2` (pooled and foldwise) and law L. Leverage was not checked
by this script; it ran in the coordinator's smoke. The coordinator's smoke (five groups) left out
`logit_msm`. `test_a_misdeclared_family_is_refused` checks a TMLE arm mean only.

**Smallest fix.** Apply the guard only to the targets rule (a) can reach, which are outcome means
and differences: skip `msm[...]` estimands, or key on the estimand kind instead of `scale`. Add
the `fit_msm` L1 case (binomial, no bounds, accepted) to the test, and smoke the `logit_msm`
group before declaring.

### Findings resolved

| finding | evidence |
| --- | --- |
| M1 | `_lower_fails` reads `lower_leg_ci_lower`. `_both_pass` and the diagnostic rows (leverage included) read `leg_passes`. Gated rows keep the complete case, which the accounting turns into the worst case (D13, unchanged and sound). Mutation control: reverting `_lower_fails` to `coverage_ci_lower` fails 9 new tests, including `test_the_falsifier_reads_the_declared_lower_leg`. The file was restored, sha256 verified, and the tree is clean. |
| M2 | The shared columns hold the rule's interval, with `std_error` = plug-in. A withheld interval is published as `[psi, psi]` with `covered = 0`, and the shipped interval goes to `primary-shipped.csv`. See the next section for how `[psi, psi]` meets the harness checks. |
| M3 | 14 new tests: legs, the accounting clauses, the falsifier truth table, a `FALSIFIERS` mutation, paired gain 8 against 7, the witness, control rows, the primary. All pass (104 with the reference file). |
| m1, n2 | `_normal_reference` now refuses NaN and df < 1 for all five functions. A refused df in `_reported_pvalue` is caught as `ValueError` and reads `nan`. |
| m2-m6, n1 | As listed in `progress.md`. I checked the code for each: `_reader` and the NaN gain on control rows; `paired_ratio_difference` (NaN below 3 shared replicates, as expected at budget 2); `expected_failed`; the "entirely below 1" wording and the guide's finite-sample route; 0.4933 pinned; `kish` centred by `covariance_rule`. |

### What M2's `[psi, psi]` meets in the harness

- **Row rules.** `[psi, psi]` meets every rule of `replication` and `schema.validate_replicates`:
  finite values, positive `std_error`, `ci_lower <= ci_upper`, and `covered` equal to the
  interval's coverage of the truth, which is 0 unless the truth equals psi exactly. A plug-in SE
  of exactly 0 would be an `invalid_result` failure inside the primary's 1% bound.
- **Performance summary.** `performance.summarize` reads the verdict from `covered` only; the
  limits are carried but not judged. Its SE ratio reads `std_error`, so a withheld fit adds its
  plug-in SE, about 1e-4, as the property rows do (D14). At the n = 2,000 rate of 1.2e-4 that is
  about 0.1 fits in 1,000, which is negligible.
- **Interval checks.** No harness or ledger code rebuilds `ci` from `std_error` and
  `inference_scale` (searched `tests/studies/evidence`), so labelling the range-logit limits
  `"identity"` is not checked anywhere.
- **Ledger.** The primary `ey[1][V=2]` row now measures the rule (predicted 0.955), so the
  near-certain unowned red is gone.
- **Smoke.** A 3-replicate primary run gives ordered limits, and `extra_artifacts` writes
  `primary-shipped.csv`.
