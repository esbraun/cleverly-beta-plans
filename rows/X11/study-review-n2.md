# X11 (n2) study design review: `learned-rule-ovb-limits`

Reviewed: `claude/x11-n2-study` at `640abbc` (`/home/user/cleverly-tmle-n2s`), plan
`rows/X11/plan-n2.md` rev 5 section 5, runner brief draft `rows/X11/runner-brief-n2-study.md`,
against `guide/studies.md`, `guide/step-prompts.md` section 7, `method-benchmarking.md` and
`testing-strategy.md`. Limits code compared: `claude/x11-n2-limits` at `e7d9ad0`
(`/home/user/cleverly-tmle-n2`), plus the uncommitted work in that worktree as of about 19:12Z
on 2026-11-28 (called "the WIP" below).

**Verdict: queue after fixes.** The cells, truths and controls are well built. The truths match
the package's estimates to about 1% (see "Checks that passed"), and every control sits at least
2.4 SDs from its positive. But the study has been built and tested only against limits code that
no longer ships. On the code that will ship, the run would either stop part-way or measure
something other than the shipped limit. Three of the declared gates also have false-red rates
the design test does not compute.

Counts: **2 blocker, 4 major, 6 minor, 4 nit.**

The design test passes at `640abbc` (38 passed, 5 pilot checks skipped, `-n 2`). All probes
below are small: 20 to 300 fits per cell, on seeds `333…`, `444…`, `555…`, `666…`, `777…`,
`888…`, `999…` and `123…` (×10⁶ ranges). None of them is a declared or pilot seed. Scripts are in
`/tmp/claude-0/-home-user/29cbd1d7-040c-5eb2-854c-e5b7734d535d/scratchpad/` (`clamp_probe.py`,
`s5_bind.py`, `wip_refuse.py`, `scale_probe.py`, `scale_truth.py`, `sd_probe.py`).

## Gated cells at a glance

Pass probabilities assume a correct estimator (SE ratio 1, nominal coverage, standardized bias
0), R = 4,000 and the pessimistic spread c = 0.756. "Control power" is the necessity pair's
power by the design test's model (`_necessity_power`), which assumes the positive arm has zero
bias (see M3). The smallest cell is the smallest per-fold group the limits read.

| cell | rows | calibration pass (rows) | control, exact-law displacement | control power | smallest per-fold cell | on the shipped code |
| --- | --- | --- | --- | --- | --- | --- |
| S1 | 2 | 0.998 | none | n/a | 200 held-out rows | no refusal or clamp in 30 draws |
| S2 | 2 | 0.998 | none | n/a | 200 | no refusal (60 WIP draws) |
| S3 | 2 | 0.998 | none | n/a | 200 per split | ok in 20 draws |
| S4 | 8 | 0.992 | `stratum_share` 6.77 to 7.30 stratum SDs | > 0.9999 | stratum 0: about 80 rows (share 0.2, V = 5) | no refusal (60 WIP draws) |
| S5 | 4 | 0.996 | `level_mask` 7.98 / 6.27 level SDs | > 0.9999 | `z = 0`: min density g·q = 0.045 | **WIP refuses `z0` limits on 33 of 600 draws (5.5%)**; clamp came within 0.21 SE of binding |
| S6 | 6 | 0.994 | `difference_known` 2.43, `difference_natural_course` 14.34 contrast SDs | > 0.9999 | 200 | no refusal (60 WIP draws) |
| S7 | 2 | 0.998 | `upper_scale` 2.60 value SDs | > 0.9999 | 200 | no refusal (60 WIP draws) |

Across the gated property families the chance of at least one false red is 1 − 0.973 = 0.027
under these assumptions. It is higher once the primary phase (M2) and a small true bias at the
necessity strength (M3) are counted.

## Blockers

### B1. The study validates limits code that no longer ships, and its reproduction gate cannot read the clamp

- Where: the branch base `f5c4843`. `tests/studies/_learned_rule_ovb_limits_law.py:877-925`
  (`end_reading`, exact reproduction at `:918`). `:959-970` (`_check_configuration`).
- What: `f5c4843` predates `6e93d0a`, `59bc8df`, `fb06cc6` and `5e3416d`, so it has neither the
  point-scale floor nor the clamp. Since `5e3416d`, `_limit` (`omitted_variable.py`, after the
  `bound_limits` read) clamps any limit that reads a non-point scale at its point end. On the
  upper side the clamped limit is `max(read, psi + S * max_bias)`, and on the lower side the
  `min`. `end_reading` rebuilds the unclamped read and requires it to equal `bounds.ci_*` to
  1e-10. A single binding clamp raises `HarnessMismatch` and stops the whole run. No
  checkpointed partial result is usable either, because the brief forbids a relaunch after an
  exception.
