# X11 PR E1 study design review: `fold-evaluated-strata`

Reviewed: `X11-E1-study-design.md` against `X11-plan.md` rev 2.1 sections 2.5 and 3 (X28 row),
the roadmap's X28 entry, the PR E1 implementation review ("Study design inputs"), and the PR C
design review as precedent. Code: worktree `/home/user/x11-pr-e1`, branch `x11-pr-e1` at 8a2d33c
(declaration) on the E1 code (`git diff 9da25f1..HEAD`): `tests/studies/_fold_evaluated_strata_law.py`,
`fold_evaluated_strata.py`, `fold_evaluated_strata_properties.py`, the `SE_CONTROL_SIDES` and
`learned_rule_run.py` edits, and the design, harness, evidence-framework and method-evidence
tests. Rules: `CLAUDE.md`, `method-benchmarking.md` (red cells, "never game a test"),
`testing-strategy.md`, `architecture-invariants.md`. Reviewer: Opus, 2026-10-31.

No study was run. I re-read the declared pilot's rows (`scratchpad/e1/pilot2/`, the beta law, and
`scratchpad/e1/pilot/`, the binary law at blip `0.1 + 3.0 W1`), reproduced the sizing, ran the
design and harness tests (49 passed), and ran a throwaway pilot of my own to judge D1 (label
20264731, which no declared stream and no earlier pilot reads). Each draw fits the declared
fold-evaluated stratified fit and the stacked stratified fit (`cv_evaluation=False`, same folds,
same learners) on the same sample, unweighted. Binary cells use the RM30 logistic outcome learner
on `(A, W1, W2, S)` and `q_bounds=None` (the package refuses `q_bounds` on a binary outcome).
Rows are in the session scratchpad under `e1rev/` (`binlib.py`, `binrun.py`, `summ.py`, one parquet
per law). The worktree is unmodified.

## Verdict: APPROVE WITH CHANGES

D1 is a legitimate law choice, not gaming, and it hides no limitation specific to the shipped
construction. My pilot separates the two changes the record made at once (binary to beta, blip
3.0 to 1.5). At the declared mean model a binary outcome covers 0.942 to 0.952 in every cell. The
binary under-coverage the record cites belongs to the steeper blip's sparse events, and the stacked
stratified fit under-covers identically on the same draws (0.919 against 0.918). What the binary
outcome does lose is the share-dropped control's power (ratio 0.974 for `ate`), which is the
honest reason for the beta law.

But a beta-only study licenses no binary fit: the support key's outcome axis is exact, and every
neighbouring row (T02, T03, T05, T14) covers binary outcomes. Findings 1 and 2 must be fixed before
the run: add binary positive cells at the declared mean model and re-size. Finding 3 is a
before-the-run decision (one optional descriptive cell). Findings 4 to 8 land before registration
or are nits and do not touch the run.

## What I checked and found correct

**Law, truth and bounds.** The beta outcome keeps the RM30 outcome regression with the blip
`0.1 + 1.5 W1`, and the quasibinomial learner contains its linear predictor (the pairwise terms
in `S` are superfluous, not wrong). The smallest beta shape (1.093) is above
`bounded_cv_laws`'s 0.70, so no draw rounds to 0 or 1, and `q_bounds=(0, 1)` is the declared
support. Truth by the trapezoid rule on 4,001 points per stratum and per `W2`, weighted by `w(W2)`
in the weighted setting, agrees with an adaptive integral to 1e-8
(`test_the_truths_are_the_quadrature_and_an_adaptive_integral`). `W2` is independent of `S`, so
the weight leaves the shares at the interval lengths and the weighted marginal truth is the same
share mixture. The 24 efficiency bounds and the share-term ratios come from the same quadrature
and are pinned.

**Weighted setting.** `w = 1 + 1.5 W2` varies inside every stratum, so `W_{v,s}` and `n_{v,s}` are
not proportional, as the implementation review asked. The harness tests check that the control's
weighted share reads weight mass, not row counts.

**Pilot statistics.** I reproduce the record's tables from `pilot2/`: SE ratios 0.9875 to 1.0167,
coverage 0.942 to 0.9525. Share-dropped ratios are 0.853 and 0.658 against the asymptotic 0.854
and 0.656. My independent 2,000 beta draws agree: coverage 0.943 to 0.956, share-dropped ratios
0.867 (`ate`) and 0.677 (`ey[1]`), and the stacked fit within 0.004 of the fold-evaluated
coverage in every cell.

