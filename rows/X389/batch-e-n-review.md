# Second review of batches E and N, after their merge

2026-12-30. An independent review of two merged batches of small repairs in cleverly-tmle: batch E (#1360: X248, X249, X254, X256, X277, X278, X279, X280) and batch N (#1367: X363, X365, X368, X377, X378). The findings were written before the batches' own reviews were opened. "Before" is each merge's first parent.

**Verdict.** No fit moved that a row did not mean to move, and every row does what its scope asks, with five faults left over. None changes an estimate, an interval or a displayed label. All five are repaired in [X389](scope.md) and [X390](../X390/scope.md).

| severity | count | findings |
| --- | ---: | --- |
| blocker | 0 | |
| major | 4 | 1, 2, 3, 4 |
| minor | 1 | 5 |
| nit | 1 | 6, not repaired |

The batches' own reviews found none of the six. Batch E's two reviews crossed 479 questions with the preview, but no mediation, restricted-mean, Markov or known-probability time-to-event design. Batch N's reviews checked the copies in ordinary contrasts, not in restricted differences.

## Findings

| # | row | input | what happens | origin |
| --- | --- | --- | --- | --- |
| 1, major | X278 | `MediatedTreatment` with a continuous outcome, all three mediation targets | the `tmle` row says "`q_bounds=(lower, upper)` or `cross_fit=False`". The second is refused: the engine rescales the outcome in sample too | batch E. Before it the row had no hint, which was wrong too |
| 2, major | X277 | `RegimeMean` or `RegimeContrast` with `restricted_horizons=`, survival or competing risks | `ipsi` is listed as available. Every call stops with `TypeError: IPSI got an unexpected keyword argument 'restricted_horizons'` | older, missed |
| 3, major | X277 | `LongitudinalTreatment(markov_order=...)` | `parametric_gformula` is listed as available. The fit refuses at every setting | older, missed |
| 4, major | X277 | `TimeToEvent(treatment_probabilities=...)` with `IncrementalMean` | the list, the preview and the fit stop with `IndexError: tuple index out of range`, for every method. The check asks for a declared mechanism at each time, and the design declares one, at baseline | older, missed |
| 5, minor | X363 | LTMLE or SDR on a survival outcome with `restricted_horizons=`, where the restricted difference holds one risk of each regimen and the first risk has few effective rows | in a retained draw the copied risks keep the report's support record. A replay writes the few-rows reason twice (once before the batch), or keeps it at a bound where the count is enough, and misses the truncation reason | partly batch N |
| 6, nit | X363 | the same contrast in the main result | its reason says "No registered study covers this configuration" twice, because the two inputs' reasons are joined. Same before and after | older, not repaired |

Findings 1 to 4 make one sentence of batch E's release note false for those designs: "An available row without an `only` hint accepts the method defaults."

## A decision that was checked

X378 covers longitudinal fits only. A point fit still refuses a clash of final names after the user's policy function has run, with a message that does not name the two declarations. The batch's plan says so and gives the reason: no estimate is lost, and an earlier check would reorder the preflight. That holds, and the closed row records it.

## What was checked

- **Fits.** 39 kinds of fit, on two samples each (360 and 170 rows), before and after each batch: point, collaborative, DR-TMLE, mediation, adaptive IPTW, LTMLE and SDR, with weights, clusters, survival, restricted means, repeats, bootstrap, jackknife, fold-average doses and mixed visits. Estimates, standard errors, intervals, statuses, labels, reasons, influence curves, bootstrap draws, summaries, warnings, truncation replays and balance tables. Batch E: no difference. Batch N: only the changes its rows ask for, which are the support records of the copies (X363) and a balance table where the fit had stopped with an `AssertionError` (X377).
- **The list of methods.** About 500 designs and questions crossed with the preview, in both directions. No row refuses a method that fits. Findings 1 to 4 are the false offers.
- **Tests.** Each repair was taken out in a copy of the source. The rows' own tests failed every time: X254, X277, X278, X279, X363 (fit, retained draws, replay), X365, X377, X378 (fit, preview, order of refusals). The five study design modules of X368 pass.
- **Docs.** The assessment transcript (X248), the quickstart tables (X249), the error text for a method that cannot fit, and the two user-guide passages of batch N match the live output. X280's old spelling is gone.

## What was not checked

- No study was rerun. Neither batch changes a study's numbers.
- The calibration of the weights on a mixed visit with a zero-weight cell was read, and its tests pass. It was not run on data of our own.

## The repair

Branch `claude/project-thread-4peqwa`. The same 39 fits are identical to main, apart from the support records of finding 5. Of the designs crossed again, none of the four false rows is left. Each new test fails when its repair is taken out. The fourth repair admits a fit that stopped before: its IPW estimate equals a hand-computed weighted mean, and the hazard TMLE agrees with the known risks of a simulated law.
