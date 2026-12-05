# X132 Part A plan review 2

**Verdict: amend then implement.**

Plan read: `rows/X132/plan.md` rev 2 at plans commit `8bcd6925` (the worktree file is identical).
Diff read: `git diff 74f13034 8bcd6925 -- rows/X132/plan.md`. Code read at cleverly-tmle
`475340fe`. This review is narrow. It checks each review-1 fix and what the fixes touched (1.1
items 5-6, 1.2 `IW_NOT_PSD`, 1.3, 2.4, 2.7, 2.8, 2.12, section 3, tests 9, 16, 26, 28-30, 5.1-5.4,
6, 7, the roadmap section and Q3-Q4). Review 1's accepted items and confirmed claims stand.

Counts: **0 blocker, 2 major, 5 minor, 1 nit.**

The scripts behind the new numbers are in `rows/X132/review2/`. Each was run with
`/home/user/cleverly-tmle/.venv/bin/python -I -W ignore <script> <args>`. They reimplement 2.7's
estimator and IF in numpy: clipped weights at the automatic bound `5/(sqrt(n) log n)`, Hajek means,
the spread from the within-arm variances, and `se = sqrt(var(IF)/n)`. They use sklearn's
unpenalized logistic regression with ten folds as the main-terms learner. They do not call cleverly.

## Review-1 findings

| # | finding | status |
| --- | --- | --- |
| 1 | SE divided by sqrt(n) twice | resolved. 2.7 now matches `influence_variance` (`inference/cluster.py:136-169`, read: `var(ic, ddof=1)/n`; clustered `C var(sums)/n^2`). Test 28 pins the result |
| 2 | family-size readers | resolved for the four it named (`_nuisance_summary.py:197`, `calibration_slope_warning.py:364`, `:381-383`, `test_post_fit_assessment_battery.py:1717`, all read). Three further readers and two pinned tests remain (new finding 4) |
| 3 | balance intervals on clipped weights | resolved: the interval is for the printed clipped SMD, the clip note is added, and test 29 is the nonzero witness. The SE needs no clip term, because the bound is a deterministic function of `n` and the clip is a fixed map of the fitted score |
| 4 | no evidence for the balance intervals on learned scores | resolved in letter, not in substance: B2L and C3b read only covariates that are terms of the learner, where the false-alarm rate is mechanically 0 (new finding 2) |
| 5 | DRTMLE `"Q"` guard | resolved (`drtmle.py:234-237`, `:777` read) |
| 6 | the 0.17 figure | resolved |
| 7 | the family read labels through `IW_NOT_PSD` | resolved (2.8, 1.2, test 16) |
| 8 | docs and notebook list | resolved, except the `interventions` notebook (new finding 4) |
| 9 | 0 at unmatched rows | resolved in design. The new witness in test 9 cannot be built as written (new finding 3) |
| 10 | `functions=` under-specified | resolved, apart from how the frame is rebuilt (new finding 6) |
| 11 | red cells and floor | resolved (S2 and M1 readings added; P0-d and Q4 agree) |
| 12 | `balance_over_time` routing | resolved (1.3, 6, roadmap B/C, Later parts; `balance.py:796-801` read) |
| 13 | B1 pass probability | partly resolved: it is now computed, but not at P0-g's centre (new finding 5) |
| 14 | LC start value | resolved |
| 15 | S4's reach | resolved (5.3, Q3) |

## New findings

### 1. major: B2's reference rate is not 0.05. On the oracle at n = 2,000 the interval rejects at about 0.067, and B2 passes with probability about 0.24

Evidence. B2 reads "any of the `W1`, `W2` simultaneous intervals excludes 0" on S1's oracle fits.
It is gated at an upper bound of 0.075 with R = 3,200, and the plan states "0.9998 at 0.05". The
reference rate 0.05 was never measured. The following script reproduces 2.7's interval on L0 with
the oracle score and the automatic bound:

- `b2oracle.py 20000 2000 7`: `any(W1,W2) excludes 0 at m=2: 0.0674 (se 0.0018); W1 at 0.05: 0.0620;
  W1 SE ratio mean(se)/sd(smd) 0.976; median se/sd 0.933`