- Is it reachable? On `e7d9ad0` I measured the slack `side·(limit − point end)/SE` on 20 to 240
  draws per cell at both strengths. For most rows the slack sits between 1.8 and 2.6 SE, with an
  SD near 0.1. It reaches zero only far out in the tail. S5 `z0` upper at the necessity strength
  is different. There the end's centre is about θ + 0.707·σ·ν̄ ≈ 1.03 to 1.05, which straddles
  the edge of the binary outcome's range. In the 2% of draws where the centre falls below 1, the
  range-logit rule compresses the limit to just under 1. The slack in those draws was 0.21,
  0.30, 0.52, 0.65 and 0.80 SE (240 draws, skew −2.9, against a bulk at 1.9 or more). That is
  the mechanism by which the clamp binds. I saw no binding in about 840 S5 draws, but the
  design has no margin: once the point end clears a logit-compressed limit, the run stops. At
  the package's default `level=0.95` (z = 1.645), the slack is 0.31 SE smaller everywhere.
- Why it blocks: the run must measure the code that will ship, so the branch has to be rebased
  onto the frozen limits head. On that head the harness is wrong by construction wherever the
  clamp binds. Its rows would also read the unclamped centre ± 1.96 SE, not the reported limit.
- Fix (changes the declaration):
  1. Rebase `claude/x11-n2-study` onto the frozen limits head and rerun the design test on it.
  2. In `end_reading`, rebuild the clamp: when the end reads a non-point scale, set
     `expected = min(read, point_end)` on the lower side and `max(read, point_end)` on the upper
     side, with `point_end = psi + side·S·_side_scale`. Require `expected` to equal the reported
     limit to 1e-10, and return a `clamped` flag.
  3. Carry `clamped` into the property rows and `harness.csv.gz`, and publish the clamp rate per
     row.
  4. Add a deliberate-mutation test that stubs a scale below the point scale and checks that the
     gate accepts the clamp and records it.
  5. Declare how a clamped row is read. The clamp only moves a limit outward, so count coverage
     from the reported limit (see M1).

### B2. Any limit refusal stops the run, and the limits code is still adding refusals that fire on a gated row

- Where: `_check_configuration` (`_learned_rule_ovb_limits_law.py:959-970`) and `end_reading`.
  `properties.py:289-306` records no refusal. `STUDY.failure_bound = 0.01`
  (`learned_rule_ovb_limits.py:204`) never applies, because the harness raises first.
- What: `5e3416d` added two refusals, `fold_norm` (C6ν: fewer than 10 effective disagreeing
  held-out rows) and `fold_norm_mechanism` (a fold estimate ≤ 0). The WIP in the limits worktree
  adds a third, `fold_norm_precision` (`FOLD_T_MIN = 2`: each fold's ν̂²_v t-ratio must be at
  least 2). It also redefines the natural-course informative rows. When a limit refuses,
  `limit_scale` reads `None`, so `_check_configuration` raises and stops the run.
- Measured: on `e7d9ad0` I saw no refusal in 20 to 240 draws per cell (S1 to S10 and both gap
  laws). On the WIP, S5 `z0` refused its limits on **33 of 600 draws (5.5%)**, while S1, S2, S4,
  S6 and S7 refused none in 60 draws each. The cause is the level's density g·q₀(z | a, w),
  whose minimum is 0.045 at `z = 0`, so the Lemma 3 scores are heavy-tailed. At 5.5% the run
  stops within the first few dozen S5 draws, in the pilot too.
- Why it blocks: the gated claim of S5 is that its limits are available and cover. A cell that
  refuses in 5% of fits cannot gate as declared. Nor can a run start while the refusal rules are
  still moving.
- Fix (changes the declaration):
  1. Freeze the limits code first, and name the commit in the brief.
  2. In the pilot, record each row's refusal key instead of raising, and publish refusal rates.
  3. For every gated row, either show a refusal rate below about 1e-4 per draw, or redesign the
     cell. For S5 that means a law whose q₀(0 | a, w) is bounded away from 0, a larger n, or
     V = 5.
  4. Alternatively, declare refusals as recorded outcomes with a declared bound, coverage read
     conditional on non-refusal, and a red-cell reading for an exceeded bound. The evidence page
     then has to say the limits are licensed only where they are not refused.
  5. Add the new refusal keys to the brief's "stops by design" list.

## Major

