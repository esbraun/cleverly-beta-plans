# X328: check of the [independent plan review](independent-plan-review.md)

Checked: plan rev 3 (`a82262db1`) and the review of it, against cleverly-tmle `eccc61e2`. No library code of the row exists. `interp` is `src/cleverly/validation/_interpretation.py`. A **drift** is the error left after the mean of the exact influence curve is taken out, in standard errors (SE); (x) after a number is its Monte Carlo error.

| # | finding | verdict | reviewer | here | known before |
| --- | --- | --- | --- | --- | --- |
| 1 | the cap does not bound the pairwise learner's drift | confirmed as mathematics; the harm is overrated | blocker | minor | yes: plan sections 1, 2 and 2a; plan review finding 1, which decided against an `n_max` |
| 2 | the stopping rule cannot be read from the evidence | confirmed for the stored files; the extra probes below fill most of the gap, and no stop fires | blocker | major | no |
| 3 | the margin condition does not give the quadratic regret bound | confirmed; no cap depends on it | major | minor | no; the plan review accepted the sentence |
| 4 | the PIT cap: wrong statistic, no failure inside the old scope | partly confirmed: no false license is shown at ordinary sizes; the theory is a sound sketch | major | minor | partly: the plan says the `path_pit` rows were not probed |
| 5 | three planned tests conflict or are confounded | confirmed, all three | major | minor | no |
| 6 | exemption arguments too strong | partly confirmed: the reasons are incomplete, but every exemption stands | major | minor | partly: the plan review tested a wrong outcome model |
| 7 | the note needs more routes | partly confirmed: three of the five routes need work or a test | minor | minor | partly: sections 2a, 3 and 6 name the tilt, tipping and PIT readers |

**May it go to implementation? Yes, after text changes to the plan: no blocker stands.** Finding 2 must be closed first, by putting the probes below in the evidence and rewriting question 4 of section 2a. The caps, the rows and the "no study" decision do not change. The change only narrows what main licenses, so none of the findings makes a label worse than it is today. The code still waits for X326 Part B.

## Finding 1: the drift inside the cap

**Evidence.** With all pairwise products the tilt's outcome model has d = (p + 1)(p + 2)/2 columns, so at p^2/n = .004, d/sqrt(n) is about .002 sqrt(n) and has no bound. The review's table is right.

| tilt, 10 folds, gamma 2, pairwise | d/sqrt(n) | formula of section 2 | measured drift | source |
| --- | ---: | ---: | ---: | --- |
| n = 1,000, p = 2 (the cell) | .19 | .033 | .032 (.004) | `drift.csv` |
| 4,000, 4 | .24 | .045 | .042 (.003) | `drift.csv` |
| 50,000, 14 | .54 | .123 | .096 (.003) | `drift.csv` |
| 100,000, 20 | .73 | .173 | .109 (.007) | new, 48 draws |

**Is it harmless?** At .109 SE a two-sided 95% interval covers .949. A drift of .3 costs .01. The formula reaches .3 at about 300,000 rows with 34 covariates. The rates measured at 50,000 and 100,000 rows put it at about 600,000 to 900,000 rows. Coverage near .91 (drift .6) comes between about 1.2 and 4 million rows, with 70 to 125 covariates. These are extrapolations. With main terms the drift does not grow: .021 (.003) in the cell and .014 (.003) at 100,000 rows with 20 covariates.

**Does the plan claim too much?** Little. It says in three places that this drift grows with sqrt(n). Two sentences go too far: "It does" in section 2a, which has no upper sample size, and "the cap needs to do no more than hold d/sqrt(n) at the cells' value", which it does not do for this learner. On main these rows have no covariate cap at all: a licensed fit at 4,000 rows with 20 covariates drifts by .76.

| option | what it removes from support beyond the plan | view |
| --- | --- | --- |
| `n_max` = 100,000 | every fit above 100,000 rows, also one with 2 covariates, whose drift is smaller than the cell's | no: it removes the safest fits |
| cap d^2/n at the cell's .036 | at 10,000 rows 4 covariates instead of 6; at 50,000, 7 instead of 14; at 100,000, 9 instead of 20 | no: it assumes the pairwise learner for everyone, and the registry may not read the learner |
| at most 20 covariates in all | only fits above about 110,000 rows with 21 or more covariates | sound, but it needs a new axis for a harm of about .01 near a million rows |
| **a narrower claim** | nothing | **recommended** |