- `b2oracle.py 10000 8000 11`: `0.0548 (se 0.0023); W1 at 0.05: 0.0533; SE ratio 0.994; median 0.959`
- binomial with 99% Clopper-Pearson (review 1's `pp.py` function): B2 at R = 3,200 passes with
  probability 0.70 at 0.062, **0.238 at 0.0674** and 0.099 at 0.070.

The excess shrinks with `n` (0.067 at 2,000, 0.055 at 8,000). It is a finite-sample effect of
heavy weights, about 1/0.0147 at the bound. The clip bias, at 0.01 SE, is not the cause. No P0 gate
sees it: P0-g's SE-ratio gate (0.90 to 1.10) passes at 0.976. So the declared run would most likely
turn B2 red, and by 5.3's red-cell rule the balance intervals would ship descriptive. Whether that
fails depends on the design, not on the code. B2L uses the same interval (but see finding 2).

Remediation. Add a P0 gate, P0-h, that measures B2's oracle rate on 2,000 L0 oracle draws of the
statistic alone, with no fit. Decide the design before the declaration, on the merits. The options
are:

- a small-sample correction of the interval (for example a leverage-type correction of the IF
  variance, or a `t` reference), argued and witnessed;
- a declared `n` at which the normal reference holds;
- keeping the interval and stating its measured size at `n = 2000` in the docs, with a ceiling that
  a review accepts on its own terms.

Do not move the ceiling after the run. Rerun the B1 sizing on the same draws: the heavy-tailed SE
(median ratio 0.933) bears on B1 too.

### 2. major: B2L and C3b cannot fail. Every row they read is a term of the learner, and an unpenalized logistic balances its own terms

Evidence. B2L reads `W1`, `W2` on F1's fits (an L0 main-terms logistic). C3b reads `W1`, `W2` on LH's
logistic fits, where all 18 covariates are model terms. With ten-fold cross-fitting:

- `b2l.py 1000 0 5`: `learned any-excludes-0 rate 0.0000; oracle 0.0550`
- `b2l.py 600 0 1`: `learned 0.0000; oracle 0.0683`
- `b2l.py 400 16 3` (LH): `learned 0.0000; oracle 0.0800`
- `b2l_fn.py 600 9 150`: rows that are not model terms (`W1*W2`, `W1^2`) under the same logistic, and a
  flexible learner (sklearn `HistGradientBoostingClassifier`, defaults) on `W1`, `W2`:
  `{'logit W1W2,W1^2': 0.0667, 'gbm W1,W2': 0.9867}` (the logistic over 600 fits, the boosted learner
  over the first 150).

The out-of-fold logistic score nearly solves the balance equations of its own terms, which is the
known effect of estimated propensity scores on balance. So 0 of 2,000 is the expected outcome, and
the cell certifies nothing about the case that review-1 finding 4 raised. On rows the logistic does
not fit as terms, its rate equals the oracle's (about 0.067, finding 1). Under a default boosted
learner, which a user might run, the intervals exclude 0 on 99% of L0 fits. That is a true
statement about those fitted weights, in the sense of 2.4, but no cell measures it and no docs
sentence quotes it. The docs would instead quote C3b's 0 as reassurance on many covariates, which
would mislead. Separately, C3b does not state its family: on LH the call's family
is all 18 rows (2.7, "every row ... in the call"), not 2.

Remediation. Read B2L, and C3b, on rows the learner does not fit as terms. On L0 these are balanced
by the true score: declare `functions={"W1*W2": ..., "W1^2": ...}` on the same fits. Size B2L's
ceiling on finding 1's measured reference rate. Add one descriptive reading under a flexible
learner on L0. Quote it in the docs and in `IW_CANNOT_SHOW` with the many-covariate sentence: a
flexible learner's out-of-fold weights can fail balance on most fits of a correct law. State the
family `m` that each cell's interval uses, which is the call's whole row set.

### 3. minor: test 9's new witness cannot be built. A missing-treatment fit refuses an intermediate, and it is in-sample, so no member can reach a finding

Evidence. `missing_treatment_refusal` (`estimators/composite.py:482-628`) has three relevant
branches:

- it refuses `data.has_intermediate` (`:579-587`, roadmap F33);
- it refuses cross-fitting for TMLE and DRTMLE (`:557-577`);
- it refuses a declared mechanism (`:545-546`, `KNOWN_TREATMENT_DELTA_REFUSAL`).

So every member on such a fit is `IW_IN_SAMPLE` (1.2) and outside the family. "Mutation returning 0
there gives a `p = 0` finding and fails" cannot fail, and "with a missingness and an intermediate
model" cannot be fitted.

I also checked the NaN change against the accessor's other callers: `tmle.py:7230`,
`iptw.py:1772-1777` and `sensitivity/positivity.py:1978`. All read it on natural-course fits only,
and `ey_obs` is unidentified under a missing treatment (`composite.py:439`, dropped at
`tmle.py:3936`), so no estimate changes. No finding there, but the PR body should state this audit.

Remediation. Restate test 9's addition on what can be built. On an in-sample missing-treatment fit,
the missingness member's descriptive moments and contradiction count exclude the unrecorded rows,
and a mutation that fills 0 changes them. Test the intermediate accessor's NaN directly, on a
`NuisanceEstimates` with an unmatched treatment code. Note in 1.1 item 5 that no tested member sees
an unrecorded row under the current compositions.

### 4. minor: three more readers of `len(_calibration_tested)`, two pinned slope tests and one notebook are missing

Evidence. `grep -rn "_calibration_tested" tests` finds three readers that use the length as the
rule's family size:

- `tests/unit/tutorial_semantics/interventions.py:288`
- `tests/unit/tutorial_semantics/point_treatment_tmle.py:445`
- `tests/unit/tutorial_semantics/cross_fitting.py:210`

Each recomputes the printed interval with the old count. The `interventions` notebook is not in
section 4's slow-cell list or in section 7.

In `tests/unit/test_calibration_slope_rule.py`, `test_w9` (`:643-668`) places the propensity slope
2.1 SE below 1, between the critical values for m = 1 and m = 2 (1.960 and 2.241). On a cross-fitted
binary logistic fit the counts become 3 and 4, so `notes(one)` gives no note and the test fails.
`test_w13` (`:874`) pins "97.5% interval" on the same kind of fit.

The fast suite would catch all of these, so the impact is low, but finding 2's remediation is
incomplete.

Remediation. List the three readers in section 3 (read `_family_size`). Redesign w9 around the new
critical values (2.394 at m = 3, 2.4977 at m = 4), and repin w13 at "98.8%". Add `interventions` to
the slow-cell list and to section 7.

### 5. minor: the stated pass probabilities and the product are off

Evidence.

- B2L is stated as "1.000 at 0.05". At R = 2,000 with a 0.075 ceiling it is **0.9877** at 0.05 and
  0.889 at 0.055 (`b2l.py` header line). Review 1 gave the wrong figure.
- The product "about 0.95 at nominal rates" now includes B1, whose pass probability is not yet
  computed, B2L at 0.988, and B2 (0.24 at the measured rate, finding 1).
- B1 is computed "from P0-g's dispersion". The plan does not say at which centre, and P0-g admits
  any ratio in [0.90, 1.10], although B1 accepts only a 99% interval inside [0.93, 1.07]. With the
  ratio's SD near 0.0125 at R = 3,200, a true ratio of 0.95 passes with probability about 0.17.

Remediation.

- Correct B2L's figure.
- Have the design test compute every gated cell's probability and their product from P0's measured
  rates.
- Compute B1's probability at P0-g's measured ratio, not at 1. Raise R, or diagnose, if it falls
  below 0.90.

### 6. minor: `functions=` promises a pre-encoding frame that `CausalData` does not keep

Evidence. `CausalData` stores the encoded matrix, its names and `encodings` (`CategoricalEncoding`:
column, levels, dropped level, generated names; `data/causal_data.py:234-244`, `:674`, `:1034-1036`).
It does not store the source frame. `check_covariates` drops constant and exactly duplicated
columns (`data/validate.py:633-638`). So the frame 2.7 promises has to be rebuilt. A dropped
numeric column is then absent, and a categorical that lost a level indicator is rebuilt wrong:
its rows read as the dropped level. A fit built with `from_arrays` has `encodings=()` (`:832`).

Remediation. Specify that the frame is rebuilt from the retained columns and `encodings`. Give a
`ValueError` naming any declared-name column dropped at construction, and refuse to rebuild a
categorical whose indicators were dropped. Test both cases (test 30).

### 7. minor: 2.7's clip condition is stated on the sample

Evidence. 2.7 says "Where no row is clipped ... the SMD [converges] to 0", and the note fires "on a
fit whose bound moves any row". On L0 at the automatic bound, 0.23% of 2,000 rows is about 4.6 rows,
so the note prints on about 99% of fits (`exp(-4.6)` ≈ 0.01), while the shift it warns about is
0.01 SE.

Remediation. State the null on the population: the bound binds on no set of positive probability.
Have the note print the measured clip share, which it already does, so the size is visible. No
threshold is needed.

### 8. nit

2.7's sentence "That null is stronger than calibration (2.1)" now follows the clip paragraph, so it
reads as if "that null" were the clipped target. Move the sentence back after the unclipped null.

## Checks with no finding

- The clipped-SMD target and its SE (2.7): the delta-method IF is right for fixed clipped weights.
  The clip adds no term (the bound depends only on `n`). `se` is on the estimator's scale.
- The family (2.8): the label-free count and `IW_NOT_PSD` counted with no finding are right.
  Test 16's values (2.4977 at m = 4, `_level_label(4)` = "98.8%") match `nuisance.py:339-346`.
- Red-cell readings: S2 and M1 are added and consistent. B2L red blocks the balance grid row, which
  is stricter than F1, and acceptable.
- 2.4 and C3: the LH numbers quote review 1 correctly.
- DRTMLE: `covariate_balance` reads `result.repeats[0].nuisance.propensity` (`balance.py:636`),
  the initial mechanism, consistent with 2.4.

## Remediation (rev 3)

| finding | adopted or rejected | section changed | reason for rejection |
| --- | --- | --- | --- |
| 1 | adopted: the interval is fixed, not hidden behind a larger `n`. The balance test now uses the SMD's exact null law given `W` (Monte Carlo draws of the treatment from the fitted score), with a normal null-form reference on clustered fits. Measured on L0 oracle scores at `n = 2000`: empirical 0.0696, leverage-corrected 0.0677, null-form normal 0.0532 at `m = 2` but 0.054 to 0.061 at `m = 4` from skew, Cornish-Fisher 0.059 to 0.068, randomization 0.052 (1,500 draws) (`m = 2`) and 0.045 (1,500 draws) (`m = 4`). P0-h gates B2's oracle rate; a failure on L0 is a code defect, and a failure on LC makes the clustered band descriptive | 1.1 item 4, 2.7, 2.11, 3, 4 (tests 23-28, 31), 5.2 (P0-g, P0-h), 5.3 (B1, B2, red cells, CPU), 6, 7, roadmap, 9 (Q8) | - |
| 2 | adopted: B2L and C3b read `W1*W2` and `W1^2` declared as functions (`m = 4` and `m = 20`); every balance cell states its `m`; new cell C5 (package default library, information only); docs and `IW_CANNOT_SHOW` quote it | 2.7, 2.12, 5.1 (L0), 5.3, 7 | - |
| 3 | adopted | 1.1 item 5 (composition audit), 4 (test 9) | - |
| 4 | adopted | 3 (three tutorial-semantics readers, `test_w9`, `test_w13`), 4 (test 16, slow cells), 7 (`interventions.ipynb`) | - |
| 5 | adopted | 5.2 (P0-g centre), 5.3 (B2L 0.9877, recomputation of every gated cell and the product at P0's measured rates) | - |
| 6 | adopted | 2.7 (frame rebuilt from retained columns and `encodings`, two `ValueError`s), 3, 4 (test 30) | - |
| 7 | adopted | 2.7 (the null is stated on the population; the note prints the measured share, with no threshold) | - |
| 8 | adopted | 2.7 (the sentence follows the unclipped null) | - |

New prototype scripts: `rows/X132/prototype/bvar.py`, `rows.py`, `rows_cf.py`, `rand.py`.
