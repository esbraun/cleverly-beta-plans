# X344 plan review (rev 1)

**Verdict: amend then implement.** The counts, the axis and the caps on the panel and dose rows are sound. The
study is not ready to declare: its size cells do not fit the width they are cited for, and its rule for the wrong laws
does not reach the power the plan assumes.

Plans commit read: `aa135db2`. Code: cleverly-tmle `0c2e4d0b`. Independent plan review, 2026-12-28.

Counts: 1 blocker, 3 majors, 5 minors, 1 nit.

## Checks

| check | result |
| --- | --- |
| 1 code claims | every cited line opened; all land on or within 7 lines of the named object. Findings 4 and 5 are about what the code does |
| 2 theory | orders and signs hold. Minor 8 on one phrase |
| 3 evidence | all numbers match, with two readings overstated (findings 2 and 7) |
| 4 scope | no quality traded for time; refusals explicit. Finding 1 concerns what supports the scope |
| 5 tests | findings 1 and 4 |
| 6 studies | findings 1, 2 and 3 |
| 7 plots and assessment | no finding |
| 8 docs | minor 9 |
| 9 open question | yes, widen the covariate cap in this row, once finding 1 is fixed: the 8-covariate cells exist for the columns anyway |
| 10 nuisances | no finding. The count is a condition of the theory; `CoxHazard` is matched by type only to count it |
| 11 early challenge | all four questions answered; one route is missing (finding 1). Feasibility reruns below hold |

Row checks:

- **a.** As `check_scope_containment` computes them (`_interpretation.py:5256`: the largest passing value per kind, then both
  kinds must hold), the *recorded* configurations give the caps of section 1. `censored_pit`: size max(16^2/2,000, 32^2/8,000) = .128,
  power 16^2/2,000 = .128. Covariates: S4 records 16^2/2,000 = .128 and p/n .008, but the power cells hold the row to 8^2/2,000 and .004.
  `path_pit` survival: size 14^2/2,000 = .098, power 14^2/4,000 = .049. Censoring: power 14^2/8,000 = .0245. `n_min` stays 2,000, 4,000 and
  8,000. The observed-share ranges are read from size cells only and do not depend on the library. The *fitted* widths do not support
  the caps: finding 1.
- **b.** True. The two readings use the event and censoring curves only, and each member is counted or infinite. A treatment model does
  not reach them. Widening is safe on that ground.
- **c.** Atoms as arms is right for the outcome model (rank 9 of 9 at 4 atoms, 27 of 27 at 13). The density count is wrong by one bin column
  (finding 4). Leaving the bins out is safe: the row's declared targets are only `shift +1 capped at 3`, alone or with the natural course
  (`_interpretation.py:3069`), so a downward shift is not covered. On a law of my own with skewed atoms and a covariate-dependent density the drift
  stays outward (table below).
- **d.** Yes. The node hazards fit `outcome_learner` on `history_design(t, include_current=True)` (`longitudinal/hazard.py:1701`, role at `:1747`).
  The censoring nodes fit `censoring_learner`, or `treatment_learner` when it is unset (`estimator.py:9380`). Pooled hazards and joint
  networks are refused by the `procedures` axis.
- **e.** They hold on six laws of mine (table below), highest rate .040.

## Verified plan claims

| claim | verdict |
| --- | --- |
| `columns.csv` (55 rows) and `dose.csv` (120 rows) follow from the per-draw files | recomputed, 0 mismatches |
| committed cells reject .009 to .016; 3-column power .934, .879, .943, .881; oracle .048 to .064; panel .018, .015 | match both `gates.csv` |
| nuisance phase equals the full fit | rerun, `pit_width.py CHECK C 2000 noise 20 1`: statistic and p-value identical |
| 104 columns for every product of three inputs (6 covariates, 4 atoms) | right: 41 without the dose and 63 with it |
| columns allowed in the section 1 table | right at every n |
| pass probabilities at the assumed rates | reproduced: .9999, .993; above .9999, .967; .9999 at .13. The assumed power rates are not supported (finding 2) |
| X336 touches none of `_interpretation.py`, `_design_width.py`, `survival/` | right (`git show --stat 5156b22e`) |
| the wrong laws of `survival-calibration-continuous` run at the first switch size whose noncentrality reaches 20 | **wrong** for NPH and NPHc (finding 2) |
| "The cell gives 9 again" for the density | **wrong**: 7 (finding 4) |
| S1 to S3 and T1 to T3 have d = 16 and 14 | **recorded, not fitted** (finding 1) |

