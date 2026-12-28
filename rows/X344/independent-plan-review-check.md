# X344: check of the independent plan challenge

Checked: plan rev 3 at `c3090c63`, against the library at `0c2e4d0b` (run at `581e1a3a`, which changes no file read here). The challenge is `independent-plan-review.md` at `1c4e762a`.
Environment: Python 3.13, the versions of `uv.lock`, one BLAS thread. Scripts and the tried patch are in `evidence-review/`. The patch is a **prototype and not a reviewed change**.

**No finding is a blocker by this check. One is a major: finding 1. The other nine are minor.** Every finding points at something real in the plan. The caps, the study cells and the gates of the plan stand.

| finding | their rating | verdict | checked severity | new or older | must close before code |
| --- | --- | --- | --- | --- | --- |
| 1 the plan counts a density that the dose bound never fits | blocker | confirmed; no fit is licensed wrongly and no cap moves, but covered fits would lose their label | **major** | new, plan only | **yes** |
| 2 a failed control leaves the known defect | blocker | confirmed; it cannot plausibly fire | minor | the defect is on main, the rule is new | no, before the study is declared |
| 3 d^2/n is a bound and not a law | major | confirmed as wording | minor | new | no |
| 4 power of the default library | major | partly confirmed: the power is lower, as the plan says, but no verdict rests on it | minor | new | no, before the study is declared |
| 5 S5 does not "settle" the scaling | major | confirmed as wording | minor | new | no |
| 6 the rank test fails on O5's own law | major | confirmed: rank 8, count 9 | minor | new | no, with the tests |
| 7 the direction of the dose drift | major | partly confirmed: width pushes outward, a strong penalty inward | minor | the penalty is older | no |
| 8 repeated panel fits are licensed | minor | confirmed | minor | the route is on main, the plan's table is wrong | no |
| 9 no global visit verdict exists | minor | confirmed | minor | new | no, with the tests |
| 10 removing the slack fails no column test | minor | confirmed | minor | new | no, with the tests |

"No" means that the finding goes into the same amendment as a line of text or a test.

## 1. The dose bound fits a classifier over the atoms (major)

Confirmed (`routes.py`). On O5's law the mechanism is one multinomial model of 4 classes on 3 columns: `W1`, `W2` and their product. The hazard table is built 0 times, and the limits are bit-identical at `density_bins` 4 and 25. A dose with a continuous part builds the table, and the bound then refuses it (`omitted_variable.py`, `_atomic_policy_doses`). So section 3, item 3, second bullet describes a model that no covered fit has.

**Why not a blocker.**

- The cap is right. It comes from the outcome model, which has 9 columns by the structural count.
- The wrong count is never below the right one, since the bin products only add columns. It can license nothing that the right count refuses.
- The harm is a label withdrawn from a fit that should keep it.

| fit, all licensed on main | cap | plan's count | right count | plan's label | right label |
| --- | ---: | ---: | ---: | --- | --- |
| 2,000 rows, 2 covariates, 13 atoms, main-terms outcome, pairwise mechanism | 9 | 25 | 3 | withdrawn | kept |
| 20,000 rows, 6 covariates, 4 atoms, main-terms outcome, pairwise mechanism | 28 | 33 | 21 | withdrawn | kept |
| the same, 13 atoms | 28 | 87 | 21 | withdrawn | kept |

These fits drift outward, so their limits cover (finding 7 below).

**Fix, tried** (`fix.patch`, `count.py`). When every recorded dose is a declared atom, the outcome model counts k atoms as k arms, as the plan says, and the mechanism counts the covariates alone. Any other dose reads infinite, because no row covers it. On ten fits:

- the counts are 9 for the cell, 27 for 13 atoms with pairwise products in both models, and 104 for the cubic outcome model of the plan's finding 7;
- the cubic fit at 20,000 rows and the pairwise outcome model with 6 covariates (39 columns) lose their label, and every other licensed fit keeps it;
- both limits are bit-identical to main in the nine fits with a bound.

**Plan change.**

- Section 3, item 3: replace the density bullet by the rule above. Drop `_long_expansion`, `_index_only` and the "7".
- Finding 8, sections 1, 2a and 9.3: say "atoms" and not "bins". `dose_bins.py` varied the atoms, so its numbers stand as evidence that more classes push the limits outward. The class count stays outside the cap for that reason, with the row's target fixed at "+1 capped at 3".
- Test 3: drop "a dose with no atoms" and "a density learner that takes the bin index alone". Add the first line of the table above as a fit that must keep its label. It fails under the plan's count.