**Controls.** `share_dropped_control` is the control that tests the new marginal derivation. Its
upper end at R = 6,400 (0.885 for `ate`) sits well below 0.93, so it fails honestly. Omitting it
on `ey[0]` (ratio 0.948 and 0.945) is right: a control that cannot fail is not a control, and the
omission is declared before any run. `unnormalised_curve_control` is the plan's control and is
correctly built as the stored curve times the row's own fold share. Both are below-band SE
controls on the positive's own estimate, which is the right instrument for an SE defect.

**Targeting necessity.** `drop_w1_learner()` keeps columns 0 and 2 of `(A, W1, W2, S)`, so it drops
`S` as well as `W1`. That answers the implementation review's worry that a learner which still
sees `S` would repair part of the misspecification. Untargeted stratum biases are 2.38 to 27.8
positive-arm SEs against the declared 0.5, and the positive arm's largest standardized bias
(0.125) is inside the equivalence power the record computes for 2,800 draws.

**Sizing arithmetic.** `per_arm_replicates` on the record's 24 pilot ratios returns 6,400
(family-wise 0.9505, minimum cell 0.9888), and 6,000 gives 0.932, as pinned. Finding 2 is about the
inputs, not the arithmetic.

**Seeds, modules, empty-cell rate.** The record seeds are unused, the named streams are distinct,
the rule-L3 retry on calibration `unweighted` replicate 4,935 is pinned, and the smoke record draws
no declared seed. The module list passes the provenance completeness check. The empty
stratum-fold-arm rate at the declared n = 1,000, V = 5 is zero in 20,000 frames per setting, and 0
of 18,000 pilot fits refused.

## Review pilot (label 20264731, unweighted, V = 5)

"Low misses" is the share of draws whose interval lies wholly below the truth. Events are the
outcome events among treated rows of stratum 0 per sample.

