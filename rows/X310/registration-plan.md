# X310: how the two-fold study registers

Rev 4, 2026-12-24. The gates, seeds, looks and readings are fixed by [declaration.md](declaration.md) and do not change here.
Inputs: the readings in [readings/](readings/), the rows on the checkpoint branches, and branch `claude/x310-two-fold` with main merged.

## 0. Two facts found while preparing

**The `TMLE` readings describe an earlier standard error.** The rows were drawn at `feec0717`. Refitted on the merged tree (`6ca18fa2`), 516 stored fits of
all cells give the same estimate bit for bit, and `LTMLE`, `SequentialDR`, `LongitudinalIPSI` and `BlipProjection` the same standard error too. `TMLE`'s moved:
PR #1257 (X151-F18, arm leverage correction and calibrated variance propensity). Section 5 says what is done about it.

**`blip:cs` rejects the fold ordering** (`reversed_folds: true` in every reading that holds the cell; no reading note says so). On the A1 intercept the excess at
five folds is -0.0004 and at two folds -0.027. The plan says of a rejection both that it "makes that estimator's axis exact-match" (section 5.2) and that it limits
an *extension* to the measured counts (section 1). The declared code does the second, and no row is extended. The first text would make the G66 rows
exact. Settled by Eric on 2026-12-24: the rows keep "at least", and [plan.md](plan.md), section 5.2, says so. The page prints the reversal.

## 1. Form: a decision study, not a `StudyRecord`

The declaration packages the results as a registered study because "a support row can cite only a registered study". No estimator reached "no K defect", and
`BlipProjection` cannot reach it any more, so no support row will cite this study. Its job is the one `snmm_few_folds` did for the SNMM: it tests the constants of a
refusal. That study is the precedent, in form and in wording (`structural-dynamic-effects.md`: "it is a decision study ... and no support row cites it").

A `StudyRecord` would need one replicate count for all primary scenarios (`registry.py`, `replicates_of`; this study has 4,000 to 48,000 draws a cell), truth gates that the
declaration does not have, and a second copy of the verdicts in the framework's tables. It would add no check on the verdicts that matter, which compare fold counts.

This departs from the declaration in packaging only. The docstring of `two_fold.py` ("Publication"), `PUBLICATION_POLICY` and the page say so.
What must not be lost is that a red reading is published red and has an owner. The red-cell ledger reads `StudyRecord`s only, and refuses an owner without a ledger
row, so the evidence page prints every gate, clause and calibration reading, red ones included, and an ordinary roadmap item for X310 lists the red ones. A test
compares both with `reading.json`.

## 2. Files under `tests/canonical/two_fold/`

| file | content |
| --- | --- |
| `pilot/`, `sizing.json` | there already |
| `rows/{estimator}.parquet` | every per-fit row of every stream as drawn, with a `stream` column. zstd 15, without the timings: tmle 13, ltmle 40, sdr 45, ipsi 21, blip 78 MB. `blip` splits by cell, since its second look adds rows. The interval ends stay: only 39% can be rebuilt bit for bit |
| `reading.json` | the output of `two_fold_run read` over all inputs at the run commit `feec0717` |
| `bounds.json` | what `reading.json` leaves out: the bootstrap bounds behind each coverage clause and each fold-ordering test, and the numbers of each control |
| `run.json` | the run keys of the inputs (commit, code hashes, libraries, lock, stream, draws) and CPU-hours by cell |
| `tmle-current-se.json` | section 5 |

Steps, once the last two runs are read:

1. At `feec0717`, run `read` with every input directory. For the settled cells its gates, clauses and numbers must equal `readings/stage-2.json`.
   A difference stops the registration.
2. A `package` command on the merged branch writes the row files, checks that rows in equals rows out by stream and cell, and recomputes the bounds with the declared
   seeds. It must reproduce every word of `reading.json` before it writes `bounds.json`. It fits nothing.
3. The checkpoint branches go once main holds the files and the tests below pass there.

