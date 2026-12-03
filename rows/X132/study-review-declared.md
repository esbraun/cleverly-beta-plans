# X132 Part A: design review of the declared `inverse-weight-calibration` study

Reviewed at cleverly-tmle `claude/project-thread-nzzhpp` head `db6792a080`, against plan rev 13.2
sections 2 and 5 and `rows/X132/p0-reading-2.md`. Material: `tests/studies/inverse_weight_calibration.py`,
`_inverse_weight_laws.py`, `inverse_weight_calibration_properties.py`, `inverse_weight_calibration_pilot.py`,
`tests/canonical/inverse_weight_calibration/regenerate.py`, `tests/unit/test_inverse_weight_calibration_design.py`,
`tests/studies/inverse_weight_calibration_p0.json`, `src/cleverly/validation/_weight_calibration.py`,
`src/cleverly/sensitivity/_balance_bands.py`.

Targeted tests: `pytest -n 3 tests/unit/test_inverse_weight_calibration_design.py tests/unit/test_weight_calibration.py`,
123 passed. My scratch computations are in `/tmp/claude-0/review/` (`pp.py`, `pp2.py`, `b1.py`, `b2.py`,
`timing.py`).

## Verdict: fix, then run

The laws, controls, seeds, sharding and S1N admission are sound. The sizing is the problem. It
treats P0's point rates as the truth. At the declared counts the family-wise pass probability is
0.957 at those point rates. Integrated over what the pilot actually knows, it is about 0.68.
Two cells carry most of the risk: B2C at `m = 4` and B1. The statistically right fix is more
replicates in the two cheap groups, sized by a rule that accounts for pilot error. It costs about
1.1 CPU-hours more and moves no gate. Nothing in the study needs redesigning.

## Findings

### 1. Major: the family-wise sizing is not robust to pilot error (B2C at `m = 4`, B1, B2C at `m = 2`, S3)

*Location:* `GROUPS` in `inverse_weight_calibration.py` (LC_oracle 5,600, L0_oracle 3,200);
`test_the_family_wise_pass_probability_is_095_at_p0s_rates` and
`test_the_counts_are_the_cheapest_allocation_that_meets_the_family_rule` in the design test.

*What I computed.* I use exact binomial pass probabilities with the code's own Clopper-Pearson
gates (`pass_probability`). Robustness is the predictive pass probability: the pass probability
averaged over a Jeffreys posterior from each cell's pilot count. For B1 it is averaged over
N(0.9947, 0.0223²), P0-g's ratio and its bootstrap SD.

| cell | R | at P0 point | at a plausible worse rate | predictive |
| --- | --- | --- | --- | --- |
| B2C `m = 4` (120/2000) | 5,600 | 0.984 | 0.911 at 0.0625; **0.717 at 0.065**; 0.18 at 0.070 | **0.858** |
| B2C `m = 2` (112/2000) | 5,600 | 0.9997 | | 0.957 |
| S3 (109/2000) | 5,600 | 1.000 | | 0.976 |
| B1 (ratio 0.9947, SD 0.0223 at 1,000) | 3,200 | 0.995 | **0.74 at a ratio of 0.97** | **0.853** |
| B3 (267/300) | 1,000 | 1.000 | 0.964 at 0.85 | 0.996 |
| every other gated cell | | 1.000 | | at least 0.9995 |

The B2C `m = 4` gate admits at most 374 of 5,600 (0.0668). Its pass probability depends on
whether the true rate is 0.060 or 0.065. A pilot of 2,000 draws cannot tell those apart (SE
0.0053), so the cell is close to a coin flip. B1 behaves the same way: the 99% bootstrap
half-width at 3,200 fits is ±0.032, half the room inside [0.93, 1.07]. The pilot cannot exclude a
true ratio of 0.97. The null-form SE is a Hajek linearization, and with inverse weights up to about
140 at `n = 2000` nothing makes the ratio exactly 1 at that size.

With S1, S2, S4 and B2 at their exact bounds (finding 2), the predictive family-wise probability is
about **0.68** at the declared counts. I multiply cells as if independent. The cells in the LC group
share fits and correlate positively, so the joint is somewhat higher, but not near 0.95.