| law | n | draws | fit | `ey1_s0` coverage | `ey1_s0` low misses | other 11 cells, coverage | SE ratio, 12 cells | share-dropped ratio `ate` / `ey[1]` | events, mean (5th pct.) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| binary, blip 1.5 (declared mean model) | 1,000 | 4,000 | fold-evaluated | 0.942 | 0.046 | 0.946 to 0.952 | 0.989 to 1.015 | 0.974 / 0.941 | 16.2 (10) |
| | | | stacked | 0.944 | 0.043 | 0.944 to 0.952 | 0.986 to 1.014 | | |
| binary, blip 3.0 (record's first pilot) | 1,000 | 4,000 | fold-evaluated | 0.918 | 0.077 | 0.945 to 0.960 | 0.989 to 1.027 | 0.971 / 0.861 | 6.0 (2) |
| | | | stacked | 0.919 | 0.075 | 0.946 to 0.956 | 0.991 to 1.025 | | |
| binary, blip 3.0 | 3,000 | 3,000 | fold-evaluated | 0.941 | 0.049 | 0.947 to 0.952 (`ey[1]` cells) | 0.996 to 1.018 (`ey[1]`) | 0.959 / 0.870 | 18.0 (11) |
| | | | stacked | 0.940 | 0.050 | | | | |
| beta, blip 1.5 (declared) | 1,000 | 2,000 | fold-evaluated | 0.956 | 0.028 | 0.943 to 0.953 | 0.976 to 1.046 | 0.867 / 0.677 | n/a |
| | | | stacked | 0.954 | 0.028 | 0.942 to 0.954 | 0.976 to 1.044 | | |

## Findings

### 1. MAJOR, fix before the run: D1 is legitimate, but its rationale conflates two changes, and a beta-only study licenses no binary fit

- **Location:** design record "Law and deviation D1"; `_fold_evaluated_strata_law.py` module
  docstring; `fold_evaluated_strata.py` scenarios and docstring; README "law" and "scenarios"
  rows.

- **Judgment on gaming.** `method-benchmarking.md` lists "weakening the law" as gaming. D1 is not
  that, on the evidence above:
  1. It is a design-time choice from throwaway pilots, before any registered run.
  2. It does not make the positive cells easier. At the same mean model, binary and beta cover
     alike (0.942 to 0.952 against 0.943 to 0.956), with SE ratios inside 0.976 to 1.046 either
     way.
  3. It makes the study *more* meaningful: under a binary outcome the residual variance swamps
     the share term, so a fit that dropped the share term entirely would still sit at an SE ratio
     of 0.974 (`ate`) and pass the band. Only the beta law lets the declared controls show that the
     band can detect a missing share term. The share-term formula does not read the outcome
     type, so testing it on a bounded outcome is valid for a binary one.

- **Is the binary under-coverage a limitation of the shipped method?** No, not of the
  fold-evaluated stratified construction. On the same 4,000 draws at blip 3.0 the stacked
  stratified fit covers `ey[1]` in stratum 0 at 0.919, the fold-evaluated fit at 0.918, with the
  same one-sided failure (7.5% of intervals wholly below the truth, 0.5% above). This is the
  generic behaviour of a Wald interval for a mean near 0.07 with about six events (5th percentile
  two): a draw with few events has a low estimate *and* a small SE. The deficit tracks the event
  count, not n or the construction. At n = 3,000 (18 events) the cell covers 0.941. At the declared
  mean model and n = 1,000 (16 events) it covers 0.942. One might expect the fold-evaluated fit,
  which averages five fold plug-ins with about one event each, to do worse than the stacked fit.
  It does not, which is worth saying on the page.

- **Why the record's rationale must change.** The record presents "binary under-covers" and
  "the share term is under 8%" as reasons for the beta outcome, but its binary pilot ran at blip
  3.0 while the declared law uses 1.5. Read literally, it says a binary outcome is a problem
  for this estimator at this law, which my pilot refutes. The real reason is control power alone.

- **The licensing gap.** `SupportKey.outcome` is compared for equality
  (`SupportKey.is_covered_by`). A declared fit keys `("gaussian", "bounded")`, and a binary
  fit keys `("binomial",)`. I checked both on a fit at HEAD. The row this study registers would
  therefore leave every binary-outcome fold-evaluated stratified fit "experimental". That is the
  most common user case, and the plan's law family (RM30) is binary. Every neighbouring row covers
  binary: T03 (`fold-evaluated-cvtmle`) and T02 and T05 are `rows_over` the outcome with
  `{"binary": BINARY, "continuous": BOUNDED}`, and the stratified T13 and T14 are binary only.

- **Fix (before the run):**
  1. Add the scenario `binary_unweighted`: the same `S`, `W`, `g0` and outcome regression (blip
     `0.1 + 1.5 W1`) with `Y ~ Bernoulli(Qbar0)`, the RM30 `outcome_learner()` (logistic on the
     pairwise products of `(A, W1, W2, S)`), and `q_bounds=None`. Give it 12 positive cells with
     the shrunken-SE and noise controls and the nine `unnormalised_curve_control` cells. Declare
     no `share_dropped_control`, because the ratio is 0.974, 0.996 and 0.941, so it cannot fail.
     Give it no necessity cell. Its truths are the beta setting's, because the mean model is the
     same; pin that equality. Recompute its efficiency bounds with the Bernoulli residual variance
     `m (1 - m)` in place of `m (1 - m) / 13`.
  2. Recommended, at about six more core-minutes: `binary_weighted` as well, so the binary row
     covers `weighting="fixed"`. Without it, the binary row covers unweighted fits only and must
     say so.
  3. Rewrite D1 in the record, the law docstring and the README. Say that the binary outcome at
     the declared mean model covers 0.942 to 0.952 (this review's pilot). Say that the beta law is
     declared because only it gives the share-dropped control power (binary ratios 0.974 and
     0.941). Say that the sparse-event deficit at blip 3.0 is generic, with the stacked fit
     equal, and cite this review's label and row paths. Keep the blip-3.0 numbers as a pilot
     observation, not as a reason.
  4. Pin in the design test that the binary scenario's share-term ratios are above 0.93, so the
     omission of its share-dropped control is checked as the `ey[0]` omission is.

### 2. MAJOR, fix before the run: R = 6,400 sits on the family-wise edge, and the binary cells need a re-size

- **Location:** `CALIBRATION_REPLICATES`, `test_the_calibration_count_is_the_per_arm_rule`,
  record "Sizing".
- **Problem:** at 6,400 the family-wise probability is 0.9505 against the 0.95 target, so the
  sizing rests on the pilot's luck. My 2,000 extra unweighted beta draws use the identical
  configuration. Pooled with the declared pilot's 8,000, they move `ey1_s0` to 1.005 and
  `ate_s0` to 1.0085. `per_arm_replicates` then returns **6,800**, and 6,400 gives 0.947. With
  12 binary positives added (pilot ratios 0.989 to 1.015 on 4,000 draws), the 36-cell family
  needs about **8,400** (0.9575, minimum cell 0.990). With a binary weighted setting it needs
  about 9,200 (48 cells, using the unweighted binary ratios as a proxy; that setting needs its
  own short pilot).
- **Fix:** run a short pilot of each binary setting under a fresh throwaway label (4,000 to 8,000
  draws, a few minutes). Then size all positives together by the per-arm rule, using the pooled
  beta pilot, and pin the result. This is the declared rule applied to more pilot data before any
  run, so it is not a size search. The product rule treats the 12 labels of one fit as
  independent. They are positively correlated, so the rule errs toward more replicates, which is
  the right direction. At 0.05 to 0.06 core-s per fit, 8,400 to 9,200 per setting adds about 15
  to 30 minutes on 4 cores.

### 3. MINOR, decide before the run: one descriptive sparse-event cell, if the page is to quote numbers

- **Location:** properties module; the evidence page and `point-treatment-tmle.md` /
  `cv-tmle.md` text on strata.
- **Problem:** users with a binary outcome and a small stratum will meet the sparse-event regime.
  The page should tell them, with the condition: few outcome events in one stratum-arm, a Wald
  interval that misses on the side of the rarer outcome, and the stacked fit alike. The project
  rule is that documentation quotes measured values through `claims.py` from artifacts, so a
  number on the page needs a cell. This review's scratch rows are not an artifact.
- **Fix (choose one before the run):**
  - (a) Add a diagnostic cell `binary_sparse`: blip `0.1 + 3.0 W1`, unweighted, n = 1,000, 2,000
    draws. Give it no verdict (role `reporting` or diagnostic, as the PR C review's n = 1,000
    option). Write extra columns for the paired stacked fit's estimate and SE and for the stratum-0
    treated event count, so the page can say "about six expected events: coverage 0.92 for both
    fits". It costs about 4,000 fits, a few minutes.
  - (b) Add no cell, and state the condition on the page in words with no coverage number,
    citing the generic Wald behaviour.

  I recommend (a). It is cheap, and the comparison with the stacked fit is the most useful
  sentence a binary-outcome user can read here.

### 4. MAJOR, before registration: what the support rows and the page may claim

- **Location:** `_support_rows.py` (new X28 rows), the evidence page,
  `technical-reference/index.md`, roadmap X28.
- **Fix:** register the rows `rows_over` the outcome, as T03 does: `binary` to `BINARY` from
  finding 1's cells, and `continuous` to `BOUNDED` from the beta cells. Add `weighting="fixed"` rows
  only where a weighted cell of that outcome exists. Add the following `limits` sentences, because
  none of these quantities is on the key:
  - "Measured at n = 1,000 with 5 folds and three strata whose smallest share is 0.2 (about 200
    rows, about 17 treated rows per stratum-fold). With 10 folds at n = 500 the fit refuses about
    14% of samples for an empty stratum-fold arm. The refusal is an error, never a silent
    estimate. More folds or smaller strata leave fewer rows per fold plug-in and were not
    measured." (`n_folds` is not on the key; V = 10 is licensed by the row unless this says so.)
  - "On a binary outcome the smallest stratum-arm had about 16 events on average (5th percentile
    10)." If finding 3(a) is chosen, add the sparse-event sentence with its numbers from
    `properties.csv`.
  - "The share term of the marginal curve is tested on the bounded outcome, where it carries 27%
    of the marginal `ate` variance. It is not separately resolvable on the binary outcome, and the
    formula does not read the outcome type."
  - "Intervals are pointwise (`simultaneous=False`). The simultaneous band is not measured." List
    no `band` kind.
  - "`repeats=1` only. With `repeats > 1` the marginal estimate is the median of the draws'
    mixtures" (implementation review finding 2), so a repeated fit is outside the row, which the
    `splitting` axis already enforces.

