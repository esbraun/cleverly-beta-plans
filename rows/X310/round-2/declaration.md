# X310 round 2: `TMLE` again, at its present standard error

Rev 3, 2026-12-24, after [two design reviews](design-review.md). Run commit: `5c34d8f9` (`claude/x310-run-3`; nobody pushes to it). Second round of `two-fold-single-split`. Declared in `tests/studies/two_fold.py` ("Round 2") on cleverly-tmle branch
`claude/x310-tmle-round-2`; the driver takes it as `two_fold_run draw --round 2`.

## Why

PR #1257 (X151-F18) changed `TMLE`'s standard error after the first round was drawn. A paired refit of the stored draws reproduced every estimate and moved the
two-fold excess of `tmle:cs` from 0.028 (pass) to 0.070 (defect). [registration-plan.md](../registration-plan.md), section 5, asks for a new declared run
of `TMLE` in that case, and [the check of the independent review](../independent-review-check.md), finding 6, says why: above all, five folds in `tmle:ad` (the
Super Learner cell) were never read at the present standard error, and the refusal sends users to five folds. `five-fold-cvtmle` read five folds with other learners.

## What is the same, and what is new

| item | round 2 |
| --- | --- |
| cells | `tmle:cs`, `tmle:ad` |
| laws, learners, fits per draw, gates, margins, levels, clause, calibration, outcome table | those of [the declaration](../declaration.md), unchanged |
| looks | `tmle:cs` 12,000 and 48,000 draws, `tmle:ad` first look 5,000, all unchanged. **The last look of `tmle:ad` is 40,000 draws, not 20,000** ("The size") |
| seed roots | 2026122405 (draws), 2026122406 (controls), used by no other study. A draw of round 1 returns only by a chance collision of 31-bit seeds |
| controls | the seven on these two cells, run again: they fit `TMLE`, so round 1 read them at the earlier standard error |
| conditional stage | none (below) |
| reported cells | none |
| pooling | none. A reading refuses inputs of both rounds |

## What is known beforehand

The refit was read before this declaration. No margin or level was changed on that account, and the new draws are independent of the refitted ones.

| cell | two-fold excess | coverage, two and ten folds | likely line |
| --- | --- | --- | --- |
| `tmle:cs` | 0.07 | 0.949, 0.956 | K sensitivity |
| `tmle:ad` | about 0.13 | 0.939, 0.957 | K defect (round 1: not shown to cover) |

**The size.** The gate that matters most is the five-fold excess of `tmle:ad`, margin 0.04. Round 1 put it at 0.0108 (SE 0.0038, 20,000 draws). A paired refit of 285 of those draws
moves the log ratio by 0.0133 (SE 0.0066). The expected value is 0.024 (SE 0.008). Chance that five folds pass, 150 simulations a line ([review](design-review.md), finding 1):

| true five-fold excess | by 20,000 draws | by 40,000 draws |
| --- | --- | --- |
| 0.020 | 1.00 | 1.00 |
| 0.024 | 0.95 | 1.00 |
| 0.028 | 0.63 | 0.95 |
| 0.032 | 0.30 | 0.59 |
| 0.040 (the margin) | 0.01 | 0.00 |
| averaged over the error of the expected value | 0.74 | 0.84 |

So the last look is 40,000 draws. This was set before any draw of round 2, and it moves no margin or level. The other verdicts have more room: every control returned its verdict
in every simulation at the present standard error (40 in `tmle:cs`, 200 in `tmle:ad`).

**No conditional stage.** The declared conditional stage exists to name a refusal's alternative, and the refusal already names five folds. Round 1 read eleven repeats of
two folds as not clean for `TMLE`, because the shift in `tmle:ad` stayed undetermined at -0.10. That is not a finding that repeats fail. The shift reads the estimates and the spread of the ten-fold error, never the standard error, so the
present standard error does not change that reading. The page must say three things about repeats: they were not shown to repair two folds, two to ten splits were never measured,
and the excess, coverage and SE ratio of the repeated fits belong to the earlier standard error. It must not offer a repeated fit as an alternative.

## What each outcome does

| reading of round 2 | consequence |
| --- | --- |
| five folds pass both cells | the refusal's advice (five folds) holds for `TMLE` at the present standard error |
| five folds a defect in a cell | the advice fails: the registration stops, and the finding goes to Eric with its coverage numbers. Another alternative, such as ten folds alone or repeats, needs a declaration of its own |
| five folds undetermined after the last look | the page prints the estimate with its bounds and does not say that five folds pass in that cell. The error message keeps five folds, which then rest on the pass in the other cell if there is one, on `five-fold-cvtmle` and on round 1; Eric is told, and decides if he wants more draws under a new declaration |
| two folds `k_defect`, `not_shown_to_cover`, `k_sensitivity` or `undetermined` | the refusal of one two-fold split stands for `TMLE` |
| two folds `no_k_defect` | the refusal of `TMLE` loses its measured ground. It goes back to Eric |
| a control does not return its verdict | no outcome. The instrument is diagnosed first |

A calibration reading follows the routes of the first declaration. The ten-fold SE ratio of `tmle:ad` should be about 1.04, so *over-conservative* is possible at the first look.

For the shipped interval round 2 governs, also where it is less favourable than round 1. Both rounds go on the page side by side: round 1 as the declared reading of the earlier standard error, round 2 as that of the shipped one.

## Order of the run

`read` takes `tmle:ad` only when `tmle:cs` is done, so the stages are:

1. controls, and the first look of both cells;
2. the second look of `tmle:cs`, if its reading asks for it (about an even chance, for the coverage clause; about 3 CPU-h);
3. the second look of `tmle:ad`, if its reading asks for it, at the fold counts that the reading names. It is almost certain, because the two-fold
   shift of round 1 was -0.094 against a margin of 0.10.

The row thread reads between the stages.

Cost at round 1's cloud rate: about 140 CPU-h for stage 1, 3 for stage 2, and at most 480 for stage 3, or about 360 if two folds stop at the first look: about 620 at most.