*Failure scenario.* A true B2C `m = 4` rate of 0.065 is well inside the pilot's interval and below
the 0.075 claim. At that rate the cell goes red about 28% of the time. The pre-declared red-cell
reading then ships the clustered band as descriptive, and floors never move. B1 red does the same
to `smd_weighted_se` and the clustered band. Neither verdict says anything wrong about the code.

*Fix: more R, and a sizing rule that accounts for pilot error. Do not change a gate.*
- Size by the predictive pass probability, or equivalently by the pass probability at a one-sided
  80% upper pilot rate. Take theory-exact cells at their exact bound (finding 2). Keep the 0.95
  family target.
- **LC_oracle: 5,600 → 32,000.** Predictive values: S3 0.9998, B2C `m = 2` 0.998, B2C `m = 4`
  0.977, group 0.975. B2C `m = 4` passes with probability 0.996 at 0.065 from R = 16,000 onward. An
  LC key costs 0.041 s in P0 and 0.057 s in my 10 smoke keys, so the raise costs about 0.4
  CPU-hours. No R can buy the pilot posterior mass above 0.075, about 1%.
- **L0_oracle: 3,200 → 12,800.** B1's predictive is 0.977 (0.968 at 9,600, 0.982 at 16,000). An
  L0 oracle key costs 0.23 to 0.27 s, so this adds about 0.7 CPU-hours. A cheaper alternative
  needs a plan amendment: B1 reads only `smd_weighted` and the null-form SE, so it could read its
  own statistic-alone group (the oracle score, `null_form` only, no redraws, a few milliseconds a
  key) at R = 20,000 or more.
- With both raises the predictive family-wise probability is about 0.95 (0.975 × 0.977 × 0.9945,
  independence assumed). L0 at 16,000 and LC at 40,000 give 0.956 for about 0.5 CPU-hours more.
- Update the design test to the new rule. The cheapest-allocation test hard-codes
  `{L0_oracle: 3,200, LC_oracle: 5,600}`, and its `TIGHT` screen at point rates would not flag B1's
  group for the right reason. Update plan 5.3 ("Declared allocation"), the module docstring table
  and p0-reading-2 to match.

### 2. Minor: S1, S2, S4 and B2 are sized at pilot rates above their exact bounds

*Location:* `measured_rates` in the pilot module, read by `_cell_pass_probability`.

On the oracle score the redraw member's p-value `(1 + k)/(B + 1)` counts ties against the finding,
so S1's size at 0.05 is at most 100/2001 = 0.04998 and S4's likewise. S2 is at most 0.025 by
Bonferroni. B2's randomization band is exact per row: `is_finding` and `band_rank` agree, ties count
against, and the score is fixed out of fold. B2 is therefore at most 0.05 across the family. P0
read S1 at 0.0547 and B2 at 0.055, which is chance (p0-reading-2 item 2). Sizing at those rates is
conservative, but it is why L0_oracle was flagged "tight" (S1 0.990, B2 0.9875). The real reason
to raise that group is B1. At their exact bounds S1, S4 and B2 pass with probability 0.9998.

*Fix:* in the sizing rule, read a theory-exact cell at `min(P0 rate, exact bound)`, and say so in
the design test's docstring. The verdict rule does not change: S1, S2, S4 or B2 red stays a code
defect.

### 3. Minor: C5's cost is an unmeasured guess; it measures about 30% higher, but the budget holds

*Location:* p0-reading-2, "Declared run: CPU estimate" (L0_flex 30 s, "not timed in P0").

Two smoke keys of L0_flex took **39 s per key** on one thread (`timing.py`, mild contention from
a concurrent test run). The IW redraw reading and two randomization balance calls are included.
At that cost C5 is 300 × 39 s ≈ 3.3 CPU-hours, not 2.5. My smoke keys reproduce the other
groups: LC 0.057 s and L0 oracle 0.225 s. The declared total is therefore about 7.5 CPU-hours.
With finding 1's raises it is about 8.6 CPU-hours (9.0 at L0 16,000 and LC 40,000), within the
plan's 12 CPU-hour budget. The repo's docstring rule quotes 30 to 120 s per default-library fit, so
a slower machine could double C5. Even at 120 s the total stays near 15 CPU-hours.

