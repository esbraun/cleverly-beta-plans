_Independent review, 2026-12-24. Row X310, cleverly-tmle commits `b10cc1be8534...4860e529799e`. The text below is unedited._

**Verdict — Request changes.** The ordinary fit paths enforce the new floor, but public refits and retargeting can bypass it. The support classifier also accepts repeated constructions that the cited studies did not measure.

**5 blockers · 4 major · 1 minor**

## Blockers

### 1. A public refit can bypass the refusal with an unrestricted tuple subclass

`src/cleverly/learners/crossfit.py:1560`  
`src/cleverly/estimators/tmle.py:4165`  
`src/cleverly/longitudinal/estimator.py:11221`

**Input.** Take an ordinary successful fit on 240 rows and construct a fresh two-fold partition. Call its estimator's public `refit` with `frozen_folds=FitSplits((partition,))` and `frozen_seeds=(1,)`.

**Failure.** Both engines grant the exemption solely through `isinstance`. `FitSplits` is exported, has no provenance check, and accepts arbitrary partitions. The returned object is a complete statistical result with reportable inference.

`tests/unit/test_few_folds.py:121–139` actually demonstrates this bypass. It constructs a fresh two-fold split and expects the wrapped version to succeed. Restoring the floor on the returned estimator protects the *next* refit, leaving this result exposed.

**Confidence — High.**

**Smallest fix.** Move the exemption into a private refuter-specific execution path that returns only the quantities needed by the refuter. Enforce the floor unconditionally on public `refit`, including tagged inputs. Reverse that test's public-refit expectation.

### 2. Retargeting can report a supported pooled estimate from two-fold nuisances

`src/cleverly/estimators/tmle.py:9100–9119,9150–9163`  
`src/cleverly/_support.py:2787,2954–2959`

**Input.** Fit a binary ATE with two folds, fold targeting and fold evaluation, which is expressly permitted. Pass that result's cached nuisance object and data to an otherwise matching pooled `TMLE(n_folds=5).retarget(..., estimands=("ate",))`.

**Failure.** Retargeting classifies the receiving estimator using its configured split construction. It does not check the cached nuisance's actual folds against that classification or run the few-fold refusal. The targeting calculation consumes the cached two-fold predictions.

An otherwise eligible call can therefore receive T02.binary's five-fold support while reporting a pooled estimate calculated from two-fold predictions. The permitted fold-targeted construction has been changed.

The same mismatch arises when a single draw from a repeated fit is retargeted as though it represented the aggregate.

**Confidence — High.**

**Smallest fix.** Validate the actual cached split and targeting construction before public retargeting. Build its support key from that split. Give the internal sensitivity machinery a separate aggregate-aware path where it genuinely recombines all draws.

### 3. Longitudinal repeated support counts copies and collapses mixed fold counts

`src/cleverly/longitudinal/estimator.py:8414–8415,12051–12072`  
`src/cleverly/_support.py:3247,3301–3307,3411`  
`src/cleverly/_support_folds.py:247–252,304–309`

**Input.** Start with the configuration of G44.law_d.tmle. Supply frozen splits `(A, A, B)`, where A and B are distinct five-fold partitions. Alternatively supply three independent partitions having five, ten and ten folds.

**Failure.** Both inputs yield the same support options:

```python
{"outer_folds": 5, "repeats": 3}
```

The first input has only two distinct partitions. For a deterministic learner, the median of `(a, a, b)` is exactly `a`. Its split-adjusted median also gives the duplicated draw disproportionate weight. The second input combines different training fractions. Neither construction was measured by the three-repeat, five-fold study.

Both can match G44. This contradicts `docs/technical-reference/cv-tmle.md:838–840`, which explicitly excludes mixed counts and copies beside other splits.

The point implementation already distinguishes these cases. The longitudinal implementation uses `min(...)` and `len(draws)`.

**Confidence — High.**

**Smallest fix.** Share the realized-partition classification between engines. Preserve mixed counts, identify copies beside distinct partitions, and classify one unique partition as a single split. Add longitudinal regression tests corresponding to `test_support_fold_axis.py:508–551`, including the stored repeat estimates and band.

### 4. Frozen seeds bypass the point estimator's duplicate-split support protection

`src/cleverly/estimators/tmle.py:8007–8012,8081–8099`  
`src/cleverly/_support.py:2641–2648`

**Input.** Use the T05.binary configuration with five folds and three repeats. Call `refit(data, frozen_seeds=(17, 17, 23))` without `frozen_folds`.

