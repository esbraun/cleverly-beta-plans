# Fix-3 PR 2 implementation review, round 2

I reviewed `cb534e6` (`claude/project-thread-ehxpx0`, the same as `origin` at review time) in a
detached worktree. I read it against the round-1 review and its Remediation section, plan rev 6
(1.2, 2.6, 5.6, 7.5), and the runner brief `runner-brief-learned-rule-arms.md`. The remediation
range is `0473cca..cb534e6`, and the merge of main is `c475c89`. Tests ran with
`PYTHONPATH=<wt>/src:<wt>`, 4 workers and every BLAS thread variable set to 1.

Counts: **0 blockers, 2 major, 4 minor, 3 nit.** Neither major finding touches `learned-rule-arms`.

## A. The remediation

### What holds

- **B1 (ratios).** `bounded_status` no longer returns early when `bounds` is `None`. The check in
  `_estimates_for` (`tmle.py:6264-6304`) now runs for every estimate that records `reads` or is a
  coefficient. A ratio of a mean on or outside (0, 1) inherits the status through `recorded`, and
  `_carry_cell_status` carries it to fold-evaluated estimates (`tmle.py:6862-6879`).
  `test_a_ratio_that_reads_the_constant_arm_is_withheld` is the seed-3 witness, and
  `test_a_ratio_check_gated_on_bounds_shows_the_ratio` is a real mutation control.
- **M1 (regime, learned rule, IPSI, policy).** `_arms_read_by_code` (`tmle.py:6729-6831`) is
  statistically right for each axis. Every rule below reads the rows of positive weight with an
  observed outcome, inside the stratum (a stratum call passes `index`, so `treatment`, `weights`
  and `observed` are already restricted).
  - A static or stochastic regime, or a learned rule, reads arm `a` when `g*(a|W) > 0` on some
    row that received `a`. This is the arm whose residual term `g*/g (Y - Q)` carries weight.
  - IPSI reads the same way through the targeted tilt density. An IPSI tilt whose factors are all
    equal is the natural course: its curve is `Y - psi`, so it reads no arm.
  - A discrete policy reads the arms where its ratio is nonzero on such rows. A policy that moves
    no row is the natural course and reads no arm. A deterministic shift leaves its moved-away
    arm unread, which is correct because that arm's ratio is 0.
  - A continuous treatment reaches only the policy or MSM branch (`tmle.py:4149-4180`), and both
    return `None`. A vector treatment returns `None`.
  - The witnesses cover each axis (`AXIS_WITNESSES`), and a mutation that maps no arm brings the
    near-zero interval back (`test_a_static_regime_reads_its_arm_as_the_arm_mean_does`).
  - On ordinary fits nothing moves: the status is added only when some arm cell is constant.
- **Over-withholding.** The rule withholds any estimate that puts positive mass on a constant arm.
  A modest IPSI tilt or a stochastic regime with little mass on that arm is withheld too, although
  its plug-in SE is only partly short. This is conservative, the status reason says it ("reads
  every arm it puts weight on"), and it fires only when an arm cell is constant. I accept it (see
  n1).
- **m1 to m5, n1 to n6.** Each is fixed as the Remediation table states. I checked the code for m3
  (reworded reason), m4 (`reference_df` exclusion at `influence.py:1162`), m5 (`band_member` at
  `study.py:2988`) and n5 (`outside_bounds` NaN guard).
- **M3.** `test_interval_audit.py` builds `make_estimate(..., bounds=(0, 1))` for sampled records
  and edge cases. It compares `ci`, the coverage and `wald_test` with `logit_interval` and
  `logit_rejects`, so the audit is now a check of the package.
- **The Fix-8 merge.** It is correct and matches plan 7.5.
  - `_wald_interval` adds `|score| * f'(psi)` on the logit scale, and `_wald_details` passes the
    same `residual_margin * slope` to `wald_statistic`, so the test inverts `ci`.
  - I checked this independently. At psi = 0.08, n = 300 and score 0.01, `ci` equals
    `expit(logit psi +/- (z se + |r|)/(psi(1-psi)))` to machine precision. `wald_test` at either
    limit gives p = 0.0500, and just outside a limit it gives p < 0.05.
  - A clustered bounded mean keeps the identity interval with `z se + |r|`, and so does any
    estimate with a t reference.
  - Stratum estimates pass `rule_widened=estimate.rule_widened`, and the embedded curve's mean is
    the stratum residual. `ratio_estimates`, `median_estimates` and the contrasts carry `any(...)`.
- **No unintended interval changes.** The interval code changes only for estimates with
  `_range_scale()` (unclustered, `bounds == (0, 1)`, level scale, no transform, no t) and for the
  margin. Every other path is the old `wald_ci` with `margin=`.