*Fix:* record the 39 s measurement in the estimate. Run C5's keys single-threaded in BLAS and
joblib per worker, so `--jobs` does not oversubscribe the gradient-boosting and forest fits. C5
is descriptive, so its cost is not a validity risk.

### 4. Minor: M1 is a liveness control of the statistic's seam, not a witness of the arm weight

*Location:* cell M1; `arm_one_mutation` in `_inverse_weight_laws.py`; plan 5.3's red-cell reading
("the arm-1 mutation must show").

The mutation changes only the observed moment, through `_observed_moment`. The redraws compute
theirs in `_drawn_statistics`, so the mutated statistic sits far outside its reference. The design
test already shows `exceedances == 0` on a single draw. M1 goes red only if the shipped reading
stops routing the observed statistic through the seam, or if the redraw reference is dead. A
consistent error in the arm weight, the same wrong weight in both the statistic and the redraws,
is invisible to every study cell. On oracle scores the redraw reference is exact for any statistic
of `(D, s)`, so S1, S2 and S4 hold. D1 is a power claim that a reweighted residual would also
meet. The witness for the weight itself is in unit tests: the exact-law arm witnesses and the
`1/s → 1/(1 − s)` mutation in `tests/unit/test_weight_calibration.py`, around lines 360 and 459.
That is the right place, and those tests pass.

*Fix:* no new cell is needed. Word M1's claim, its grid row and its red-cell reading as "the
observed statistic and its reference are separate code paths, and a mismatch is detected", and
point to the unit witnesses for the weight.

### 5. Minor: B1 has no failure accounting, so one lost L0_oracle fit makes it unaccountable

*Location:* `_rules()` in the properties module (`pf.unaccountable_clause` for B1).

The rate cells impute lost fits exactly through candidate sets. B1 reads "failures not
accountable" after a single fitting failure among its fits. Oracle fits essentially never fail
(P0 lost none of 1,000), so the risk is small. At 12,800 fits (finding 1) the exposure grows.

*Fix:* confirm what verdict "not accountable" publishes. If it publishes red, consider a
conservative imputation. For example, read B1 over both extreme completions of the lost fits'
SMDs (±10 SE) and pass only if both pass. Otherwise state in the plan that a lost oracle fit stops
B1.

### 6. Nit: p0-reading-2 contradicts itself on the LC allocation

"What was surprising" item 3 says LC_oracle is raised to 4,800 (0.962). The allocation section
and the code say 5,600. Correct item 3, and update it again after finding 1.

### 7. Nit: S1N's R = 40,000 is more than its gate needs

At P0's 0.0128, R = 10,000 already passes with probability 0.993. R = 40,000 is what the plan set,
for 0.991 at the admission edge. It costs about 0.5 CPU-hours, against 0.12 at 10,000. Keep it
unless the project's compute is tight. If it is, the plan's admission-edge argument would need
restating at the smaller R.

### 8. Nit: the primary phase uses one integer as both the draw seed and the fit's `random_state`

`_primary_fit` passes `replicate_seed(STUDY, scenario, index)` as the fit seed, the same value
`draw_replicate` draws from. With an oracle learner the folds do not matter, so nothing changes.
Derive it from `stream_seed(STUDY, "fit", ...)`, as the property keys do, for hygiene.

## Checked and sound

- **Laws.**
  - L0, LW and LC (oracle) have the calibration null true by construction. For LC the oracle is
    the marginal over `b_c`: Gauss-Hermite with 40 nodes, checked against Monte Carlo in the
    design test. The within-cluster dependence is real.
  - L1 is genuinely miscalibrated in the low-score groups: population gap 1.57 against the ≥ 0.25
    target, and the lowest group has the largest `|z|` in 0.998 of fits.
  - On L2 the `W1*W2` row is genuinely imbalanced under the main-terms score (computed power
    0.901, measured 0.89).
  - On F1 and B2L the logistic model is correctly specified, so their nulls hold up to estimation
    (rates 0.008 and 0.026).