## 2. The rule for a failed control (minor)

The text is as reported: at 91 rejections or fewer, the rows "stay as they are on main", and main licenses 45 columns of 3 covariates.

It will not fire by chance. The probability of 91 or fewer in 1,000 is 2e-8 at the pilot's .15, 8e-5 at .13 and .011 at .114, the lower 95% limit of the survival pilot. K2's pilots read .33 and .45. If it did fire, users would have what they have today.

The rule is still wrong. A control that does not fire says that the study cannot see the failure. It does not say that wide models are safe, and the pilots of finding 1 say that they are not.

**Plan change.** Section 2a, question 4 and section 5, one table:

| control | size and power cells of that test | outcome |
| --- | --- | --- |
| over-rejects | all pass | the new caps |
| over-rejects | one fails | the caps of the committed cells |
| does not | any | stop: no wider cap; the caps of the committed cells; find out why the control differs from its pilot before the row merges |

A test of the declaration reads the table's outcome from planted gate results.

## 3. The d^2/n scaling (minor)

Correct that d is a count and not the effective number of parameters. Five columns of zeros raise it and change nothing. A cap on it is conservative there, which is what a scope condition needs. The derivation in section 2 is an order-of-magnitude argument, as in X328, and it needs its conditions named.

**Plan change.** Section 2: "for a fit whose information per coefficient stays bounded below, d^2/n bounds the order of the squared standardized bias. The rejection rate need not follow it." Finding 1: "grew with d^2/n in these designs".

My runs at the proposed cap agree with the scaling, also beyond the size of S5. Law C, products alone, d^2/n = .125 to .128, correct model:

| rows | columns | fits | survival: rejects, statistic over df | censoring: rejects, statistic over df |
| ---: | ---: | ---: | --- | --- |
| 2,000 | 16 | 400 | .038 (.010), .88 (.03) | .030 (.009), .81 (.03) |
| 8,000 | 32 | 80 | .013 (.012), .77 (.04) | .050 (.024), .91 (.05) |
| 20,000 | 50 | 48 | .021 (.021), .85 (.06) | .042 (.029), .82 (.07) |

The rates are too rough to read alone. The mean statistic is not, and it does not grow.

## 4. Power of the default library (minor)

The numbers are right and the plan already prints them (finding 6, R1 to R4). The report misses what the label does. `passed` is `False` on a rejection and `None` otherwise (`survival/diagnostics.py:720`, and the text at `:856`): a fit that does not reject certifies nothing. Lower power therefore means fewer warnings, and never a false assurance.

At the larger errors, where the plan's power cells will run, the default library is no weaker than the products alone:

| law and switch | library, 8 covariates | censoring rejections |
| --- | --- | ---: |
| CW, 1.3 | products alone (plan review) | .86 |
| CW, 1.3 | default | .875 (.030; 120) |
| CWc, 1.5 | products alone (plan review) | .85 |
| CWc, 1.5 | default | .875 (.030; 120) |

**Plan change.** Say in the row's sentence that the .75 power was measured with products alone. I recommend four more cells without a gate, the default library at each final switch, about 5 core-hours. They fit the budget of 90 and show the fit that users run.

## 5. What S5 shows (minor)

S5 is one size cell at 8,000 rows. A rate of .02 at 2,000 and .06 at 8,000 would pass both gates. That is acceptable for the claim, which is a ceiling of .075 at every licensed size, and not equal rates. "Cell S5 settles it" says too much.

**Plan change.** "Cell S5 checks the ceiling at a second size." No equality gate is needed. The page states that sizes above 8,000 rest on the scaling, which the 48 fits at 20,000 rows support (table in 3). The remark on S4 is already in the plan (section 5: P1 to P4 hold the covariate cap).

## 6. The rank test on O5 (minor)

Confirmed. `W1` and `W2` are exclusive, so their product is 0. The outcome design has rank 11, less 3 for the atoms: 8. With two independent binary covariates the rank count is 9, and 27 at 13 atoms, equal to the structural count.

The cap stays 9^2/2,000. The structural count is what a user's fit is compared by, so the cell must be counted in the same way.

**Plan change.** Test 3: equality on independent covariates, "at most the count" on O5's law, with 8 and 9 written out.

## 7. The direction of the dose drift (minor)