`read` refuses rows drawn on other code. The stopping and outcome logic inside `read()` moves to a function that both entries call, and the packaged entry skips only the
comparison with the checkout. CPU-hours come from the rows when they hold timings and from `run.json` otherwise.

## 3. Tests

| test | where |
| --- | --- |
| every point value (excess, shift, coverage and its difference, SE ratio, blow-up counts) recomputes from the rows and equals `reading.json` to rounding | artifact tier, 3.13 only |
| every gate, clause, ordering, control and calibration word follows from the numbers of `reading.json` and `bounds.json` by the declared rules, and every outcome from the words | fast |
| the 50,000-resample bootstrap of `ipsi:cs` repeats, including its under-covering clause, which decides an outcome | artifact tier if it fits the time budget, else fewer estimands |
| the whole reading from the package | a documented command, run once before the PR and named on the page. No CI schedule covers a decision study |
| mutation controls: a flipped word, a dropped draw and a swapped fold count each fail | fast |
| the page's tables and the roadmap's list equal `reading.json` | docs |

The new module joins `tests/tiers.py`, `tests/docs_map.py` and the time budget.

## 4. What the outcomes change

| item | effect |
| --- | --- |
| fold counts in `_support_folds.py` | none for the four settled estimators. Only "no K defect" extends a row, and a five-fold pass does not |
| claim at n = 500 | none |
| label of a two-fold fit | `experimental`, or a refusal: Eric's open card |
| rows measured at two to four folds | T04 (targets by fold) and T59 (folds capped by the design) keep their support either way. If `LTMLE` refuses, G48, G49 and G50 lose it until rerun at five folds. If `TMLE` refuses, so does `T-point-shift-learned-density`, measured at three |
| alternative that a message names | five folds, for all four. Eleven repeats may join for `SequentialDR` and `LongitudinalIPSI` if brief 7 reads them clean |

The three-fold row is not on Eric's card. It goes into the reply that reports this plan.

## 5. `TMLE`'s new standard error

The estimates did not move, so the shift and the error variance stand. The excess, the coverage and the SE ratio read the standard error. The rows of `tmle:cs` are refitted
in full on the merged tree (about 40 CPU-minutes) and those of `tmle:ad` on a sample, paired with the stored rows. This is a probe of how far the declared
reading describes the shipped interval, not a second verdict. The declared outcome stays, and the probe stands beside it on the page.

- If the gates of `tmle:cs` and the direction of `tmle:ad` agree, the study stands for `TMLE`, with one sentence on the change.
- If they do not, `TMLE`'s outcome does not describe the shipped interval. A new declared run of `TMLE` alone is then needed before a refusal can rest on it.

## 6. T02 at five folds, before the merge

With the fold count in the key, a plain ATE `TMLE` at five folds goes from `supported` to `experimental`, and so does every cross-fitted `rank_exposures`, because
`canonical-cvtmle` ran ten folds only. This study may not lift it (section 4). T02 needs a five-fold arm: the laws, sizes, gates and property families of
`canonical-cvtmle` with `N_FOLDS = 5` on new seeds, without the reported `fold_policy` family and with no comparator planned.

- `T02.binary` also licenses the simultaneous band, and an at-least key allows no second row for the band: a ten-fold fit would match both, which the classifier
  refuses. So the arm includes the joint-coverage cell of `default-simultaneous-bands` at five folds, and the one row goes to 5.
- `POINT_RATIOS["T02.binary"]` cites `canonical-cvtmle`, so the arm measures the risk ratio and the odds ratio too, and the citation adds it.
- It has a `StudyRecord`, since T02 cites it, and its own declaration, design review and runner brief. GLM learners make it a short cloud run.

## 7. Docs

- A section "One split of two folds" in `docs/technical-reference/cv-tmle.md`, after the fold count in the support label. The method-evidence folder holds registered
  studies only, and tests check that. "The page" above means this section: design, gates, a results table per estimator, calibration readings with their
  diagnoses, controls, repeats, and limits. The limits name: n = 500 only; how far the answer moves with the seed; the error variance at two folds against ten; the withheld share of
  the present-law cells (52% to 54% at two folds, 26% at five and 18% at ten for `LTMLE` and `SequentialDR`); failed fits.