## Numerical checks of this review

Size on correct models at 16 columns, n = 2,000, 600 draws each, nuisance phase only, folds and reading of the study. Command:
`size.py OUT VARIANT KIND P 600 LAW`, a variant of `evidence/pit_width.py` in which the added columns enter the event hazard (+b, -b
alternating) and the censoring hazard (opposite sign). The scratch scripts of this review were deleted; each is described where its numbers appear. A correlated normal column set is not a separate case for main terms: an unpenalized
Cox fit does not change under a linear map of its covariates.

| law | added columns | model | survival | censoring |
| --- | --- | --- | --- | --- |
| C | 13 normal, b = .3 | main | .040 (.008) | .033 (.007) |
| C | 13 standardized lognormal, b = 0 | main | .040 (.008) | .027 (.007) |
| C | 13 standardized lognormal, b = .3 | main | .032 (.007) | .028 (.007) |
| C | 13 indicators of 3% prevalence, b = .8 | main | .022 (.006) | .028 (.007) |
| Ch | 5 indicators of 3% prevalence, b = .8 | interaction, 8 covariates | .030 (.007) | .020 (.006) |
| Cc | 5 standardized lognormal, b = .3 | interaction, 8 covariates | .025 (.006) | .040 (.008) |

stat/df was .81 to .92 and there were 0 errors. So 16 columns hold the size, and the design of section 5 can work once its cells fit 16 columns.

Dose bound with a density that depends on the covariates (discrete hazards with main terms +.7 and -.7, both models correct, n = 2,000, 400 draws,
`dose_bins.py` with that law). Drift of the contrast's lower and upper end at the stronger strength: 4 atoms -.084, +.083; 13 atoms -.182, +.163; 25 atoms
-.270, +.270 (errors .007 to .021). All outward; lowest coverage at either strength .9375 (error .012).

## Findings

**1. Blocker. The size cells with the default library record 16 (or 14) columns and fit 8 (or 7).**
`select_hazard` chooses one member per fold by cross-validated likelihood and refits it (`survival/cox.py:1167`). On a correct main-terms law it
almost always takes the main-terms member.

- Law C, 8 covariates, default library, 16 fits: 315 of 320 selections were `main` (8 columns), 5 were `interaction` (16).
- `CF1` at 2,000 rows, the T1 fit, 4 fits: 143 of 160 selections were `main` (7 columns), 12 `interaction`, 5 `treatment`.

So S1 to S3 measure the test at about 8 columns, and T1 at about 7. The recorded configuration still says 16 and 14, because the count is the
widest member. `check_scope_containment` and tests 7 and 8 then pass, and the caps .128, .049 and .0245 license fits that build all those columns. For
`censored_pit` only S4 and S5 fit the claimed width, both on law C; the competing-cause and heavy-censoring laws have none. For `path_pit` in continuous
time no gated cell does. The support there is 200 to 300 ungated pilot fits. A size gate passes for the wrong reason.
*Fix:* (i) run size cells whose model always builds the columns: `CoxHazard("interaction")` alone on Cc and Ch with 8 covariates, and on CT with 3 (14 columns). Keep the
default-library cells as well, since that is the fit users run. (ii) Record per cell the share of selections of each member and publish it. (iii) Add a design
test that every size cell cited for a columns cap fits that many columns on every fold, with the default-library cell as the control that must fail it.
(iv) Name library selection as a route in section 2a, question 2. The pilots (`Ch` interaction .035, .012; CT interaction .005, .015) and my table say these
cells will pass.

**2. Major. The declared switch search does not give the power that the plan assumes.**
Section 5 says that the registered study declared "the first switch size whose median noncentrality reaches 20", and expects .85 or more from the same search. The
search is a large-sample one (limit fits on 30,000 rows), and it chose NPH .7 and NPHc 1.1. Pilots there read .77 and .81, so a second rule stepped them to
.8 and 1.2 (`survival_calibration_continuous.py`, "Second rerun declaration"; `survival_calibration_continuous_switch.json`). The committed .934 and .943 come from the
second rule. Rerunning the search's pairs with `CoxHazard("interaction")` in place of main terms (median of 4 pairs; 5 noise covariates change it by less than 1):

| law, size | main | interaction | power of the default library, 8 covariates, 2,000 rows |
| --- | ---: | ---: | --- |
| CW 1.1 | 30.2 | 22.7 | **.64** (.044; 120, this review) |
| CWc 1.2 | 32.8 | 21.5 | **.55** (.045; 120, plan) |
| NPH .7 | 20.7 | 20.3 | .82 (.035; 120, this review) |
| NPHc 1.1 | 26.2 | 23.8 | not run; .93 at 1.2 (plan) |