The identity is right: a fixed error in the representer pulls nu^2 inward, and only the in-sample part pushes outward. I measured both on a law of my own, whose dose depends on six covariates (`sign.py`; 20,000 rows, main-terms outcome, stronger strength, contrast, drift in standard errors, minus at the lower end and plus at the upper is outward).

| mechanism | atoms | draws | lower end | upper end |
| --- | ---: | ---: | ---: | ---: |
| main terms, no penalty | 4 | 60 | -.05 (.01) | +.08 (.01) |
| pairwise, no penalty | 4 | 60 | -.22 (.02) | +.26 (.02) |
| pairwise, C = 1 | 4 | 60 | -.22 (.02) | +.26 (.02) |
| pairwise, no penalty | 13 | 40 | -.61 (.03) | +.68 (.03) |
| pairwise, C = .001 | 4 | 60 | **+.23** (.02) | **-.22** (.02) |
| main terms, C = .001 | 4 | 60 | **+.46** (.02) | **-.44** (.02) |

- Without a strong penalty, more columns and more atoms both push outward. The plan's decision not to cap the atoms holds.
- A strong penalty pulls inward, and more so in the *narrower* model. No count of columns can see it. It is licensed on main today, under the rate condition that the row's sentence already says no cell measured. It is not this row's defect.

**Plan change.** Section 2: "in sample, more columns pushed nu^2 outward on every law tried; shrinkage pulls it inward, and the count does not speak to that".

## 8 to 10

- **8.** A six-node panel fit with ten folds and `repeats=2` is licensed on main on both clocks, because the reading takes the first split. Take "repeats" out of the "refused already" line of section 2a, call it covered, and add the fit to test 7, with the censoring learner unset.
- **9.** The continuous-time registry has a global survival row, a global censoring row and only a per-step visit row, which stays without a cap. Test 6 should use a wide censoring library beside a narrow survival library, and the reverse. A wide visit library must change no verdict.
- **10.** Over the 52 exact boundaries of the four caps up to 100,000 rows, none rounds above its cap. The control "remove the slack" would pass. Test the slack with `np.nextafter` above the cap, and keep the boundary test for "at the cap is inside".

## What the report missed

1. **Minor. A dose fit with default settings is outside the dose row, whatever its columns.** `ratio=None` takes the classifier ratio for a policy on a dose (`TMLE.ratio_route`), and the row covers the density route only. The user must set `ratio="density"` or `density_bins`, although a dose of atoms alone fits no bins. The plan refuses the classifier route correctly. Its docs text should name this, so that a reader does not take the new cap for the cause.

## Recommendation

**Amend, then implement.** Keep the design, the five kinds of count, all caps, all cells and all gates. Close finding 1 in the plan before code. Findings 2, 4 and 5 go in before the study is declared, and the rest with the text and tests they touch.

## Is a repeat challenge due?

**Yes, a short one, under `guide/early-challenge.md`:** the fix of finding 1 changes which dose fits keep their label, and that of finding 2 changes the declared reading of the study. It reads only section 3, item 3 with test 3, and the outcome table of finding 2. No hold is set. The work on the hazard, censoring, visit and panel counts does not wait for it.

## Remediation (plan rev 4)

| finding | result | plan section | reason |
| --- | --- | --- | --- |
| 1 | adopted | 1, 2, 3 item 3, 4 (test 3), 9.3 | the mechanism is counted as one classifier on the covariates; a dose with a continuous part reads infinite; the 13-atom fit must keep its label |
| 2 | adopted | 2a question 4, 4 (test 12), 5 | the outcome table; a failed control gives the caps of the committed cells and stops the row |
| 3 | adopted | 0 (findings 1, 4), 2 | conditions named; the fits at 20,000 rows are cited |
| 4 | adopted | 0 (finding 6), 5 | readings R5 to R8 with the default library at the final switches; the sentence names the model whose power is gated |
| 5 | adopted | 2a question 1, 7 | "checks the ceiling at a second size" |
| 6 | adopted | 4 (test 3) | rank 8, count 9 on O5's law |
| 7 | adopted | 1, 2 | both effects named; the penalty is out of scope |
| 8 | adopted | 2a question 2, 4 (test 7) | `repeats=2` is covered |
| 9 | adopted | 1, 3 item 4, 4 (test 6) | no visit count, because no capped visit verdict exists |
| 10 | adopted | 4 (test 9) | `np.nextafter` tests the slack |
| missed 1 | adopted | 1, 7 | the density route is named beside the cap |