- `cv-tmle.md`, `longitudinal-tmle.md` and the user guide's fold passage: two or three sentences with the finding, and the advice of ten folds, or repeats.
- With a refusal: the list in [plan.md](plan.md), section 7.

## 8. Order

1. The probe of section 5.
2. Page, user-guide passages, packaging command and tests, for the four settled estimators, with `BlipProjection` marked open.
3. T02 at five folds: declaration, design review, runner brief.
4. Eric's card: implement the refusal, or leave the label.
5. Implementation review, docs review, fixes.
6. Briefs 6 and 7 are read by the study's thread: final `read`, package, `BlipProjection`'s part, PR.

## 9. What is built (rev 3, 4)

**The refusal.** The engine reads the realized split before any learner. Departures from [plan.md](plan.md), section 7 and Q1, and their reasons:

- `SurvivalCTMLE` and `SurvivalDRTMLE` are not refused, though Q1 lists them. Eric's card names four estimators, and the study did not fit these two. They take `LTMLE`'s split, so
  the page says they are unmeasured. The other subclasses with their own correction, and the nuisance fits inside EP, dose-response and blip, are not refused either.
- `TMLE` runs at two to four folds only with fold targeting and fold evaluation together (`fold-targeted-cvtmle` measured it) or where the strata of replicate weights cap five or more
  declared folds (`replicate-weight-tmle` measured it). `cv_evaluation=True` alone is refused. The three longitudinal estimators have no such exception.
- Two or more distinct splits run. Brief 7 read no excess variance or lost coverage in the repeats of `SequentialDR` and `LongitudinalIPSI`, so this stays (2026-12-27).
- The refusal covers `T-point-shift-learned-density` at three folds, which its study passed at n = 3,000. G48, G49, G50 and that row keep their table counts, so their five-fold
  fits read `supported`; only their fits below five folds are gone. This is milder than section 4 and the card say.

**Tests.** `tests/few-fold-modules.txt` lists the fold-mechanics tests that keep a small count. `test_few_folds.py` runs at the shipped floor: one test per exception, and a table of every
internal fit of the four engines in `src`, so a new one must be declared.

**The independent review** ([report](independent-review.md), [check](independent-review-check.md)) and what became of each finding:

| finding | outcome |
| --- | --- |
| 1 | the marker of a refuter's splits is private (`_FitSplits`) and out of `__all__` |
| 2 | `retarget` refuses nuisances of a fold count that its estimator does not realize |
| 3 | no change to the key. A test pins that a longitudinal refit on copies or mixed counts reads experimental with no key |
| 4 | a repeated `frozen_seeds` entry is refused in `TMLE` and the longitudinal engines, as in `StructuralNestedMean` |
| 5 | the page states the conditions, the source (Velez 2026, Theorems 1, 3 and 5, read first-hand), that nothing was measured above ten folds, and the reversal in `blip:cs`. The G66 rows stay "at least" (Eric, 2026-12-24) |
| 6 | section 5's condition is met, so `TMLE` gets a new declared run at the present standard error (round 2, declared by the study's thread). The page says that the declared verdicts describe the earlier one |
| 7 | tests read the committed package and the real page. They fail until the study is packed. `tmle-current-se.json` is committed and tested against the page. The roadmap item is still to write, with the final reading |
| 8 | the docstring names the grid, and a test bounds its miss |
| 9 | the reading refuses a draw past the declared last one and an undeclared repeat count |
| 10 | the page says "about", for a centered normal error |

**Package.** Rows are packed by cell (`rows/<cell>-{estimates,fits,draws}.parquet`), not by estimator. The command takes well over 30 minutes on the real rows.

## Review

Rev 1 was reviewed in a fresh context (Opus, 2026-12-24): two blockers (the T02 row split; the unreported fold reversal), eight should-fix, four nits. Rev 2 takes all of them. Section 0's
first fact was found after that review.