The search therefore returns the old sizes for CW and CWc, or a smaller one for NPH, whichever member the library takes. P4 becomes R1. P3 and P4 pass the .75 gate with
probability 0 at those rates. The pilot of 200 fits would stop the declaration, but the plan has no rule for what follows, so the next size would be
picked by hand. That is the tuning the section says it avoids. Finding 6 of the plan also says "one law of four loses half"; only NPHc and CWc were run with the default
library, and CW loses about a quarter.
*Fix:* declare the whole rule now, as the registered study did: start at the search's size, raise it by .1 until a pilot of at least 400 fits on seeds of its own
reads .85 or more, with a maximum number of steps, and the row's outcome if none passes. State the rule before any of those pilots runs. Run R1 for all four laws at the
old sizes, and put those rates in the row's sentence: at the sizes that main terms detected in 88% of fits, the default library detects .55 to .64 for the censoring curve. Correct
the description of the published rule, finding 6 and the pass-probability table.

**3. Major. The continuous-time path rows have no control.**
K1 shows over-rejection for `censored_pit` only. T1 to T3 have no cell in which `path_pit` in continuous time can be seen to over-reject, and the pilots show none: at 16 columns it
rejects .005 to .015, less than half of the panel's rate. The study could then report a pass from a test that columns do not move, or one that it cannot see moving. The plan's
statement that both kinds of Cox row need the cap rests on theory for this one.
*Fix:* add a control or a declared reading at 45 or more columns on law CT, both clocks, after a pilot of 100 to 200 fits. If it does not over-reject, keep the cap as a precaution and
say so in the row's sentence and on the page. Do not carry over the 45-column figures of `censored_pit`, which section 3 item 5 gives as the reason in the shared `_crowding_of_a_test`.

**4. Major. The density count of section 3, item 3 is one bin column too many, and test 3 fails as written.**
The hazard table holds the bin index and an indicator for each later bin (`learners/density.py:1650-1652`), so `n_hazards` columns of which one repeats the intercept. For 4 atoms it
has 3 bins and 3 columns, of rank 2 beside the intercept. The rule "the bin block in the place of the treatment block and `indicators=True`" counts products with all 3.

| atoms | rank of the fitted density design less the bin block | plan's count | with one column fewer |
| ---: | ---: | ---: | ---: |
| 4 | 7 | 9 | 7 |
| 13 | 25 | 27 | 25 |

The outcome count is right (9 and 27), and the cap reads the larger of the two, so the cap value .0405 stands. The defect withholds a covered fit when the density is the wider model, and
test 3 demands equality with the rank.
*Fix:* pass `n_hazards - 1` indicator columns; handle the learner that takes the bin index alone (`_index_only`, `density.py:1491`), whose block is one numeric column and not an indicator;
correct "The cell gives 9 again". Add the density at 4 and 13 atoms, and an index-only learner, to test 3.

**5. Minor. The declaration of a hazard class needs both calls.**
Section 3, item 1 takes `cleverly_design_columns(columns)` less one. The existing contract also asks for the count without the treatment and keeps the larger of the two
(`_design_width.py:848`, and the last line of `_countable`), because a class may drop the treatment's own column and keep its products. *Fix:* reuse `_declared` and that maximum; add a witness class to test 4.

**6. Minor. `"unread"` on the two Cox records is a reader for old artifacts.**
`ContinuousSurvivalRecord` and `ContinuousLongitudinalRecord` are each built in one place (`engine.py:2352`, `survival/longitudinal.py:2377`) that always fills the count. A default and a live fallback there
serve only results saved before the change, which the repository's compatibility rule excludes. *Fix:* make the fields required and drop the fallback. Keep `"unread"` for `LongitudinalConfig`, where fits without a hazard model leave it
unset. The study's stand-in results (`longitudinal_calibration.py:639` and `:694`) then need the fields too.

**7. Minor. S5's scaling claim rests on 160 pilot fits.** At .038 (.015) the 95% Wilson limit is about .08, so finding 4 of the plan and the third bullet of question 1 should say "consistent with" and not "it carries". S5 settles it.

**8. Minor. "One sign across units" (section 2) is not shown and not needed.** The second-order term follows the curvature of F in its index, which changes sign between units and bins. The argument needs only a mean
of order d/n that does not vanish within a bin. *Fix:* say that.