- **Tests run at `cb534e6`.** 16 files: small-sample scale, interval audit, rule-widened interval,
  the three learned-rule-arms files, red-cell ledger, small-sample reference, band scale, support
  label, status registry and reach, the stopping-rule files, and study provenance. Result: 1,283
  passed, 1 skipped, 5 failed. All 5 failures are in `test_red_cell_ledger.py`. The owner
  `learned-rule-arms-coverage-draws` is claimed, but the committed identity-interval tables read
  the cell green. This is the expected state before the rerun (see B below).

### Major

#### R2-M1. A working-model or projection coefficient misses a constant cell at one modifier level

**Where:** `src/cleverly/estimators/tmle.py:6789-6792` (`_arms_read_by_code`, the `msm` and
`contrast` branch) and `:6276-6285` (`constant_outcome_cells` over `cell_rows`, which is every row
on such a fit).

**Problem.** A coefficient is counted as reading every arm, but constancy is checked only on the
whole sample. An MSM with a discrete modifier spans cells of arm by modifier level. The
interaction coefficient is the contrast of those cells. A constant arm at one modifier level
leaves that cell's residual variance out of its SE, which is the defect the status names. The
check cannot see it, because the arm is not constant over the whole sample.

**Witness.** I used n = 800, binary `V` with P(V=1) = 0.3, and logistic learners. Every treated
row with V = 1 has Y = 1, and the other cells are healthy (script
`scratchpad/rr/subgroup.py`).

| fit | estimate | status | plug-in SE |
| --- | --- | --- | --- |
| `strata="V"` | `ey1[V=1.0]` | `constant_arm_cell_plugin` | 4.6e-5 |
| `strata="V"` | `ate[V=1.0]` | `constant_arm_cell_plugin` | 0.0436 |
| `MSM.linear(modifiers=("V",), interaction=True)` | `msm[a:V]` = 0.444 | `influence_curve`, interval shown | 0.0600 |

`msm[a]` + `msm[a:V]` is `ate[V=1]`. The interaction's SE is
`sqrt(0.0412^2 + 0.0436^2)` = 0.060. Like `ate[V=1]`, it leaves out the treated V = 1 cell, whose
true SD there is about 0.045 at about 120 rows. The stratified fit withholds the same quantity
that the MSM shows. `ConditionalContrast` over a discrete modifier has the same structure. I did
not run it.

This is the class that B1 and M1 closed, and plan 1.2 and T18a name the MSM builder and "a
discrete-level MSM". The docs promise the check "among the rows the mean reads" and say a
coefficient "reads every arm". Both are literally true and still miss this case. The case does
not reach `learned-rule-arms`.

**Fix.** Choose one:

1. When every modifier column of the working model or projection is discrete, run
   `constant_outcome_cells` on each cell of arm by modifier pattern (the distinct rows of the
   modifier columns). Withhold every coefficient when any cell with a qualifying row is constant.
   With a continuous modifier, every cell is a singleton, so that case cannot use this rule. Keep
   whole-sample detection there and say so.
2. State the limit. In the status reason, `inference.md:213`, `scope-and-refusals.md:140` and
   `architecture-invariants.md:236-240`, say that coefficients are checked on the whole sample
   only. Record a constant cell at a modifier level under F41.

With either option, add the witness above, asserting `msm[a:V]` is withheld (option 1) or warned
or recorded (option 2). Add a mutation that drops the per-level check.

#### R2-M2. The screen's flip proxy cannot see a verdict that reads the 0.92 floor or the band

**Where:** `tests/studies/evidence/interval_audit.py:686-693` (`screen_row`) and
`tests/unit/test_interval_audit.py`, `test_every_flip_is_audited_or_explained`.

**Problem.** A flip is a lower end that crosses `margins.coverage_floor` (0.90). Only cells keyed
`interval_calibration/` are also tested against `calibration_coverage` (0.92 to 0.98). Many
families judge coverage against `calibration_coverage[0]` or the band under other names:

- `conservative_coverage` in `learned-rule-arms`;
- the coverage cells of `learned-rule-contrast`, `learned-rule-optimal-value` and
  `learned-regimen-ltmle`;
- `shift_policy`, `parametric_gformula`, `sequential_baselines`, the band cells of
  `longitudinal_sdr`, `generated_design` in the C-TMLE studies, and `conditional_projection`;
- `composite_drtmle`, which declares its own floor.

A moved verdict in any of these is screened "neutral".

**Witness.** I cleared `RERUN` and recomputed with the screen's own arithmetic.
`learned-rule-arms` `conservative_coverage/missing_quadratic__declared` moves from 0.9201 to
0.9173. That crosses 0.92 but not 0.90, so the screen would record the study as neutral with no
flip. The screen would have missed the very cell that forced this rerun. The study is safe only
because it was in `AUDITS` (round 1) and is now in `RERUN`.