- **S1, S2, S4 and B2 are exact on the oracle score.** The redraw member is a Monte Carlo test with
  ties counted against. The groups read the score and weights only (`groups()`), and so does the
  null variance. The redraw seed comes from the fit stream, independent of `D`. The balance band
  ranks agree with `is_finding`.
- **S3c can show its target failure.** `nocross_p` is the shipped grouping and diagonal with every
  within-cluster term dropped, referred to the chi-square. P0 measured 0.2035 (lower bound 0.183)
  against S3's 0.0545. A shipped member without the cross term would read near 0.20 and fail S3's
  0.075 ceiling with certainty at any R in play.
- **The B2N control can show its target failure.** Centring at 0 on the bound-0.05 fit rejects at
  0.9825 against the 0.50 floor. If the shipped centre were 0, B2N's bound cell would read about
  0.98 and fail. B2N reaches `normal_large` through the patched cap, and the reference is
  asserted.
- **S1N.**
  - The admission is correct: 128 of 10,000, 99% upper bound 0.015666 ≤ 0.01875, so the gated
    form at R = 40,000. It matches `S1N_ADMISSION`, `_LARGE_CALL_FORM = "gated"` and
    `_LARGE_CALL_RATE = 0.0128`.
  - Pass probability: 1.000 at 0.0128, 0.97 at 0.016, and 0.9997 predictive.
  - The reading asserts `chi_square_large` and patches the form to read the p-value.
- **No vacuous cells.** Every gated cell has a nonzero quantity to measure. M1 is a liveness control
  (finding 4). The C cells are readings with records behind them.
- **Seeds, shards and resume.**
  - Sample seeds are distinct across the declared run, the pilot, the smokes and the primaries
    (design test). The fit, balance and redraw seeds use separate `stream_seed` labels. No
    declared stream is a pilot or smoke stream.
  - Shards are contiguous per group, disjoint and covering, with the primary phase on the last
    shard. The checkpoints are one per key and are tested. Seeds depend on the key alone, so a
    resume or a different split changes no row.
- **CPU.** P0's timings and my smoke keys agree for the n = 2000 groups and the large group. The
  estimate is about 7.5 CPU-hours as declared and about 8.6 after finding 1, within the 12-hour
  budget.

## What to change before the run (summary)

1. LC_oracle to 32,000 and L0_oracle to 12,800, or B1 on a statistic-alone group. Use a sizing
   rule that is predictive (or upper-rate) and reads theory-exact cells at their bound. Update the
   design test, plan 5.3 and p0-reading-2 to match.
2. Restate M1's claim. Record C5's measured cost. Decide how B1 accounts for a lost fit.

## Remediation

At cleverly-tmle `0fbc261c74` (on `db6792a080`). Plan rev 13.3 and `p0-reading-2.md` are updated in this repository and not committed.

| finding | action | commit |
| --- | --- | --- |
| 1 (major) | Sizing averages each gated cell's pass probability over the pilot: the exact beta-binomial mass under the Jeffreys posterior of its P0 count, and for B1 the average over `N(0.9947, 0.0223^2)`. The family-wise product must be at least 0.95 (`FAMILY_PASS`, `predictive_pass_probability`, `ratio_predictive_pass_probability`, `sizing_pass_probability`). L0_oracle is 16,000 and LC_oracle 40,000, product 0.952. Allocations with the fewest keys that meet 0.95 sit at 0.9500 to 0.9504 (18,800 and 31,600; 16,000 and 36,000), so 16,000 and 40,000 was kept for its 0.002 margin. With 120 quadrature nodes, as in `pp2.py`, the averaged product reads about 0.003 high, so the code uses the exact form. The design test asserts the product, keeps a control that {3,200, 5,600} reads 0.68, and checks the counts. B1 stays on L0_oracle. | `0fbc261c74` |
| 2 | `EXACT_LIMITS` in the study module: S1 and S4 at 100/2001, S2 at 50/2001, B2 at 0.05. Sizing reads `min(P0 rate, limit)`, and a test ties the limits to `_IW_MIN_DRAWS`. | `0fbc261c74` |
| 3 | `fit` runs the default library under `threadpool_limits(1)`. The declared run already refuses unless every thread variable is 1. CPU estimate: 39 s per C5 key, 9.0 CPU-hours in total. | `0fbc261c74` |
| 4 | M1 is restated as a control of the seam between the statistic and its reference: in the study docstring, the comment on M1, the plan 5.3 row and its red-cell reading. The arm-weight unit witnesses are named. | `0fbc261c74` |
| 5 | "failures not accountable" publishes red (method-benchmarking, "Rule per family"). B1 now uses the shared SE-ratio candidate set (`pf.se_ratio_sets`) with its own bootstrap seed, and passes only if every fill passes. It is removed from the registry of clauses that are not accountable, and a test shows 1 lost fit passing and 40 lost fits failing a fill. | `0fbc261c74` |
| 6 | p0-reading-2 item 3 and the allocation section are rewritten. | plans, not committed |
| 7 | S1N stays at 40,000. | none |
| 8 | Left as is: with the oracle learner the folds do not matter. | none |
| new | SciPy's inverse incomplete beta returns isolated wrong quantiles, for example `beta.ppf(0.99, 1000, 20201) = 0.125` against 0.0506 (scipy 1.18). This broke the monotone pass set of S1 at R = 21,200. `upper_bound` and `lower_bound` now check each quantile against `beta.cdf` and re-solve it with `brentq` where it misses, and a test pins this. The shared `property_verdicts.py`, `inference.py` and `interval_audit.py` still call `beta.ppf` directly; that exposure across studies is not fixed here. | `0fbc261c74` |