**9. Minor. Pages and tests left out.** `continuous-time-survival.md:749-752` also states the caps ("3 covariates at 2,000 rows and 6 at 8,000"), so more than the "not counted" sentence changes.
`validation-methods.md:2276` says "Two kinds of row ... count no columns". The unnamed panel page is `longitudinal-tmle.md`, "Calibration of the fitted hazards". `method-evidence/validation-grid.md`
needs a row for the study. In `test_crowded_fits_registry.py`, `test_the_survival_calibration_page_states_the_boundary` (9 covariates at 20,000 rows) and `test_a_capped_row_says_which_models_it_leaves_out` change beside `:173`.

**10. Nit.** `interp:2790`, `:3060` and `:5140` point 2 to 10 lines above the lines they mean.

## Remediation (rev 2)

| finding | result | plan section | reason |
| --- | --- | --- | --- |
| 1 | adopted | 0 (finding 9), 2a, 4 (test 11), 5 | the wide size and power cells use the product model alone, so every fold fits the width. Default-library cells D1 to D3 and T4 stay as gated cells, and the choice of each fold is published |
| 2 | adopted | 0 (finding 6), 5 | a step-up rule with its start, step, pilot size, threshold and end is fixed before any pilot. The four laws at the registered switches are readings (R1 to R4) |
| 3 | adopted | 0 (finding 12), 3 item 5, 5 | control K2. Its pilot with 45 columns rejects .33 (survival) and .45 (censoring), so the test can be seen to over-reject. Each row's sentence takes its reason from its own test |
| 4 | adopted | 3 item 3, 4 (test 3) | h - 1 bin columns; the index-only learner is handled apart |
| 5 | adopted | 3 item 1, 4 (test 4) | reuses `_declared` and the maximum of `_countable` |
| 6 | adopted | 3 item 4 | required fields on the two records |
| 7 | adopted | 0 (finding 4), 2a | "consistent with"; S5 settles it |
| 8 | adopted | 2 | the phrase is replaced |
| 9 | adopted | 4, 7 | the pages and tests are named |
| 10 | adopted | 1, 2 | anchors corrected |

## Repeat review (rev 2)

**Verdict: implement**, with minors 11 to 15 fixed in the text before the declaration. No blocker or major is open.

Plans commit read: `2df8d7b8` (the diff of `plan.md` and `columns.csv` from `aa135db2`, and the remediation table). Counts of new findings: 0 blockers, 0 majors, 5 minors, 0 nits.

| finding | state | check |
| --- | --- | --- |
| 1 | closed | S1 to S5, P1 to P4 and T1 to T3 use one member, so no selection runs and the fitted width is the recorded one. Test 11 reads it from the fits. What is left is minor 11 |
| 2 | closed | the rule fixes start, step, pilot size, threshold and end, and R1 to R4 publish the loss. See (2) below and minors 13 and 14 |
| 3 | closed | K2 covers both clocks, and each row's sentence takes its reason from its own test |
| 4 | closed | see (5) |
| 5 | closed | the maximum of the two readings, with a witness and a control in test 4 |
| 6 | closed | required fields on the two records; `"unread"` stays for a fit without a hazard model and reads infinite |
| 7, 8, 9, 10 | closed | the text is corrected as asked |

### What was checked

1. **Caps.** By the rule of `check_scope_containment` (largest passing value of each kind, then the smaller of the two): `censored_pit` size 16^2/2,000 = 32^2/8,000 = .128, power .128. `path_pit` survival: size 14^2/2,000 = .098, power 14^2/4,000 = .049. Censoring: power 14^2/8,000 = .0245.
   Covariates: S4 gives .128 and .008, and P1 to P4 hold the row to 8^2/2,000 and 8/2,000. All equal section 1.
2. **The step-up rule** changes the size of the error in the *wrong* laws only. No size cell, threshold, bin rule or correct law depends on it, so it cannot tune the test to hold its size, and the size reached is published beside the rates at the registered switches. It is reachable: with products alone, 200 draws each (`SWITCH=... pit_width.py OUT LAW 2000 inter 16 200 3`), CW at 1.3 rejects .860 (.025) and CWc at 1.5 rejects .850 (.025). NPH and NPHc read .915 and .910 at their starts.
   A pilot of 400 at .85 or more has probability .006 at a true power of .80, .065 at .82, .53 at .85 and .90 at .87. The gate then passes with .967, .9998 and 1 at .80, .82 and .85. So the figures of the plan are right, and a lucky pilot does no harm unless the true power is below about .80.