### 5. MINOR: say what each construction control shows

- **Location:** properties docstring (already partly right), README, the evidence page,
  `clause-bindings.csv` at registration.
- **Problem:** `unnormalised_curve_control` fails by construction: its SE ratio is the stratum
  share, 0.2 to 0.45. It shows that the instrument resolves a gross normalisation error, not that
  the fold-local share is the right one. The fold-local against global share is unit-witnessed
  only (plan section 3: about 1/n in the curve mean), and the record should not let 18 passing
  control cells read as evidence for it. `share_dropped_control` is the meaningful one, and
  its power comes from the beta law (finding 1).
- **Fix:** word the page as above. Report the two kinds separately in any count of passing
  controls. At registration add the `clause-bindings.csv` rows for the two new control kinds from
  the `property_differential` search.

### 6. MINOR: describe the targeting control as stratum-blind

- **Location:** properties docstring, README "properties" row, the page.
- **Problem:** the control learner sees neither `W1` nor `S`, so its plug-in is nearly constant
  across strata, and the untargeted stratum biases (up to 27.8 SE) mostly measure that. The cell
  shows that targeting repairs a stratum-blind initial fit, a strong and fair test of the
  fluctuation's stratum blocks. It does not show repair of a subtle within-stratum
  misspecification. The marginal untargeted biases (2.7, -0.9, 2.3 SE) are rightly not declared.