No usage data exists, so the table counts allowed covariates and not users.

**Smallest change.** In section 2a and in the docs sentence: "Checked to 100,000 rows. With all pairwise products the drift at the cap grows like the square root of n: .11 SE at 100,000 rows with 20 covariates, and by extrapolation .3 SE between about 300,000 and 900,000 rows." Limit the "hold d/sqrt(n)" sentence to columns proportional to p. No test is needed.

## Finding 2: the stopping rule

**What the stored files can decide**

| condition of section 2a, question 4 | in `evidence/` |
| --- | --- |
| (a) optimal rule, main terms | yes, to 20,000 rows |
| (a) tilt; learned-rule ends; in-sample ends, main terms | no: no such fit at the cell or at the cap |
| (b) tilt, pairwise, 10 folds, .3 SE | yes, to 50,000 rows |
| (b) tilt, in sample | no |
| (b) learned-rule ends, pairwise, .1 SE more than the cell | cap only (20,000 with 6); no cell |
| (b) in-sample ends, pairwise | no: the nearest fit is past the cap (8,000 with 8) |
| PIT rows | no criterion is stated |
| anything at 100,000 rows | no |

The optimal rule's drift is that of the estimate; the upper end is blank in the file, as the review says.

**The probe** ran on 3 processes: about 18 minutes for the first batch and 2 more for the in-sample main-terms fits. The PIT fits of finding 4 took another 7. It used the row's scripts on fresh seeds, with two changes. The bound script keeps only the two covariates that a p = 2 cell can hold as signal. The optimal-rule script also records the upper end with its estimated scale.

| fit | reading | cell, p = 2 | at the cap | result |
| --- | --- | ---: | ---: | --- |
| (a) tilt, 10 folds, main terms | gamma 2 | .021 (.003) | .014 (.003) at 100,000 with 20 | does not stop |
| (a) tilt, in sample, main terms | gamma 2 | -.035 (.002) | -.010 (.002) at 100,000 with 20 | does not stop |
| (a) learned rule, main terms | lower; upper end at .274 | .011 (.003); -.017 (.003) | .008 (.004); -.003 (.004) at 100,000 with 14 | does not stop |
| (a) in-sample regime, main terms | largest of four ends at .274 | .004 (.002) | .005 (.002) at 100,000 with 14 | does not stop |
| (a) optimal rule | estimate | -.090 (.011) | -.088 (.017) at 100,000 with 14 | does not stop |
| the same, with the estimated scale | upper end at .0305; at .274 | -.088 (.011); -.072 (.011) | -.086 (.017); -.070 (.018) | does not stop |
| (b) tilt, 10 folds, pairwise | gamma 2 | .032 (.004), stored | .109 (.007) at 100,000 with 20 | under .3 |
| (b) tilt, in sample, pairwise | gamma 2 | -.044 (.003) | -.123 (.006) at 100,000 with 20 | under .3 |
| (b) learned rule, pairwise | lower; upper end at .274 | .007 (.003); -.016 (.004) | -.047 (.006); .034 (.006) at 100,000 with 14 | both ends move outward, by .05 |
| (b) in-sample regime, pairwise | contrast, lower; upper end at .274 | .008 (.002); -.006 (.002) | .049 (.004); -.034 (.004) at 100,000 with 14 | inward by .04 at most, under .1 |

The cells are n = 1,000 for the tilt and 2,000 for the bounds. Draws at the cap run from 33 to 177, enough for the drift and far too few for coverage. The last two bound fits approach a tenth of an SE slowly, as finding 1 predicts.

**Still open.** Weak overlap at the cap, the optimal rule at 100,000 rows with all pairwise columns (the plan review has -.087 (.030) at 50,000 with 10), and the strata, intermediate, split-mean, policy and MSM designs, which share the theory but were not probed.

**Reading.** The rule could not be applied as written, so the finding is real. It is a major and not a blocker, because the missing numbers exist now and favour the plan.

**Smallest change.** Add these fits to `drift.csv`, with the two script changes. Rewrite question 4 as a table: fit, end, cell, boundary point, threshold, result, with "not probed, by analogy" where that is true. Say that an inconclusive comparison means more draws and not a pass. Give the PIT rows the study's own criterion: a rejection rate above .075.