**Failure.** `_realized_splits` returns the configured repeat count whenever `_frozen_folds is None`. The subsequent draw code uses the supplied seeds, producing identical first and second partitions. The actual construction is `(A, A, B)` while the key claims three measured repeats.

With all three seeds equal, it still claims the repeated row, despite there being only one partition. With five folds the refusal does not intervene.

The existing copied-partition tests exercise explicitly supplied fold objects only.

**Confidence — High.**

**Smallest fix.** Classify the actual draws after resolving frozen seeds, using the same partition comparison as frozen fold objects. Test identical seeds and partial duplication, including stored labels and derived ratios.

### 5. The general upward transfer of support lacks its required statistical justification

`docs/technical-reference/cv-tmle.md:801–808`  
`src/cleverly/_support.py:1535–1538`  
`src/cleverly/_support_folds.py:273–279,317–323`

**Input.** A pooled fit at a larger, unmeasured fold count, including a G66 blip projection above its measured count or an otherwise eligible fit approaching leave-one-out cross-fitting.

**Failure.** The stated argument is that larger training samples imply a nonincreasing second-order remainder. That implication does not follow from the training fraction.

For example, with \(n=500\), five folds train on 400 observations and ten on 450. A sample-size-dependent learner can change its selected model at 425 observations. Its nuisance error can increase at 450. Even under ordinary consistency assumptions, finite-sample nuisance risk need not decrease monotonically. The product remainder inherits no such guarantee. Increasing the fold count with sample size also requires control of dependence between the fitted nuisance functions.

There is direct contrary evidence in the permitted registration plan, section 0. For the blip A1 intercept the measured excess is −0.027 at two folds and −0.0004 at five. The ordering test rejects. Yet G66 still receives the unconditional upward-transfer rule. The decision study's own `ordering_reversed` documentation at `tests/studies/two_fold.py:689–696` calls this a situation where an at-least licence fails.

The code faithfully implements the proposed rule. The rule itself exceeds the stated evidence.

**Confidence — High** on the missing implication and the G66 contradiction.

**Smallest fix.** Make G66 exact-match pending resolution of the rejection. For other rows, state and justify the stability, rate and fold-growth assumptions under which transfer is claimed. Restrict support to measured counts wherever those conditions lack a defensible basis.

## Major

### 6. The shipped TMLE interval failed the plan's equivalence check

`docs/technical-reference/cv-tmle.md:1124–1135`  
`tests/studies/two_fold.py:129–144`  
`registration-plan.md`, section 5

**State.** The registered decision uses the earlier TMLE standard error. The current-standard-error probe changes the correctly specified two-fold excess from 0.03 to 0.07, crossing the 0.04 boundary and changing the gate from pass to defect.

**Reasoning.** Section 5 explicitly requires a new declared TMLE run if the gates disagree. The documentation instead retains the original outcome and concludes that the result stands. The adaptive probe contains only 240 draws and explicitly cannot resolve a gate.

The direction supports a conservative refusal. It cannot establish that the original declared verdict describes the shipped interval.

**Confidence — High.**

**Smallest fix.** Complete the declared TMLE-only rerun under the current variance calculation, or label the refusal provisional and distinguish it from a completed measurement of the shipped interval.

### 7. The published two-fold results cannot be reproduced from the checked-in evidence

`tests/studies/two_fold_package.py:51–54,392–412`  
`tests/unit/test_two_fold_package.py:28–72,182–194`  
`docs/technical-reference/cv-tmle.md:1065–1158`

**State.** The checked-out `tests/canonical/two_fold/` contains `pilot/` and `sizing.json`. It lacks the real decision-study rows, reading and run record expected by the packaging code. The documented blip decision and two repeated-estimator readings are also unfinished.

**Failure.** The package tests manufacture data, derive their pinned reading from those same data and compare a temporary page against that reading. They establish that the packaging machinery works. They cannot detect a changed published gate, calibration statement or actual draw count.

The stated acceptance criteria require a measured resolution for each estimator. That evidence is incomplete at this revision.

**Confidence — High.**

**Smallest fix.** Commit the actual package and readings, connect the published tables to those artifacts in a regression test, and complete or explicitly defer the outstanding estimator decisions with corresponding limits on their claims.

### 8. The blow-up test's claimed exact nuisance maximization is only a grid search

`tests/studies/two_fold.py:430–465`  
`tests/unit/test_two_fold_design.py:220–245`