- **Fix:** wording only. No new cell is needed.

### 7. NIT: D2 is in the right place, with two loose ends

- `SE_CONTROL_SIDES` is the right home for the two control kinds. It is where PR B declared
  `independent_splits_control`, and the framework and method-evidence pins move with it.
- `learned_rule_run.py` is now the X11 run form, and the module docstring says so. Listing this
  study in `declared_sample_seeds()` is the protective behaviour wanted, since smoke runs of every
  X11 study must avoid every declared seed. That function's docstring still says "any learned-rule
  study". Update it. A rename to an `x11_run.py` is result-neutral and free under `CLAUDE.md`, but
  it is not needed for this PR.
- `_property_harness_check` now skips the rule-agreement check whenever the rows lack
  `rule_rows_checked`. So a learned-rule study whose rows lost that column would now pass silently.
  Key the skip on the properties module instead (for example a module flag `CHECKS_RULE = False`
  that only this study sets), so a learned-rule study fails loudly.

### 8. NIT: the stratum-code ordering hazard. Document it, and do not fix it here

- **Finding:** `CausalData.strata` codes follow first appearance (`_codes_for_rows`), and
  `strata_levels[code]` gives the value. This is pre-existing, not E1's. Estimate names use the
  level values, so `ate[S=0]` is stratum value 0. The study's coverage confirms it, because a
  code-for-value mix-up would put several cells near zero coverage. Only a consumer reading
  `result.data.strata` directly can be misled, as the first controls were. The study maps through
  `strata_levels`, and a mutation-checked harness test pins that.
- **Fix:** add "in order of first appearance, not sorted" to the attribute comment at
  `causal_data.py:268` (result-neutral, fine in E1). Do not change the encoding in this PR. Sorted
  codes would change the internal block order of every stratified path, and possibly the order of
  reported estimates. That needs its own review and a check of every stratified study, not a
  rider on X28. A roadmap line is optional. No user-page text is needed, because users read
  estimates by name.

## Other points the brief asked about

- **n = 1,000, V = 5 only.** This is adequate for the calibration claim and meets the plan's
  n >= 1,000. A V = 10 cell (D3 option) is not required. If wanted, run it at n = 2,000, where the
  refusal rate is zero. Scope V and n by the limits sentence in finding 4.
- **Runtime.** The declared 19,600 fits at about 0.06 core-s (pilot2: 8,000 draws in 119 s wall on
  4 cores) take about 20 minutes of compute. With findings 1 to 3, roughly 45,000 to 50,000 fits
  take about one hour on 4 cores. "Allow one hour" becomes "allow two".
- **Module list.** The list is complete for the declared fit. The binary cells use
  `_learned_rule_law.outcome_learner()`, which is already listed.
- **Necessity sizing.** 2,800 draws is adequate (power above 0.999 on displacement). It is
  unaffected by finding 2.

## Plan items

| item | status |
| --- | --- |
| arm targets with 3 strata, unequal shares, heterogeneous effects | present (0.2/0.35/0.45; stratum ATEs -0.220, -0.064, 0.184) |
| law family of `_learned_rule_law.py` | mean model yes, outcome beta (D1). Binary cells per finding 1 restore the plan's outcome |
| weighted cell, weight varying within strata | present (`1 + 1.5 W2`) |
| targeting control: untargeted stratum plug-in with `drop_w1_learner()` | present, stratum-blind (finding 6) |
| invalid inference: stratum curve without `1/P_{n,v}(S=s)` | present, fails trivially (finding 5) |
| marginal curve without the share term (implementation review) | present on `ate`, `ey[1]`. `ey[0]` omitted, correctly |
| DataError rate by n and V | measured. Scope it on the row (finding 4) |
| stacked against fold-evaluated gap | pilot only, descriptive. This review adds the binary comparison |
| R = 1 | yes |
| sized by the per-arm rule | yes. Re-size (finding 2) |
| primary n >= 1,000 | n = 1,000 |
| distinct seed streams, rule L3 | present, pinned |
| Opus design review before the run | this review |