## Finding 3: the regret bound

**Evidence.** The example is right: regret e^2/2, squared error 4e^3/3, ratio 3/(8e), which is 37.5 at e = .01. With margin exponent 1 an L2 error gives only regret of order ||error||^(4/3), and the example reaches that rate.

**Reading.** For a correct parametric model the conclusion stands by another route. The error at the boundary has variance of order d/n, so the regret is about f(0) E[(b_hat - b)^2 | b = 0]/2, of order d/n. The probe shows a flat drift at the cap (-.09 at 2,000 rows, -.09 at 100,000). The cap does not move, so this is minor.

**Smallest change.** "For a correct parametric fit with overlap and a bounded blip density at 0, the regret is about f(0) times the mean squared error of the blip at the boundary, over 2, so of order d/n. A small L2 error alone does not give this rate." No test.

## Finding 4: the PIT cap

**Evidence.** The two adverse fits (2,000 with 45, 8,000 with 90) have p/n of 15 and 7.5 times the old cap, so main already reads them as descriptive. Theory makes the excess of the statistic grow with p^2/n. A fit at 2,000 rows with 20 covariates (p^2/n = .2) therefore stands in for the edge of the old scope at about 89,000 rows with 133 covariates.

| n = 2,000 | p^2/n | survival rejects | censoring rejects | draws |
| --- | ---: | ---: | ---: | ---: |
| 3 covariates (stored) | .0045 | .032 | .032 | 188 |
| 10 (new) | .05 | .025 (.012) | .031 (.014) | 162 |
| 20 (new) | .2 | .006 (.006) | .042 (.016) | 168 |
| 45 (stored) | 1.0 | .181 | .216 | 116 |

The ceiling is .075. No false license is shown in the old scope, and none is likely below about 90,000 rows. On this scaling the bad case, p^2/n near 1, needs about 440,000 rows with 670 covariates.

**What the cap removes.** No validated fit. The longitudinal study's 8,000-row readings with 7 and 3 covariates keep their status. It does remove fits that are plausibly fine: at 20,000 rows the limit falls from 30 covariates to 9, and at 8,000 from 12 to 6.

**The theory.** The statistic is a Wald test on merged bins centred at the null, not a distribution-function distance. But each bin mass is a difference of the shares that the plan describes, so the sketch gives the right order. The first-order part is mean zero over the training sample, not conditional on it. The plan says neither thing.

**Smallest change.** Keep the cap, because the other rows follow the same rule, but call it a precaution: "no failure was seen inside the old scope". Correct "the global PIT rows are not [safe]" in section 0. Describe the statistic as it is. Add the two new rows to `pit.csv`. The docs sentence must not say that the PIT rows were wrong before.

## Finding 5: the planned tests

| planned test | what the code does | replacement |
| --- | --- | --- |
| the declared fit of every cell stays licensed | cannot hold. The continuous-time `path_pit` rows have `n_min` 4,000 and 8,000 (`interp:2623`, `:2653`), and their size cell CF1 has 2,000 rows and p^2/n = .0045. Main already refuses it, on `n_min` and on p/n | every configuration that main licenses among the cells stays licensed, and no cell gains a p^2/n mismatch, except CF1 on those two rows, named in the test. `check_scope_containment` stays the guard of the PIT rows |
| optimal rule at 8,000 rows: 4 covariates licensed, 5 not, for the limit and the robustness value | right for the limit. Wrong for the robustness value at its default null of 0: on a real fit it is .57 with 4 and with 5 covariates, a multiplier of .87 against the studied .274, so both are unlicensed today | pass `null_hypothesis=.5` (robustness value .107 with 4 covariates, licensed today) and .65, which tests the upper side, where the regret acts (.070, licensed today). Assert first that both fits are licensed without the new axis |
| tipping gamma at 5,000 rows: a note with 10 covariates and none with 2 | with default arguments the 2-covariate fit finds no crossing in [-8, 8] and already prints the gamma-range note | search (-1, 2) and name a null: `ate` with a null about .03 below the estimate crossed at .93 (2 covariates) and .94 (10), licensed today in both |