**Input.** A paired blow-up table whose worst null probability occurs between the 41 evaluated nuisance probabilities.

**Failure.** The conditional-binomial decomposition is appropriate. The Berger–Boos construction, however, needs an upper bound on the supremum of the null tail probability over the confidence set. The implementation takes the maximum of 41 grid evaluations. That maximum is a lower bound on the continuous supremum.

The added error \(0.002/50=0.00004\) accounts for excluding nuisance values outside the confidence set. It does not bound the missed maximum inside the set.

The tests check three combinations of size and nuisance probability. They cannot establish the claimed exact level over the nuisance parameter. I could not establish that a published verdict actually changes.

**Confidence — High** on the mathematical gap.

**Smallest fix.** Use a certified upper bound for the continuous maximum, including any numerical truncation allowance, or describe and validate the procedure as approximate. Add an interior-maximum witness.

### 9. The decision reader accepts undeclared draws and mislabeled repeat counts

`tests/studies/two_fold_run.py:327–358,388–400,528–538`  
`tests/unit/test_two_fold_package.py:47–55`

**Input.** Supply a complete second look followed by an extra complete draw with index `last`. Separately, supply a conditional two-fold stream with `repeats=1`.

**Failure.**

- `_complete` validates the slice ending immediately before `last`, but `read_cell` subsequently constructs its second-look arrays from the unrestricted rows. The extra draw enters the statistics, despite the declared stopping size.
- The conditional reader resets the split index and checks fold counts without checking that the fit combined eleven repeats. The package fixture itself writes `repeats=1` for every stream, including the conditional stream, and expects successful packaging.

A reading can therefore be computed on the wrong number of draws or on a single-split fit presented as evidence about eleven repeats.

**Confidence — High.**

**Smallest fix.** Require exact draw-index sets at each completed look and validate the full declared `(folds, split, repeats)` combination per stream. Add mutations for one extra draw and one incorrect conditional repeat count.

## Minor

### 10. The coverage interpretation of the excess margin omits its distributional assumption

`docs/technical-reference/cv-tmle.md:1050–1053`

**Input.** A standardized error with a variance ratio of 1.04 but appreciable bias or nonnormal tails.

**Failure.** The displayed coverage follows under a centered normal scale change:

\[
2\Phi\left(\frac{1.96}{\sqrt{1.04}}\right)-1
\approx 0.945.
\]

A variance ratio alone does not determine coverage. Even exact 95% coverage at ten folds does not establish this calculation for another distribution.

**Confidence — High.**

**Smallest fix.** Qualify the number as a centered-normal scale approximation with unchanged interval critical value.

## Checked and found sound

- **Ordinary refusal — no finding.** The four public fit paths check realized folds. The two-, three- and four-fold boundaries, five-fold boundary, in-sample route, label-permuted duplicate partitions and ordinary distinct repeated splits follow the intended rule.
- **Documented exceptions — no finding.** The point engine requires fold targeting and fold evaluation together. The replicate-design exception checks the declared floor and generated stratified design. Longitudinal fits do not inherit that exception.
- **Ordinary fold calculation — no finding.** The row, cluster, phase-two and positive-weight PSU caps agree with the corresponding generation paths examined.
- **Support comparisons — no finding within their stated policy.** Exact evaluation-fold matching, odd median repeat thresholds, mean repeat thresholds and explicitly frozen point partitions implement their respective comparisons.
- **Estimands and signs — no finding.** The point ATE residual signs, sequential treatment and censoring masks, incremental-propensity mechanism derivative and natural-course contrast agree with the inspected laws.
- **Paired statistics — no finding.** Error standardization, paired coverage direction, reference-error scaling, draw-level resampling and the two-look level allocation agree with the declared calculations, subject to the findings above.
- **Five-fold registration — no finding.** The registry, T02 binary and continuous evidence references, binary ratio citation, joint-band citation, primary construction and shared-property configuration agree. The five-fold runner checks the realized partition count.
- **Presentation — no separate finding.** The inspected summary vocabulary and plotting changes do not independently upgrade an experimental label. They remain vulnerable to incorrect upstream classifications.

## Could not check

- The actual two-fold decision-study rows, bootstrap bounds, current-SE rerun, and unfinished readings were unavailable in the checked-out evidence package.
- I did not independently reproduce the five-fold Monte Carlo results, every registered support row's underlying study, or every serialization, derived-contrast and rendering path.
- I did not run tests, studies or numerical simulations. The review used local source inspection and hand calculations only. No files were changed.