3. **Controls.** K1 passes with probability above .9999 at .15 and .9999 at .13. K2's pilot (`CF1-2000-main-38`) reads .33 (.047) and .45 (.050), 100 fits; at .24, two errors below the lower one, the gate still passes with probability above .9999. 38 noise covariates beside the 7 columns of the design make 45, and 41 covariates. Both are powered.
4. **Joint pass probability.** 20 size, 6 power and 4 control readings match the cell table. .99991^20 x power^6 x control^4 = .998; with two size readings at .055 and one power reading at .80, .952. Both reproduce.
5. **Density count.** With h - 1 bin columns the count equals the rank of the design less the bin block for 2, 3, 4 and 13 atoms at degrees 1, 2 and 3 (for 4 atoms: 2, 7, 9). The index-only form with `indicators=False` agrees at 3, 4 and 13 atoms. It overcounts only at 2 atoms (5 against 3 at degree 2), where the index is constant; that is on the safe side, and test 3 should not use that case.
6. **Red cells.** Consistent on the ceiling, on power and on the default-library cells. Two gaps: minors 11 and 12.
7. **Numbers.** All 68 rows of `columns.csv` recompute from the per-draw files with 0 mismatches, and findings 6 and 12 quote them correctly.

### New findings

**11. Minor. Containment alone does not enforce the declared fallback.** The rows also cite D1 to D3 and T4, which record 16 and 14 columns and pass as size cells. If S1 to S4 fail and D1 to D3 pass, `check_scope_containment` and test 8 still return .128. The same holds if S5 alone fails, since S1 to S4 give .128 too, although the failed cell is inside the scope at 8,000 rows.
The plan's text gives the right outcome (3^2/2,000), but only by hand. *Fix:* in section 5 name the cells of each cap (S1 to S5 and P for `censored_pit`; T1 to T3 for `path_pit`), say that any red one of them, S5 included, moves that curve to the fallback, and make test 8 recompute the columns cap from those cells only and require all of them to pass. Control: swap in the default-library cells.

**12. Minor. The red reading of the controls is incomplete.** Section 5 says a red K2 "leaves the continuous-time path rows at today's caps", but today these rows have no columns cap, while section 2a, question 4 does not name K2 or the D and T4 cells. A red K1 "stops the row with no change", which would also drop the panel and dose caps, whose evidence is their own (findings 5 and 7).
*Fix:* a red K2 gives 7^2/4,000 and 7^2/8,000, or no columns axis; choose one and state it in both places. Add the D and T4 rule to question 4. Say whether a red K1 stops the two rows that need no study, and why.

**13. Minor. The target time moves with the switch.** The study's target is each law's t80, fixed for the registered switch. At a larger switch it is earlier: CW 1.0815 at 1.1 and 1.039 at 1.3; CWc .8755 at 1.2 and .817 at 1.6 (`laws.t80`). The pilots here and in the plan kept the registered time, which `pit_width.py` reads from `TARGET_TIME`.
*Fix:* say in the rule that each step recomputes t80 for the new law, in the pilots and in the declared cells, and that R1 to R4 keep the registered times. The knots do not move.

**14. Minor. The pilots seen before the rule are understated.** Section 5 says one pilot was seen before the rule was written (CWc at 1.6). Finding 6 also reports the starting sizes of all four laws with products (.915, .910, .56, .52), and this review adds CW at 1.3 and CWc at 1.5. *Fix:* list them all as seen and unused. The fresh 400-fit pilots decide.

**15. Minor. The assumed size rate is not "above every pilot".** The table says the highest rate is .045 at 20 columns and .040 at 16. `columns.csv` has .052 at 20 columns (Ch, survival, 600 fits) and, at 16 columns on a clock that is correct, .050 (.015; NPHc, censoring, 200 fits) and .045 (.015; CW, survival, 200 fits). These agree with a rate below .05 within their error, so the pass probability stands. *Fix:* quote them, or restrict the sentence to the pilots of 600 fits or more at 16 columns.

### Remediation (rev 3)

| finding | result | plan section | reason |
| --- | --- | --- | --- |
| 11 | adopted | 4 (test 8), 5 | each cap names its cells, all must pass, and the test reads those only |
| 12 | adopted | 2a question 4, 5 | each control governs its own test. The panel and dose caps stand on their own measurements |
| 13 | adopted | 5 | t80 is recomputed at each step |
| 14 | adopted | 5 | all pilots seen are listed |
| 15 | adopted | 5 | the sentence names the pilots it means |