**Scope I checked.** Across the registry, 113 bounded candidate groups cross 0.92 or the band
under logit without crossing 0.90 (`scratchpad/rr/scan.out`). For the families I spot-checked,
the verdicts read 0.90 or no coverage at all: `double_robustness`, `power`,
`root_n_and_efficiency`, `robustness_contract`, the truth rows (`performance.py:199`) and
`bias`. I found no second moved verdict, but this is not proven for every family. The fast test
cannot tell, so the M2 claim ("every flip is audited or explained") is not yet true.

**Fix.** Judge each candidate against the floor its verdict reads. The property modules already
expose it: each has a `pf` coverage-floor judge such as `_coverage_floor(ctx)`, and the shared
families read `coverage_floor` or the band. A cheaper and stricter option is to flag a crossing of
any of 0.90, `calibration_coverage[0]` and the band, and give each extra flag a disposition by
family. Add a mutation test: with `learned-rule-arms` removed from `RERUN`, `screen_row` must list
`conservative_coverage/missing_quadratic__declared` as a flip. Run it on the committed
identity-interval tables or on a frozen copy of the deleted `interval-audit.parquet` rows.

### Minor

- **R2-m1.** `RERUN` (`interval_audit.py:464-468`, `:642-652`) is a permanent skip. After the
  rerun the study's rows carry the logit interval, so the ordinary screen reads it as neutral with
  0 change. **Fix:** in the post-run registration commit, remove `learned-rule-arms` from `RERUN`
  and refresh the screen. Alternatively, add a test that a `RERUN` study's manifest records the
  `interval` configuration key, so the exemption cannot outlive its rerun.
- **R2-m2.** The `weights` and `observed` mutation controls
  (`test_the_detector_reads_only_rows_of_positive_weight_with_an_observed_outcome`) drop the
  argument only from `constant_outcome_cells`. They do not drop it from `keep` in
  `_arms_read_by_code` (`tmle.py:6241`). Dropping `keep` there leaves every test green. **Fix:**
  add a regime witness in which the only rows of an arm with positive regime mass have weight 0
  or an unobserved outcome. Add a mutation that sets `keep` to all `True`.
- **R2-m3.** The stratum detection of a regime uses the restricted rows, which is correct. The
  docstring of `_estimates_for` (`tmle.py:6123-6127`) still says the check applies to "a bounded
  built-in estimate". **Fix:** say it applies to every estimate with `bounds`, recorded `reads` or
  a coefficient, as the code does.
- **R2-m4.** Between `0473cca` and the rerun commit, the branch has no record of the logit verdict
  for `learned-rule-arms` (the audit files were deleted), and the fast tier is red on 5 ledger
  tests. That is fine for a run that lands next. **Fix:** do not merge or open PR 2 for review
  before the rerun commit, and say in the PR body that the 5 failures are cleared by that commit.

### Nit

- **n1.** "Any positive mass" over-withholds slightly. For example, a moved policy's untouched
  arm with ratio exactly 1 has a curve of `Y - psi` on its rows, as the natural course does. A
  mass threshold would need theory that the PR does not have. Keep the rule, and consider one
  sentence in `inference.md` on why the rule is any positive mass.
- **n2.** The status reason's new sentence reads "A mean under a regime, a learned rule, a tilt or
  a policy of a discrete treatment reads every arm it puts weight on". It does not say that the
  natural course reads none. The docs say so (`architecture-invariants.md:240`). Consider adding
  it to the reason.
- **n3.** `shipped_interval_columns` (`learned_rule_arms_properties.py:247-278`) sets `rejected = 1`
  whenever the interval is shown. That is exact for the default null 0 under logit (p = 0). If a
  later edit changes the study's null, it silently stops matching. A one-line assert that the
  null is 0, or a call to `logit_rejects`, would make the assumption explicit.

## B. Design review of the `learned-rule-arms` rerun

### Is the design sound? Yes.

- **The positive rows already read the package.** `_primary` and `law_rows` read
  `reported_inference(estimate)` and `replicate_row(estimate)`. At `cb534e6`, `ey_learned_rule` is
  an unclustered bounded mean with no t, so its interval is range-logit. The `reference_df`
  exclusion (m4) does not touch it.
- **The controls form the logit interval at their own estimate and SE.** That is the right
  construction: each control is the shipped interval with one deliberate defect.
  - SE x0.80 and coverage SE x0.60 equal the logit half-width scaled by the same factor.
  - The noise control moves the centre on the logit scale.
  - The untargeted necessity control keeps its bias-only role, so its identity `covered` is
    irrelevant to its verdict.
- **The controls stay strong.** My prediction (below) gives a shrunken-coverage control coverage
  of 0.7642 (99% upper limit 0.7950, against 0.92), a noise control of 0.8428 and an SE x0.80
  control of 0.8788, all clearly failing as designed.