### M1. The coverage leg reads a normal identity interval, not the shipped limit

- Where: `properties.py:167-190` (`control_row(..., critical=base.CRITICAL)`) and
  `learned_rule_ovb_limits.py:320-336`.
- What: each calibration row's interval is centre ± 1.959964·SE. The reported limit instead
  follows the estimate's interval rule through `bound_limits` and `interval_reference`: range
  logit for the binary values (S1 to S3, S5, S6 value, S7), skew-t for S4's Beta outcome, and
  identity only for the S6 contrasts. On one draw per cell, the reported limit minus the normal
  limit was +0.03 to −0.08 SE on S1 to S3 and S7, −0.03 to +0.06 SE on S4, and **−0.27 SE on S5
  `z0` upper**. So the coverage band certifies an interval the package does not report. The SE
  is the shipped one, because the gate ties it, but the interval is not. The precedent
  `ovb_limit_coverage.py:382-404` does the same. Here, though, the limit rules are richer (logit,
  skew-t, and after B1 the clamp). Only the `exact_endpoint_coverage` diagnostic reads the
  reported limit, and it reads it against the exact endpoint rather than the fold-norm target.
- Failure scenario: a shipped limit that under-covers on one side because of its transform, for
  example the S5 `z0` upper limit pulled 0.27 SE inward, passes the gate, and the registry
  licenses it.
- Fix (changes the declaration): build each calibration row's interval from the shipped rule.
  Use `bound_limits(estimate, level=0.975, sided="one", psi=centre, std_error=se,
  influence_curve=curve)` for both limits, then apply the B1 clamp on the end's own side, and set
  `covered` from that interval. Also publish, as a diagnostic, each row's one-sided coverage of
  its reported limit against the fold-norm target. That is the quantity the claim is about, and
  the two-sided band cannot see a miss that moves from one tail to the other.

### M2. The added 1,200-draw primary phase gates the registry row with a bias leg far stricter than the planned one