## Repeat review

Reviewed at cleverly-tmle `2460157251`, which adds `0fbc261c74` and `2460157251` on top of
`db6792a080`, with plan rev 13.3. Targeted tests passed:
`tests/unit/test_inverse_weight_calibration_design.py`, `tests/unit/test_weight_calibration.py`
and `tests/unit/test_method_evidence.py::TestDeclaredRules`, 132 tests. My scratch scripts are
`/tmp/claude-0/review/rep.py` and `ppfscan.py`.

### Verdict: ready to run

Every finding of the first review is fixed or answered. I recomputed the sizing independently
and get the committed result. The new code has no bugs that affect a verdict. The notes below
are nits that do not block the run.

### Verification of each fix

- **Finding 1 (sizing).** I recomputed it without using the study's bound or beta-binomial code:
  - For each gated cell I rebuilt the passing counts from the binomial dual of Clopper-Pearson.
    A ceiling passes when `P(Bin(R, b) ≤ k) ≤ 0.01`, a floor when `P(Bin(R, b) ≥ k) ≤ 0.01`. Every
    cell at its declared R gives exactly the set `_passing` gives.
  - I averaged the exact binomial pass probability over 20,000 equal-mass nodes of each Jeffreys
    posterior, and B1's over N(0.9947, 0.0223²).
  - Results: B2C `m = 4` 0.9804, B3 0.9954, B2C `m = 2` 0.9973, S3 0.9989, S1N 0.9993, and every
    other cell at least 0.9993. B1 is 0.98157.
  - The product is **0.95214**, the same as the committed value to five digits. Each cell agrees
    with `sizing_pass_probability` to within 1e-5.
  - The product treats cells as independent. S3 and both B2C cells read the same LC fits and
    correlate positively, so the true joint probability is at least this. The 0.002 margin is
    therefore conservative, not fragile.
  - The k-of-n pilot counts are derived from `PILOT_SOURCE`, and a test checks that they are
    whole numbers. The groups match `pilot.measured_rates`.
- **Finding 2 (theory-exact cells).** `EXACT_LIMITS` is correct:
  - S1 and S4: 100/2001. The p-value `(1 + k)/(B + 1)` at B = `_IW_MIN_DRAWS` = 2000 counts ties
    against the finding.
  - S2: 50/2001, by Bonferroni over the two members at 25/2001 each.
  - B2: 0.05. `is_finding` and `band_rank` agree, and ties count against.
  - A test ties the limits to `_IW_MIN_DRAWS`. The limits are used in sizing only and never in a
    verdict.