One more case. A fresh in-sample draw of the tilt's own cell at 1,000 rows is unlicensed in about a quarter of draws (15 of 60: 14 for a sparse arm, 1 for width). So the cell tests must use declared configurations, not fresh fits.

**Severity.** Minor: each of these fails, or passes for the wrong reason, on its first run, and none lets a wrong label ship. Without the "licensed first" assertion, the 5-covariate robustness test would pass with no cap at all. That is the one silent failure.

## Finding 6: the exemptions

| row | is the argument sound? |
| --- | --- |
| `placebo`, `negative_control_outcome`, `subset`, `evalue_limit` | yes, but the stated reason is short. The review is right that correct specification alone does not make a product of errors mean zero. Here it does, because the outcome model's error is a sum of outcome residuals with mean zero given treatment and covariates, and the mechanism's error depends only on those. So the two are uncorrelated to first order, and its example (two equal errors) cannot occur. Every zero-strength fit of the new probe drifts by at most .008. The survival and longitudinal rows of these instruments rest on the argument alone |
| `msm_bound_limit` | yes, and by more than two sample sizes. `validation-methods.md` ("Marginal sensitivity model bounds") says that any wrong quantile gives a larger upper bound, so a quantile error is outward by construction. For a binary outcome the closed form is concave (upper) or convex (lower) in the fitted risk, which gives the same sign |
| `censored_pit_local`, `path_step` | evidence, not proof. The local test rejects less with more covariates (0 of 116 at 45, .006 and .030 at 20). For `path_step` the study has 0 to .024 at 8,000 rows with few covariates |
| `reassignment` | yes, bounded by `n_max`. Its note on growing products is about learners in general |

**Smallest change.** Add a column to the table: "derived", "measured" or "by analogy". Give the orthogonality reason in one sentence, cite the page for the marginal bound, and mark `path_step` and the survival and longitudinal rows "by analogy". No row gains a cap and no label moves.

## Finding 7: the note's routes

| route | state |
| --- | --- |
| tilt summary (`_summaries.py:1423`) | real. `studied_tilts` returns `None` for any mismatch, so the summary cannot tell this cause from another. Section 3 item 4 states the goal but not the stored field |
| tipping gamma in the combined report (`assessment.py:6076`) | real. `tipping_gamma` returns a bare number, so this row is the only place for its note. It needs the same field on `TippingClaim` |
| figure of one estimand (`plotting/_sensitivity.py:77`) | real but small. It subsets `readings` and `studied`, so a new per-estimand field must be subset too |
| tilt row of the combined report (`assessment.py:6017`) | not caused by this change: it prints no interval qualification for any cause today |
| `nuisance_report().calibration` | no work: it holds the same reading object as the direct call. One assertion is enough |

**Smallest change.** Add a field that says "covariates are the only mismatch" to the tilt and to the tipping claim, and set it only when the row covers the fit apart from the two covariate axes, the gamma and the level. Test the summary, the one-estimand figure and the tipping row. A fit with 10 covariates and 5 folds must get the generic note.

## Plan changes, in order

1. Section 2a, question 4, and `evidence/`: the new fits, a table of comparisons, a PIT criterion, and what was not probed (finding 2).
2. Section 2a, question 1, section 2 and the docs sentence: "checked to 100,000 rows", with the growth for pairwise products. No `n_max` (finding 1).
3. Section 4: the three replaced tests, the "licensed first" assertion, and declared configurations for the cells (finding 5).
4. Sections 0, 1 and 2: the PIT cap is a precaution; describe the statistic as implemented (finding 4).
5. Section 1: the basis of each exemption (finding 6).
6. Section 3, item 4: the stored cause and its three readers (finding 7).
7. Section 2: the regret sentence (finding 3).
8. The header still says "Rev 2".

Items 2 to 8 are text or tests, and no cap, row or label moves. A repeat of the review need read only the new evidence and the stopping table.

## Not checked

No registered study or test suite was run. The sizes above 100,000 rows are extrapolated. The PIT fit at the edge of the old scope was not run at its own size: a fit at 20,000 rows takes minutes. Its stand-in relies on the p^2/n scaling.

The adapted scripts, the batch and the PIT draws are in [evidence/check](evidence/check/). The raw draws of the drift probes went to the row's owner, who adds their summary to `drift.csv`.