- Where: `learned_rule_ovb_limits.py:58-60` and `:136-151` (the row is added "if, and only if,
  every verdict ... the primary performance tests"). Shared rule: `performance.py:190-199`, the
  99% Student interval inside ±0.25 SD.
- What: the plan's tolerance analysis (5.2 and 5.3) says that a row whose true standardized bias
  is 0.15 passes with probability 0.9999 at R = 4,000, so 0.9977 for all 26 rows. The primary
  phase reads the same bias rule at R = 1,200. There a row at bias 0.15 passes with probability
  0.81 (0.005 for 26 rows), and a row at 0.10 passes with probability 0.996 (0.89 for 26 rows).
  The design test's family product (`test_the_declared_draws_are_the_smallest_that_reach_the_target`)
  leaves the primary phase out.
- Failure scenario: a second-order finite-sample bias of 0.1 to 0.15 SD that the declared
  property rule tolerates turns the registry gate red through the primary phase. The declared
  reading then calls it a defect suspect.
- Fix (changes the declaration), one of:
  - set `PRIMARY_REPLICATES = 4_000`, which costs about 2 CPU-h more;
  - keep the primary phase as the shared driver's report but take it out of `LIMIT_ROWS`'s
    "if, and only if";
  - have the design test compute the primary legs' pass probability at the pilot biases, include
    it in the family product, and size the primary phase so that the product stays at least 0.95.

### M3. The necessity positive arm's equivalence at S = 0.707 is a scale test 2.6 times as sensitive as the calibration rule, sized at bias 0 and with no finite-sample reading

- Where: `properties.py:234-255`, where the positive arm is the end at the necessity strength.
  The design test at `test_learned_rule_ovb_limits_design.py:440-449` uses `bias_pass(0.0, …)`.
  `:571-581` checks only the pilot displacement. `RED_CELL_READINGS["rule_bound_necessity"]`
  gives no finite-sample reading.
- What: the end's bias from a relative error ε in σ̂·ν̂̄ is S·σν̄·ε. At S1's law, a 1% undershoot
  is 0.12 end-SDs at the calibration strength but 0.28 end-SDs at the necessity strength, where
  the end SD is 1.1 times the estimate's. At R = 4,000 the equivalence rule then fails with
  probability above 0.9. Small finite-sample biases of that size are plausible: ν̂ is the square
  root of a mean of heavy-tailed scores. In 12 draws per cell, the relative error of σ̂ν̂̄ against
  σ₀ν̄ₙ averaged −0.6% to −0.9% on S4, −1.3% and −0.7% on S5, and +0.2% to +0.7% on S6 and S7,
  each with an SE of about 0.4% to 0.9%. The pilot records the necessity positive's standardized
  bias (`pilot.py:107-120`), but no design test reads it.
- Failure scenario: `rule_bound_necessity` goes red on "positive not equivalent" from a
  finite-sample scale bias the calibration family accepts. The declared reading leaves no exit
  short of calling it a defect.
- Fix (changes the declaration):
  1. Add a pilot check that each necessity positive's standardized bias clears the rule with
     power at least 0.99 at R = 4,000.
  2. Size `_necessity_power` at the pilot bias.
  3. Either read the positive arm's equivalence at the calibration strength, or declare the same
     n = 8,000 second-order reading for the necessity positive that the calibration bias leg has.

### M4. The limits code must be frozen before the pilot, because the pilot's numbers are code-dependent

- Where: the brief's "Stage 1" (`runner-brief-n2-study.md:41-60`) and stage 2's "commit the X11
  thread names".
- What: the brief names `640abbc` for the pilot. A pilot on `f5c4843` code reads SE ratios,
  spreads and biases for limits whose refusal and clamp rules differ from the shipped ones. B2
  shows that S5's behaviour changes materially. The pilot feeds the binding sizing checks, so it
  would have to be repeated.
- Fix (no change to the declaration): run the pilot only after the rebase in B1, on the frozen
  limits head. Name that commit in stage 1, and re-smoke the driver (two replicates per group,
  with `--property-harness-check`) on it first. The scratchpad smoke `smoke3/` ran on `640abbc`
  with the property phase skipped.

## Minor

### m1. The sizing plug-in uses a noisy per-row spread constant

At `test_learned_rule_ovb_limits_design.py:528-535` and `pilot.py:124-140`, the delta-method c
from 400 draws has an SD of about 6% at normal kurtosis, and more for heavy-tailed rows (S4, S5).
The family pass at R = 4,000 is sensitive to c: 0.973 at c = 0.756, but about 0.86 at c = 0.83.
A plug-in family product of at least 0.95 can therefore come from a pilot that underestimates c.

The normal or delta-method model in place of the plan's kurtosis Monte Carlo is otherwise sound,
and its bootstrap check at normal errors is right (`:487-511`).

Fix: assert the family product at an upper 90% bound of each row's c, for example by a bootstrap
of the pilot records, or at c pooled over the rows of one cell.

### m2. The level the study reads is not the default level the registry row will license

`LIMIT_LEVEL = 0.975` (`law.py:104`) is right for the two-sided 95% reading, because the
package's `level` is one-sided (`interval_reference`: "two one-sided limits each at `level`").
The plan's "0.975 at the default level=0.95" is a misreading, and the builder's correction is
right. But the shipped default is `level=0.95` (z = 1.645), where the clamp and the
range-logit compression bind more often (B1).

Fix: publish the exact-endpoint and one-sided diagnostics at both 0.975 and the default 0.95.
Both are cheap reads of the same fit. State on the evidence page that the gate was read at 0.975.
Correct plan 5.2 and 5.4.

### m3. S7's upper target includes the regret θ_s − θ_n, which spends part of the bias margin

`law.py:706-711` sets the upper target to θ_s + Sσν_sup while the centre estimates θ_n. In 15
draws the regret averaged 0.055 estimate-SDs (SD 0.037, maximum 0.126). This is correct by the
plan, but no design check counts it.

Fix: have the design test read the pilot truths' mean regret and include it in the bias-pass
computation for `S7_optimal_upper`.

### m4. The fold-norm gap is below the study's resolution

The gap ν̄/ν − 1 measured 0 (S4 strata 0 and 2, whose rules are constant), 0.4% to 1.3% (S1,
S4, S6, S7), 2.0% to 2.2% (S5) and 2.7% (S6 natural course). At the calibration strength that is
at most about 0.15 end-SDs. A limit built on the point scale ν̂ would therefore pass every gated
row. The plan states this resolution (5.2), and unit witnesses carry the scale choice.

Fix: the evidence page (`learned-rule-ovb-limits.md:12-20`) should say in one sentence that the
study does not distinguish the fold-norm scale from the point scale at these laws, and name the
witnesses that do.

### m5. The design test's pilot draw skips the gap laws

`test_learned_rule_ovb_limits_design.py:174-184` covers `law.SCENARIOS` only, so `weak_blip` and
`exceptional` (fitted as S1, `check_support` expects `supported`) are first fitted in the run. I
checked three draws of each on both code bases, and all read `supported`.

Fix: add the two gap laws to `pilot_draws`.

### m6. The runner brief needs three fixes

- Stage 1 has no failure instruction. Add "On an exception: stop, report the log, do not delete or
  rerun."
- The stage 2 stop list (`:81-85`) omits limit refusals and the clamp (B1, B2).
- The pilot raw directory and the run output live in `/tmp`. On a cloud restart, use a directory
  under `$HOME` so the pilot's finished cells survive. The run's checkpoints are already under
  `~/.cache`.

Also record the smoke (guide step 3) in the brief, with its commit and log.

## Nit

- **n1.** The design test sizes displacements in estimate SDs (`law.py:1201-1243`, `limit_sd`),
  but the verdict reads positive-arm (end) SDs at S = 0.707. Those are 1.02 to 1.28 times larger
  (one draw per cell). The smallest true displacement is therefore about 2.2, not 2.43. Fix: say
  so in the test docstring and the page table, or divide by the end SD.
- **n2.** The `SEED` comment (`learned_rule_ovb_limits.py:62-67`) claims the root avoids
  committed X11 pilots' and other studies' smoke seeds. The design test checks only declared
  seeds, this study's own pilot and its own smoke record. Fix: test the claim or narrow the
  comment.
- **n3.** The brief's throughput (3.35 CPU-s per index) comes from 6 timed draws per cell. It is
  fine for placement, and the first-checkpoint rate check covers it. After the rebase, S5's
  refusal handling may change its cost.
- **n4.** The page's necessity row (`learned-rule-ovb-limits.md:78`) says "15 pairs". The count
  is right (6 + 4 + 2 + 2 + 1), but the table below it lists 5 controls. Name both counts.

## The builder's deviations

| deviation | judgement |
| --- | --- |
| seeds by a collision search on seeds alone | sound: no outcome is read, and disjointness is tested (`:607-650`). See n2 for the comment |
| a bias-equivalence conjunct in `interval_calibration` | sound, and it is the plan's 5.2 rule. `bias_verdicts` (`properties.py:368-379`) and the failure-accounting clause (`:433-437`) are both tested |
| a 1,200-draw primary phase per gated cell | unsound as a gate at 1,200: see M2 |
| S6 adds `NaturalCourse()` | sound: the natural-course contrast is reported only with it, and the features key is unchanged. Correct the plan's table |
| S10 `cv_evaluation=False` | sound: `cross_fit=False` has no fold evaluation |
| corrected figures (S9 `upper_scale` 8.485, natural course 14.34 contrast SDs = 9.81 value SDs, `level_mask` 7.98 and 6.27, `stratum_share` 6.77 to 7.30, coverage per row 1 − 7e-8) | recomputed here and confirmed. Update plan 5.2 and 5.3 |
| a normal or delta-method sizing model instead of the kurtosis Monte Carlo | sound in form. See m1 on the noise in the plug-in c |
| limits read at `level=0.975` | right for the two-sided reading, but not the default level: see m2 |
| the pilot reserves 1,200 seeds per cell | sound: three blocks are tested disjoint from declared and fold seeds (`:653-667`) |
| cost about 4.8 CPU-h against the plan's 16 | plausible from the timing. A budget of 7 CPU-h with the first-checkpoint check is enough. Recheck after the rebase |

## Checks that passed

- **Truths against the package.** σ̂ν̂̄ / (σ₀ν̄ₙ) − 1 averaged within ±1.3% on S4 to S9 (12 draws
  each), and σ̂/σ₀ − 1 within ±1.2%. That covers the stratum share convention, the level mask and
  both contrast forms. The limit-rule truths and SDs match the law modules
  (`test_the_limit_truths_and_sds_are_the_law_modules`).
- **Limit scales.** S3's split-mean `limit_scale` reads `fold_norm_mean` on both code bases.
  `end_reading` picks the same scale the package does on every probed cell.
- **Support labels.** They read as declared on the pilot draw and on the gap laws.
- **Necessity controls.** Each plants a defect on a term that matters, and each is computed on
  the exact law. Their power at R = 4,000 is above 0.9999 even in end-SD units.
- **`inflated_se_control`.** A harness check, correctly read through `SE_CONTROL_SIDES`.
- **The scale-ordering self-check.** It holds by Minkowski's inequality and pointwise, and has
  two mutation witnesses.
- **The verdict path.** `summarize_properties` runs end to end on the smoke's
  `property-harness-check.csv.gz` rows.
- **Seeds.** Primary, property, pilot, smoke and record roots are disjoint, as tested.
- **Red-cell readings.** They are declared in code (`RED_CELL_READINGS`) and on the page before
  the run, and the publication policy is `gated`.