- **Finding 3 (C5).** `threadpool_limits(1)` now wraps only the default-library fit. The estimate
  of 9.0 CPU-hours checks out:
  - L0_oracle: 16,000 keys × 0.23 to 0.27 s ≈ 1.1 CPU-hours.
  - LC_oracle: 40,000 keys × 0.041 to 0.057 s ≈ 0.5 CPU-hours.
  - C5: 300 keys × 39 s ≈ 3.3 CPU-hours.
  - The other groups are unchanged.
- **Finding 4 (M1).** M1 is now stated as a control of the seam between the statistic and its
  reference, in the docstring, the code comment and the plan. The unit tests that witness the arm
  weight are named, and they exist and pass.
- **Finding 5 (B1 lost fits).** B1's clause is now an ordinary accountable `pf.Clause`.
  - Its candidates are the shared `se_ratio_sets` (RM39a2), each judged by B1's own bootstrap and
    seed. B1 passes only if every fill passes.
  - **The shared-test edit is right and does not game the validation.**
    `test_only_the_stated_clauses_are_not_accountable` checks
    `found <= NOT_ACCOUNTABLE_CLAUSES`, a subset. The entry did not have to go for the suite to
    pass. Removing it tightens the registry. The reason it gave ("a lost fit has no candidate
    estimate and standard error") is no longer true. Left in place, it would let a future revert
    of B1 to not accountable pass silently.
  - The fill rule is conservative. A lost fit gets the survivors' extreme SMDs with their minimum
    SE, or their mean SMD with their maximum SE. At R = 16,000, B1's 99% bootstrap interval
    reaches about 0.98, against a band edge of 0.93. That margin absorbs anything up to the 1%
    failure bound, and a test shows that 40 losses out of 2,000 do fail a fill.
- **New fix: SciPy's beta quantile.** I reproduced the bug: `beta.ppf(0.99, 1000, 20201)` returns
  0.12505 under SciPy 1.18.1. The guarded value, 0.0506172, satisfies `beta.cdf = 0.99`. The
  guard is sound:
  - Only valid `a, b > 0` are checked.
  - `brentq` on [0, 1] always has a sign change.
  - An absolute CDF tolerance of 1e-7 means a quantile error near 1e-10 at these densities.
  - Values with `a = 0` or `b = 0` stay masked by the `k ≤ 0` and `k ≥ R` branches.

  I scanned every k at R = 1,000, 2,000, 3,200, 5,000, 16,000 and 40,000 for the 0.99, 0.01, 0.975
  and 0.025 quantiles. `beta.ppf` misses none of them. So the declared verdicts would not have been
  affected, and the shared modules that still call `beta.ppf` publish correct intervals for this
  study. The guard protects the sizing searches, which is where the bug was found at
  R = 21,200.
- **New code: `pass_probabilities`.** It enforces contiguous passing counts, so a gap stops the
  computation instead of being summed silently. `binom.cdf(first - 1)` is 0 when `first = 0`.
  `lru_cache` on the frozen `Cell` keys on every field, so the design test's look-alike S1N cell
  does not collide with the declared one.
- **Findings 6 to 8.** Accepted as answered.

### Nits (do not block the run)

1. **Size of the committed property-replicates artifact.** The raised counts give about 360,000
   property rows: about 200,000 from LC_oracle (5 cells), 80,000 from L0_oracle and 40,000 from
   S1N. Each row repeats the key's roughly 75 `record_*` side columns. The parquet will probably
   be in the tens of megabytes, and could exceed the largest existing one
   (`few_cluster_floor_tmle`, 90 MB). Check its size after the merge, before committing. If it is
   too large, a later change can keep the side columns on each group's first cell only, which is
   all `fit_records` reads. That change moves no verdict.
2. **The SE-ratio candidate set covers the point ratio, not the bootstrap interval.** It is proven
   to hold both extremes of the point ratio. It is not proven to hold both extremes of the
   bootstrap interval's endpoints. The vertex fills widen the resampling spread as well, so they
   are also adverse for the interval. Given B1's margin at R = 16,000, this is a theoretical gap
   only. It is shared with the other studies that use RM39a2's set.
3. **SciPy exposure in shared code (outside this row).** `property_verdicts.py`, `inference.py`
   and `interval_audit.py` still call `beta.ppf` directly. This study's R values are clean
   (scan above), but other studies with R near 20,000 are not checked. It is worth a roadmap
   note.