- **Removing the audit files is sound.** After the rerun the rows are themselves the shipped
  record, and keeping an audit of the first run's identity rows would describe a withdrawn record.
  See R2-m1 for the follow-up.

### Determinism: checked

- **Estimates and SEs replay bit for bit.** I replayed primary replicates 0, 1 and 2, the
  property draw `interval_calibration` 0, and the two flipping draws `conservative_coverage` 253
  and 325 at `cb534e6`. The estimate and SE match the committed rows exactly (difference 0.0), so
  the Fix-8 merge and the remediation do not move the fits.
- **Only `covered` changes**, as the audit predicted: draw 253 changes from covered to not
  covered, and draw 325 the reverse.
- **The rerun's verdicts are fixed in advance.** I recomputed `properties.csv` offline from the
  committed rows with `shipped_interval_columns` and `summarize_properties`
  (`scratchpad/rr/predict.py`):

| cell | role | coverage | 99% interval | passed |
| --- | --- | ---: | --- | --- |
| `missing_quadratic__declared` | positive | 0.9375 | 0.9173 to 0.9541 | **False** (the declared red) |
| `missing_quadratic__shrunken_coverage_control` | control | 0.7642 | 0.7312 to 0.7950 | True |
| `three_arms__declared` | positive | 0.9419 | 0.9304 to 0.9520 | True |
| `three_arms__noise_control` | control | 0.8428 | 0.8256 to 0.8590 | True |
| `three_arms__shrunken_se_control` | control | 0.8788 | 0.8632 to 0.8932 | True |
| `drop_w1__targeted` | positive | 0.9342 | 0.9135 to 0.9513 | True |
| `drop_w1__untargeted` | control | 0.0017 | | True |

  The primary truth row moves from 0.9467 to 0.9475, which still passes.
- **The red-cell ledger goes green.** I put the predicted `properties.csv` and
  `property-replicates.parquet` into a scratch copy of the tree. All 60 tests in
  `test_red_cell_ledger.py` passed there, including the three rendered blocks of `red-cells.md`.
  So the committed ledger text already matches the rerun's tables.
- **The other study tests pass on the same copy.** These files pass: `test_learned_rule_arms`,
  `test_learned_rule_arms_design`, `test_learned_rule_arms_harness`, `test_interval_audit` and
  `test_x26_red_cells_reading` (322 passed, 1 skipped). `test_method_evidence` and
  `test_support_rows`, filtered on learned, arms, ledger and red, showed no failure up to 78% before
  my 590 s cap. The page numbers are expected to need the post-run refresh below. I did not
  simulate `summary.csv` or `performance-tests.csv`.

### Is the brief mechanical and complete? Yes, with two additions

- It pins `cb534e6`, which equals `origin/claude/project-thread-ehxpx0` now, and it has a fallback
  branch if origin moves.
- It requires a clean tree, HEAD equal to upstream and every thread variable set to 1. It forbids
  `--replicates` and `--fresh`, and it says how to relaunch with a new `--output`.
- It lists the expected files and the optional failure files, commits only files under the study
  directory, pushes without force, and reports the rows verbatim.

Recommended additions, neither result-determining:

1. **The expected end state of the fast tier.** Tell the runner that the 5 failures in
   `test_red_cell_ledger.py` at `cb534e6` are expected and are cleared by the result commit. The
   runner need not run them, but must not "fix" anything.
2. **The off-nominal branch.** If the run log shows the `conservative_coverage` cell passing, or
   any estimate differing from the committed first run, the runner should stop, not commit, and
   report. Both are impossible on the replay above, so a deviation would mean a stack or
   environment change.

### Is anything result-determining still to fix before the run? No.

R2-M1 and R2-M2 change no `learned-rule-arms` fit or verdict: the study has no MSM and no
projection, and it leaves the screen. The noise and SE controls are already in their final form.

### After the run (registration commit, not the runner's)

- Refresh `docs/technical-reference/method-evidence/learned-rule-arms.md`:
  - the primary coverage of 0.9467 at `:118` and the `min_coverage` row at `:202`;
  - the "first run until the rerun replaces them" sentence at `:146`;
  - any quoted control coverages.
- Refresh the roadmap owner text if it quotes the first run as current.
- Remove `learned-rule-arms` from `RERUN` and refresh the screen (R2-m1).
- Run the fast suite and `nox -s docs`.

## Verdicts

**Rerun: GO.** Run the brief as written at `cb534e6`. The two additions in B are recommended but
not required.

**PR 2 after the rerun: needs fixes.** It needs R2-M1 (fix or state the coefficient limit) and
R2-M2 (a screen proxy that reads each verdict's own floor, with the `learned-rule-arms` mutation
test), plus the post-run documentation and `RERUN` refresh. The minor findings are small.
