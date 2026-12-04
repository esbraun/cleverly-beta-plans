# X132 Part A plan review 1

**Verdict: amend then implement.**

Plan read: `rows/X132/plan.md` rev 1 at plans commit `74f13034` (identical to `e945a5b9` for
`rows/X132/`: `git diff 74f13034 HEAD -- rows/X132` is empty). Code read at cleverly-tmle
`475340fe`. Source read first-hand: arXiv 2411.06342v3 (PMLR 275 header on page 1).

Counts: **0 blocker, 4 major, 9 minor, 2 nit.**

Scratch scripts behind every number below are in `rows/X132/review1/` (kept because this
review cites them). Each was run with `/home/user/cleverly-tmle/.venv/bin/python <script> [args]`.

## Verified plan claims

| claim | verdict |
| --- | --- |
| `_CALIBRATION_BINS = 10` at `nuisance.py:95`; `CALIBRATION_FAMILY_ALPHA = 0.05` at `:165`; `_critical_value` at `:339` | confirmed |
| z values 2.2414 / 2.3940 / 2.4977 / 2.6383 for m = 2 / 3 / 4 / 6 | confirmed (`pp.py`: `m 2 z 2.2414`, `m 3 z 2.394`, `m 4 z 2.4977`, `m 6 z 2.6383`) |
| `_calibration_parts`/`_calibration_finding` `:349-406`, `NuisanceDiagnostics` `:529`, `_working_mechanism` `:744`, `_calibration_tested` `:764-786`, `_findings` `:800`, `nuisance_diagnostics` `:1024`, binary/K-arm propensity reports `:1096-1134` | confirmed |
| slope docstring: population slope of a logistic MLE limit is 1, noise puts a correct model's slope below 1 (`nuisance.py:28-31`) | confirmed |
| `_at_realised_treatment` (`nuisance.py:918-937`) reads arm 0's column for arms outside {0, 1}, and says so | confirmed, and the defect is real (finding list, check 4) |
| `missingness_at_realised_arm` at `_nuisance.py:992-1019`; `Propensity.arm` `:265`; `KnownPropensity` `:328`; untruncated storage `:179-186`, `:717-735`; `Truncation.fraction` `:162-176`; `treatment_partner` `:753-757`; `tilt_missingness` `:766-773`; `intermediate_density` z / 1 − z `:1055-1068` | confirmed |
| predictions clipped to [0, 1] (`_nuisance.py:2939-2957`) | confirmed (`clip=(0.0, 1.0)` at `:2951`) |
| `covariate_balance` reach `balance.py:438-755`, first draw `:636`, comparisons `:670-707`, spread `:708-716`, `_refuse_sequential` `:757-773`, `BalanceRow` `:42`, `CovariateBalance` `:82`, `_covariate_columns` `:284`, `_representer_balance` `:310` | confirmed |
| `influence_variance` at `inference/cluster.py:136` | confirmed; but it already divides by n (finding 1) |
| `moment_means` empirical sandwich `_density_checks.py:655-687` | confirmed |
| `_learner_refusals.py:27-39` redirects; `_calibration_check` `:673-730`; vocabulary `:1577`, `:1606`; `_nuisance_summary` `:137`, `:243`, `:368`; `plotting/_weights.py:686`; `_summary/_balance.py:55`, `:150`; `assessment.py:4161`, `:5206`; `KINDS` `_capability_sweep_support.py:3739`; docs_map area `:623-639` | confirmed |
| CTMLE selection by CV risk on all rows, then the chosen path's predictions replace the propensity (`ctmle.py:2877-2903`) | confirmed |
| DRTMLE, TMLE with the same seed and learners store the identical propensity (test 17's premise) | confirmed (`dr.py`: `max |g_TMLE - g_DRTMLE stored| 0.0`); see finding 5 for what that implies |
| folds keep clusters whole (2.4's conditional argument with clusters) | confirmed (`learners/crossfit.py:9`, `groups=data.cluster` throughout `_nuisance.py`) |
| slope study reads `len(report._calibration_tested)` and filters findings on "calibration slope" (`calibration_slope_warning.py:357-380`); 10,000 per property cell (`_properties.py:44`); 5 warning + 2 power laws (`:119-126`); primaries use 1.959964 | confirmed; but the plan keeps `_calibration_tested` unchanged, so the study's count no longer is the family size (finding 2) |
| source sec. 2.2 first display, the iff with `gamma_0`, eq. (1), eq. (2) and the overlap remark, "for each a0" | confirmed, first-hand (`p.txt` lines 196-253) |
| source sec. 3.1 C1-C4 and Theorem 1, `(1/J) Σ_j CAL(alpha*_{n,j}) = O_p(n^{-2/3})` for IC-IPW | confirmed (`p.txt` lines 431-470) |
| X131 rev 8 sec. 2.2-2.3: estimated-curve null, null-centred Wald with merged groups, conservative under an efficient correct fit | confirmed |
| prototype many-covariate rate 0.17 | reproduced (`sim_cf.py 1000 20 300 5`: `cf arm1,arm0: [0.177 0.17]`), but on a different design from C3/LH (finding 6) |
| pass probabilities S1, S2, F1, D1, M1, S3c, B2, B3 and the products 0.95 / 0.90 | recomputed, confirmed (`pp.py`: S1 0.9998 @0.05, 0.9875 @0.055; S2 1.0 @0.025, 0.9998 @0.03; F1 1.0 @0.01, 0.9867 @0.03; D1 1.0 @0.88, 0.9635 @0.85; S3c 1.0 @0.15; product 0.9493 nominal, 0.9147 with S1/S3/S4 at 0.055; S1 at R = 2,400 and 0.055: 0.949) |
| P0-b can pass on L1 and can fail | confirmed (`p0b.py`: lowest merged group = deciles 0-1, `E[pi0/s − 1]` 2.935 and 0.232 by decile, so about 1.58 against the 0.25 floor; the middle groups sit near −0.18) |
| LC null form keeps size, PSD failures rare | confirmed (`lc.py 1 7 1000`: notPSD 0.000, size 0.054; `lc.py 2 7 1000`: notPSD 0.000, size 0.048) |
| the linear-remainder verdict (no term) | confirmed: the target is defined on the fitted score itself; no reduced regression on an estimated index, no swap to `pi_0` |

## Findings

### 1. major: the balance standard error divides by sqrt(n) twice

Evidence. Plan 2.7: `se = sqrt(influence_variance(IF_SMD, cluster)) / sqrt(n)`, with `IF_SMD` an
O(1) per-row influence curve (`phi_G,i = n omega_i G_i (X_i − mu_G) / Σ omega G`).
`influence_variance` (`inference/cluster.py:136-169`) already returns `var(ic)/n` unclustered and
`C var(cluster sums)/n^2` clustered, that is, the variance of the estimator. As written the SE is
too small by a factor `sqrt(n)` (about 45 at n = 2,000). Test 22 checks the IF only, so it does
not catch it; B1 would, after the declared run.

Remediation. `se = sqrt(influence_variance(IF_SMD, cluster))`. Add a unit check that the
unclustered `se` equals `std(IF_SMD, ddof=1)/sqrt(n)` on a fixed array, and pin it against the
numerical-derivative IF of test 22.

### 2. major: every consumer of `len(_calibration_tested)` as the family size must move to `_family_size`; the plan names one

Evidence. The plan keeps `_calibration_tested` "unchanged" (2.8) and adds `_family_size`. Three
readers that treat its length as the family size are not in section 3:

- `src/cleverly/validation/_nuisance_summary.py:197`: `tested = len(check._calibration_tested)`
  feeds `CALIBRATION_RULE`'s printed level and model count. After the change the summary would
  print "97.5%" and "2 models" while the finding uses 98.75% over 4.
- `tests/studies/calibration_slope_warning.py:364` (`read`) and `:381-383` (`rule_covers`): the
  regenerated property cells' `covered` column would be computed at the old critical value while
  `rejected` (the finding) uses the new one. Section 1.1 item 6 says the study "reads the family
  size (`len(report._calibration_tested)`)", which is no longer true under the plan's own design.
- `tests/unit/test_post_fit_assessment_battery.py:1717`: `_critical_value(len(nuisance._calibration_tested))`.

`_learner_assessment.py:677-684` is in the plan; the others are not
(`grep -rn "_calibration_tested" src tests`).

Remediation. List all four in section 3 and 5.4; edit `read()` to record `report._family_size`
before the regeneration; add a unit witness that the summary's printed level equals
`_level_label(_family_size)` on a fit with inverse-weight members (it fails with the old count).

### 3. major: the balance intervals read the clipped weights, and the plan's null statement for them fails where the bound binds

Evidence. `covariate_balance` builds its weights from `propensity.truncate(limits)` with
`config.g_bounds` (`balance.py:636-645`). Plan 2.7 says "under the null `pi_hat = pi_0` both Hajek
means converge to `E[X]` and the SMD to 0, so an interval that excludes 0 is a finding against the
null". With a binding bound the clipped-weight SMD's target is not 0 under a correct score (the
same identity 2.10 uses: `E[D/l − 1 | s] = s/l − 1 ≠ 0`). The plan handles the clip for the
inverse-weight test (2.10, test 14) and is silent for the balance intervals, although the scope's
clip rule (check 11d) covers "the test". Size: `clip.py` (N = 4·10^6, auto bound
`5/(sqrt(n) log n)` = 0.0147 at n = 2,000): L0 clips 0.23% of rows, bias/SE 0.007 to 0.011; L1
clips 1.11%, bias/SE 0.10 to 0.13. Small at the auto bound, but it grows like `sqrt(n)` under a
fixed user bound (`g_bounds=(0.025, 0.975)`, say), and the finding would then name the clip, not
the learner.

Remediation. State in 2.7 that the interval is for the printed (clipped) SMD. On a fit whose bound
moves any row, print the clip share and the 2.10 sentence in the balance note and in
`IW_CANNOT_SHOW`, and say a finding there may come from the bound. Add an exact-law unit witness
where a binding bound moves the population SMD off 0 under a correct score, with a mutation that
drops the clip and gets 0. (Alternatively compute the interval on unclipped weights. That would
interval a number the table does not print, so the note route is preferable.)

### 4. major: the balance intervals have no evidence on learned scores, the case users run

Evidence. B1 and B2 read oracle fits (S1's), and B3 reads detection. The grid row "point balance
intervals" would be registered with no false-alarm reading on a learned correct score. The plan
relies on 2.4's projection argument "with `phi` in place of `x`" for conservativeness. That holds
for an efficient correct parametric fit, but 2.4 itself shows the many-covariate direction goes
the other way. The inverse-weight test got F1 (gated) and C3 (descriptive) for this reason; the
balance intervals got neither.

Remediation. Add B2L: on F1's fits (L0 logistic, already run), the rate at which any `W1`, `W2`
interval excludes 0, gated at the same ceiling as B2 (upper bound ≤ 0.075, R = 2,000: pass
probability 1.000 at 0.05 by `pp.py`'s function). Read the same rate on LH's fits as descriptive
(C3b) and have the docs quote it. Both reuse fits the study already makes, so they cost nothing.

### 5. minor: on `DRTMLE` with its default guard, the member reads the initial learner, not the weights the clever covariate divided by

Evidence. `DRTMLE`'s default `guard=GUARDS` (`drtmle.py:777`) includes `"Q"`, which "adds equation
(9), which fluctuates `g`" (`drtmle.py:234-237`; `KnownPropensity`'s docstring, `_nuisance.py:339-341`).
The stored `nuisance.propensity` is the initial out-of-fold fit (`dr.py`: identical to `TMLE`'s).
Sections 1.2 and 2.4 say the test reads "what the clever covariate divided by". For `DRTMLE-Q`
that is the fluctuated `g*`.

Remediation. Say in 2.4 and in the docs that on `DRTMLE` the member and the balance table read
the initial out-of-fold mechanism (the user's learner), which the `"Q"` guard then fluctuates.
That is the right object for a learner tool. Keep test 17's equality.

### 6. minor: the 0.17 figure is not C3's design, and on the declared LH law the rate is far lower

Evidence. 2.4, 2.12 and C3 quote "0.17 at n = 1000 with 4 informative and 16 null covariates".
That comes from `prototype/sim_cf.py` (5 folds, n = 1,000, `beta = (0.8, −0.6, 0.5, 0.4, 0...)`,
unmerged df 10), reproduced: `sim_cf.py 1000 20 300 5` gives `[0.177 0.17]`. LH as declared is
n = 2,000, ten folds, `W1, W2` at 0.8 plus 16 nulls. `lh.py 2000 300 11 16` gives arm 1 at
0.05: 0.053, and any arm at the shipped 0.0125: 0.030. The p = 2 control (`lh.py 2000 300 12 0`)
gives 0.013 and 0.000.

Remediation. Drop the 0.17 from C3's row and from the docs narrative; P0 records LH's rate at the
member level and the shipped rule, and the docs quote that. The qualitative claim stays true
(the rate rises with p/n), and the cannot-show sentence can say so without a number from another
design.

### 7. minor: the family size depends on the labels through `IW_NOT_PSD`

Evidence. 2.8 counts in `m` only members "tested (not omitted)". `IW_NOT_PSD` reads the
empirical within-cluster cross products, so whether a member counts depends on the labels, and
with it every other member's critical value. It never fired in `lc.py` (0 of 2,000), so the
effect is small, but the rule is wrong in kind. `IW_TOO_FEW` and `IW_FEW_CLUSTERS` are label-free
and fine.

Remediation. Count a member in `m` whenever its label-free eligibility holds (out of fold or
declared, ≥ 40 clusters, a group forms). A non-PSD member is then "tested, no finding, reason
printed".

### 8. minor: the docs and notebook list is incomplete

Evidence (`grep -rln "covariate_balance\|nuisance_models\|calibration slope" docs/`, then reading
each hit):

- `docs/technical-reference/scope-and-refusals.md`: the new refusal records of
  `inverse_weight_calibration` and the balance-interval notes.
- `docs/user-guide/assessment.md:322`: the example finding prints "97.5% interval", which becomes
  98.8% at m = 4 (the plan cites only `:265-290`).
- `docs/technical-reference/riesz-tmle.md:233` (direct Riesz balance now carries the redirect
  note), `adaptive-iptw.md` (capability table: the new omission and note),
  `dr-tmle/diagnostics.md`, `method-evidence/index.md` (the new study).
- Notebooks whose printed slope text changes: `cross-fitting.ipynb` and `point-treatment-tmle.ipynb`
  ("97.5% interval ..."), `learner-choice.ipynb` ("calibration: 2 tested model(s), Bonferroni
  family"). Point-fit `covariate_balance` tables that gain interval columns:
  `twins-causal-inference.ipynb` and `randomized-pilot.ipynb`.
- Tests with pinned text: `tests/unit/summary_fixtures/balance.py`,
  `tests/unit/tutorial_semantics/collaborative_tmle.py`.
- `covariate_balance`'s own docstring ("The result is descriptive: it has no interval or test",
  `balance.py:494-496`).

Remediation. Add these to section 7 and to the slow-cell list in section 4. `docs_impact` stays
the backstop.

### 9. minor: the realised-arm accessor reads 0 at rows it cannot match, and the s = 0 rule would turn that into a p = 0 finding

Evidence. `missingness_at_realised_arm` (`_nuisance.py:1014-1019`) leaves 0.0 at any row whose
treatment matches no arm (an unrecorded treatment). Plan 2.2 makes a row at `s = 0` with `D = 1` a
certain contradiction with `p = 0`. Missingness is masked to recorded rows (1.1), but the
intermediate report passes no mask today (`nuisance.py:1155-1166`), and the plan's new
`intermediate_at_realised_arm` inherits the pattern. Separately, the `_at_realised_treatment` fix
must keep its `not data.has_arms` branch: on a `policies=` fit column 0 *is* the row's own dose
(`nuisance.py:925-927`), and `missingness_at_realised_arm` would read zeros there.

Remediation. Apply the recorded-treatment mask to every member that reads a realised arm, and
have the accessor return NaN rather than 0 at unmatched rows. Keep the policies branch. Add a
witness (test 7 or 9) on a missing-treatment fit that no unrecorded row reaches the contradiction
count.

Check 4 (the defect itself) is real: `k3.py` (K = 3, arm 2 recorded at 0.3): on arm-2 rows,
`_at_realised_treatment` reads a mean of 0.888 against the realised 0.316 and an observed rate of
0.313; the shipped missingness slope is −2.121 (SE 0.174). The fix as planned is right.

### 10. minor: `functions=` is under-specified

Evidence. 2.7 says "a callable of the covariate frame returning one finite value per row". It
does not say which frame (the raw columns, or the encoded `data.covariates` with its level
names), whether the callable sees all rows or only the recorded ones, or what happens on a fit
over time (`balance_over_time` takes no `functions=`) and on fits whose interval columns are empty
(are the rows added untested?).

Remediation. Specify a frame of the adjustment columns as named, over all rows, with the
recorded mask applied after the call. Raise `ValueError` on a fit over time, as `estimand=` does
(`balance.py:605-609`). Add the rows with empty interval columns where intervals are not covered.
Test each case.

### 11. minor: red-cell readings and floor rule are incomplete or inconsistent

Evidence. 5.3's red-cell list has no reading for S2 (the shipped-rule size) or M1 (the mutation
fails to fail). 5.2 P0-d says "if 10 fails, 20, and P0 repeats", while Q4 says "a floor of 20
would need" a plan revision.

Remediation. Declare S2 with S1's reading, and M1 red as a code or design defect (the mutation
must show), fixed before any fresh declaration. Make P0-d stop at 10 with a plan revision for
20, matching Q4.

### 12. minor: `balance_over_time` routing is coarser than the scope's parts

Evidence. The scope says tested balance gives `covariate_balance` and `balance_over_time` an
interval on TMLE fits. The plan routes `balance_over_time` to Part B (1.3, roadmap row B). But
`balance_over_time` also serves `ContinuousSurvivalResult` (`_over_time`, `balance.py:796-801`), whose family
(`continuous_survival`) the scope puts in Part C.

Remediation. Route `balance_over_time` on longitudinal fits to Part B and on continuous-time
survival fits to Part C, in 1.3, section 6's row and the roadmap's Part B and C lines.

### 13. minor: B1's pass probability is copied from the generic sizing line

Evidence. B1 cites "0.95 at 2,400, `guide/studies.md` Sizing". The inverse-weighted SMD's IF is
heavy-tailed (weights to about 1/0.0147 on L0), so the bootstrap spread of its SE ratio is wider
than a typical estimator's. The guide says "never copy R from a sibling" and to compute the pass
probability in the design test.

Remediation. Have the design test compute B1's pass probability from P0-g's dispersion of the
`W1` SE ratio (1,000 fits) at R = 3,200, and raise R if it falls below 0.90.

### 14. nit: P0-e will escalate from its start value

`lc.py`: with the cross term dropped, rejection at 0.05 is 0.097 at `σ_b = 1` and 0.183 at
`σ_b = 2` (1,000 draws each). The 15% gate fails at the start value and needs about two
escalation steps. Starting at `σ_b = 2` saves a P0 round. The gate can fail, so it is sound.

### 15. nit: S4 cannot see the weighted approximation

S4 runs on oracle scores, where 2.3's diagonal term is exact with any weights. The cell checks
the code's weighted arithmetic, not the "calibration alone" approximation that Q3 discusses. Say
so in the cell's description.

## Answers to the checks

- **Theory (check 2).** The tested moment, its null, the Pearson-diagonal-plus-empirical-cross
  variance, and the Wald on the pseudo-inverse are valid under the null of each fold's score being
  calibrated on the groups. Unweighted, `Var(D/s − 1 | s) = (1 − s)/s` holds under calibration
  alone. With weights, the diagonal's error is exactly `E[w^2 (pi_0 − s)(1 − 2s)/s^2 | s]`, as the
  plan says (derivation: `E[(D/s − 1)^2 | W] = pi_0 (1 − 2s)/s^2 + 1`). The cross-fitting argument
  is standard, given folds that keep clusters whole (confirmed). The efficient-parametric
  projection argument is right: the fold average of `theta_hat_k − theta_0` is the full-sample IF
  mean to first order, and `∇E[x] = −E[x · score]` follows from differentiating
  `E_theta[x(O; theta)] = 0`. The Cauchy-Schwarz noncentrality comparison and its equality cases
  are right. The delta-method IF of the weighted SMD (Hajek means, spread arms, the
  `−SMD · IF_s / s_X` term) is right given fixed fitted weights, apart from finding 1's SE and
  finding 3's clip. The fitted score's estimation matters only through the conditional target
  (finding 4). The linear-remainder verdict is no finding.
- **Sources (check 3).** No finding.
- **Scope and CTMLE (check 4).** Every step is standard (finite partition, Wald, delta method,
  cluster as unit). A selected collaborative mechanism gets descriptive numbers only; that is
  right under the natural-extension rule (data-adaptive selection) and matches the slope.
  `_at_realised_treatment` defect: real; the fix is right (finding 9 for its edges).
- **Tests (check 5).** The witnesses cover arm column, denominator, realised arm, intermediate
  level, mask, cluster term, spread term, first draw and family. Missing: the clip-moves-the-SMD
  witness (finding 3), the summary-level witness (finding 2) and the SE formula pin (finding 1).
- **Studies (check 6).** Pass probabilities recomputed and confirmed. P0 gates can fail (P0-b
  computed, P0-e simulated). Regenerating the slope cells is necessary (the rule's critical value
  moves on every fit) and scoped right once `read()` reads `_family_size` (finding 2); the
  primaries are untouched (`cleverly_rows` uses `TWO_SIDED`).
- **Plots and assessment (check 7).** The table answers every surface. The named result fields
  match the code that would change (`BalanceRow` and `CovariateBalance` are frozen dataclasses
  without defaults on the existing fields, so the three new `BalanceRow` fields need defaults or
  must be set at both construction sites, `balance.py:729` and `_representer_balance` (`:371`)). No sweep
  kind or matrix entry changes. No finding beyond 10.
- **Docs (check 8).** Finding 8.
- **Nuisance standard (check 10).** No finding. (1) No learner is shipped. The studies declare an
  oracle learner that returns `pi_0`, an unpenalized main-terms logistic (correct on L0, LW and
  LH, misspecified on L1 and L2) and the known outcome regression. All three are a study's
  declared learners. (2) No rule reads a learner class or settings: `IW_SELECTED` reads the C-TMLE
  strategy (an estimator part), `IW_IN_SAMPLE` reads the folds and `IW_FEW_CLUSTERS` the cluster
  count. (3) F1 gates the tool's false alarm on a correct arm, which `guide/studies.md` allows. LH
  is descriptive. (4) The roadmap's definition of done and section 7 lead with the user's
  ownership of the learners.
- **Row checks (check 11).** (a) Routed to later parts, consistent with the scope, but split it
  per finding 12. (b) First draw: best on merits. Pooling loses the exact null variance, one
  member per draw inflates the family for dependent draws, and the plan honestly declines a
  p-value merge it has not read. (c) Yes: 1.2's last paragraph tests the declaration on every fit
  and says so. (d) Confirmed for the inverse-weight test; not addressed for the balance intervals
  (finding 3). (e) The reading is right: conditional on the training folds, a noisy correct fit's
  weights really are miscalibrated, so the finding is true about the fitted weights. It is not a
  design problem at the declared LH size: 3% under the shipped rule (finding 6). The framing is
  acceptable because the finding text and `IW_CANNOT_SHOW` say a correct many-covariate learner
  can trigger it, as the slope's finding already does. The docs should quote the measured rate,
  not 0.17.

## Answers to the plan's open questions (section 9)

1. CTMLE: agree. Descriptive numbers on a selected mechanism, C-TMLE0 and the missingness and
   intermediate models in the family. Relay to Eric as planned.
2. Two families: agree. A family fixed by one call's output is the right unit.
3. Weighted data: agree with the null form. Finding 15 is about what S4 can show.
4. Floor: agree that P0 chooses 5 or 10. Make 5.2 match (finding 11).
5. Few clusters: agree with 40. `lc.py` at 200 clusters shows the form holds size with no PSD
   failures.
6. Sampling and replicate designs: agree. This matches X130's `SAMPLING_DESIGN_CONDITION`
   (`_learner_refusals.py`).
7. EP: agree. Refuse with `IMPLEMENTATION_GAP` naming X132.

## Remediation (rev 2)

| finding | adopted or rejected | section changed | reason for rejection |
| --- | --- | --- | --- |
| 1 | adopted | 2.7 (`se` without the second division), 4 (test 28) | - |
| 2 | adopted | 1.1 item 6, 3 (`_nuisance_summary.py:197`, `calibration_slope_warning.py:364`/`:381-383`, `test_post_fit_assessment_battery.py:1717`), 4 (test 16), 5.4 | - |
| 3 | adopted (note route) | 2.7, 2.12, 3 (`balance.py` row), 4 (tests 26, 29), 6 | - |
| 4 | adopted | 5.3 (B2L gated, C3b descriptive, grid row B1, B2, B2L, B3, red cells), 7, roadmap section (A) | - |
| 5 | adopted | 2.4, 2.12, 7 (`dr-tmle/diagnostics.md`); test 17 unchanged | - |
| 6 | adopted | 2.4, 5.2 (P0 records LH's rates), 5.3 (C3), 7 | - |
| 7 | adopted | 1.2 (`IW_NOT_PSD` row), 2.8, 4 (test 16) | - |
| 8 | adopted | 3 (fixtures, docstring), 4 (slow-cell list), 7 | - |
| 9 | adopted | 1.1 item 5, 3 (`nuisance.py`, `_nuisance.py` rows), 4 (test 9) | - |
| 10 | adopted | 2.7, 3 (`balance.py` row), 4 (test 30), 6 | - |
| 11 | adopted | 5.2 (P0-d), 5.3 (red cells for S2 and M1), 9 (Q4) | - |
| 12 | adopted | 1.3, 6, 7 (roadmap rows B and C), Later parts | - |
| 13 | adopted | 5.2 (P0-g), 5.3 (B1) | - |
| 14 | adopted | 5.1 (LC starts at `σ_b = 2`) | - |
| 15 | adopted | 5.3 (S4), 9 (Q3) | - |

Check 7 (constructors) is also adopted: in section 3, the new `BalanceRow` fields default to NaN, so both construction sites stay valid.
