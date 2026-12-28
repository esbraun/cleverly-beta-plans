# X333: check of the independent plan review

Reviewed: [plan.md](plan.md) rev 4 at cleverly-tmle `0c2e4d0b`. Review: [independent-plan-review.md](independent-plan-review.md).
This session wrote neither. Scripts: [evidence-review/](evidence-review/).

**No blocker. Two majors, M3 and M4, to close in the plan before any code. The direction can stand: report the
estimate and leave out the singular fold's values. The review's stopping condition is not met, because the drift it
found is on main in fits with no singular fold.**

| # | finding | reviewer | verdict | severity here | new or older | close before code |
| --- | --- | --- | --- | --- | --- | --- |
| B1 | the log-ratio estimate still moves with the coding | blocker | confirmed, at most 2e-4 SE, and only at units near 1e5 | minor | older, in every log-ratio fit | no, but fix it in this row |
| B2 | the median over repeats is not free of the coding | blocker | confirmed, up to 0.07 SE in the intercept | minor | older, in the default scheme | the text |
| M1 | R2 also refuses some fits that do not move | major | confirmed on a constructed fit | minor | plan text | the text |
| M2 | the study exclusion overlooks pooled and in-sample cells | major | the reason is wrong, the conclusion holds: no registered draw is refused | minor | plan text | the text |
| M3 | the bootstrap can publish a selected interval | major | confirmed | **major** | new, made by R2 | **yes** |
| M4 | inherited and diagnostic routes are missing | major | confirmed for C-TMLE and DR-TMLE, minor for the rest | **major** | wrong numbers older, the gap is the plan's | **yes** |
| M5 | the tests do not enforce the strongest claims | major | partly confirmed | minor | plan text | the test list |
| m1 | the missing-fold argument needs sampling assumptions | minor | confirmed | minor | plan text | the text |

SE is the reported plug-in standard error.

## B1. A stopping rule that reads the units

Continuous outcome, one empty fold, the plan's independent-columns step in place, inputs of the learner free of
the coding ([b1.py](evidence-review/b1.py), three seeds). Largest difference from coding 0/1, in SE:

| fit | 0/100 | 0/50,000 | 0/300,000 |
| --- | ---: | ---: | ---: |
| fold targeting, one empty fold | 4e-8 | 2e-5 | 1e-4 |
| pooled targeting (the default), the same data | 7e-8 | 3e-5 | 2e-4 |
| fold targeting, every fold holds the feature | 5e-8 | 3e-5 | refused as collinear |

So the reviewer's number is right, and neither a singular fold nor this plan causes it. At ordinary codings it is
invisible. It is the tolerance of the solver, read in the wrong units: section 2a item 4 excludes it.

**Fix, one line, worth taking.** Read the shift on the linear predictor over rows of positive weight, not on `beta`
([fix-b1.patch](evidence-review/fix-b1.patch), [b1_fix.py](evidence-review/b1_fix.py)). At codings 0/1, 0/50,000 and
0/250,000 the estimates then agree to 12 digits, in as many rounds at each, with and without an empty fold, pooled
and by fold. At 0/1 nothing moved in 12 digits. At other codings it moves log-ratio estimates by the
amounts above, so the PR body says so. Two things were not tried: the stratified fluctuation, which stacks one block a stratum and needs
each block's own design, and the same rule in `effect_curves.py:2188-2196`.

## B2. A median taken coefficient by coefficient

Reproduced to the last digit. The same happens on main in the default pooled scheme with no singular fold
([b2.py](evidence-review/b2.py), 5 repeats, eight fits): the fitted value at `V=0` moves by up to 0.067 SE when `V`
becomes `V+1`. The slope agrees in every fit. This follows from the documented rule, a median for each coefficient, and
no fold rule can change it. Refusing repeated fits here, the reviewer's second option, would single out fits that are no worse than the others.

**Change:** section 2 says that each split's headline is free of the coding, and that the median over
repeats keeps this for a coefficient that the recoding only rescales. The repeat test compares
that coefficient. One sentence in `conditional-effects.md` says the same.

## M1. R2 is sufficient, not necessary

Reproduced: a fit whose initial regression already solves the score never moves, and R2 refuses it. With an effect in
the same design `a:V` is 0.087, 0.313 and 0.287 at three codings ([m1_m5.py](evidence-review/m1_m5.py)), so the refusal is right for the design.
**Change:** "the headline then depends on the coding" becomes "can depend". State that R2 reads the design and refuses some fits that happen not to move.

## M2. The registered studies

The plan's reason, that no study fits a fold-targeted projection, does not cover R2 on pooled and in-sample fits.
Every first draw of the ten thin cells with an interaction was redrawn from its registered seed
([m2_sweep.py](evidence-review/m2_sweep.py), 234,000 draws):

| cell | draws | fewest rare rows in an arm |
| --- | ---: | ---: |
| `in_sample_msm_24` | 10,000 | 1 |
| `in_sample_msm_40`, `_80`, `_200` | 10,000 each | 5, 16, 54 |
| `rows_msm`, `rows_logit`, `packed_msm` | 60,000, 10,000, 60,000 | 4, 5, 7 |
| `msm_boot`, `jack_msm`, `refit_msm` | 60,000, 2,000, 2,000 | 9, 9, 11 |

R2 refuses a draw at 0, so it refuses none. The one draw at 1 (replicate 5077) is the one attempt the study already lost as withheld,
and its second attempt has 13 and 11. Dropping any one unit in the two refit cells leaves at least 6. **No rerun, and no change to the refusal counts.**
The dense cells give the feature to half of the rows and were not redrawn, nor were the few `primary` samples. **Change:** section 5 gives this reason.

## M3. The bootstrap after R2 drops replicates

`msm=` with `a:V`, fold targeting, 5 folds, 300 rows, 200 replicates, samples that pass R2
([m3.py](evidence-review/m3.py), [m3_terms.py](evidence-review/m3_terms.py)). Coverage of the 95% percentile interval of `a:V`, truth 1:

| rare share | samples | replicates lost | R2 drops | all kept, as main does | pooled targeting |
| --- | ---: | ---: | ---: | ---: | ---: |
| 10% | 262 | 38% | 0.920 (0.017) | 0.943 (0.014) | 0.924 (0.016) |
| 5% | 189 | 80% | **0.825 (0.028)** | 0.937 (0.018) | 0.894 (0.022) |

Monte Carlo errors in brackets. Dropping as many replicates at random gives 0.884 in the second row, so both the small number left and the selection cost coverage.

What a user sees is milder:

- The interval of `a:V` was withheld in all 189 samples of the second row, by the existing rule on few deciding units, and the bootstrap interval follows that status.
  In the first row it was shown in 49 of 262, which had lost 12% to 49%. There it covered 0.918 (0.039), the same as with all replicates and as pooled.
- The other coefficients keep theirs. The interval of `a` was shown in all 189 samples and covered 0.868 (0.025), against 0.915 with all replicates. A random drop
  of the same size gives 0.868 too, so here the cause is the 39 replicates left of 200, not the selection.
- A cross-fitted bootstrap interval always reads `experimental`, and `supported` already needs no failed refit.

The review's example of two surviving draws is right about the code. It is older and not specific to this row.

**Fix.** Section 8 should answer yes, for this route only. When R2 or R3 drops more than half of the replicates,
withhold the bootstrap interval of every coefficient of the fit, keep the estimate, draws and count, and give the
reason. Half is a reporting policy, not a calibrated limit: these runs show no measurable loss
below it in the intervals shown, and a clear one at 80%. Count R2 and R3 drops apart from other failures. Test one fit on each side of the line.

## M4. Routes

**C-TMLE and DR-TMLE need R2: the major part.** The plan marks them "refuse fold targeting" and stops there. R2 also binds the
default scheme, and there both report a number that depends on the coding. Three arms, 600 rows, arm 1 against arm 0, change to the rare value at 0/1, 1/0,
37.2/41.9 and -1.1/2.3 ([m4_ok.py](evidence-review/m4_ok.py)):

| estimator | rare rows only in the third arm | rare rows in every arm |
| --- | --- | --- |
| TMLE | 0.000, 0.001, 0.021, -0.456 | 0.30996 at all four |
| DR-TMLE | -0.18, -0.50, -0.31, **33.89** (SE 0.22) | 0.07234 at all four |
| C-TMLE, `oat`, per arm | -0.000, -0.025, -0.000, 0.635 | 0.30863 at all four |

Every one of these fits withholds its interval. The estimate is still wrong and ships today.
DR-TMLE inherits `_repeat_draws`, so it would get the check. `CTMLE` overrides it without the new `levels` argument, so every C-TMLE fit would end in a `TypeError`.
**Change:** mark both covered, update the override, and test both columns of the table for each.

**The rest is minor.**

- `ProjectionFluctuation.folds` keeps the empty fold's arbitrary `beta`: (0.151, 0) at 0/1 and (0.022, 0.003) at 37.2/41.9 ([m4.py](evidence-review/m4.py)). The library reads
  only its trace. Store NaN for a fold that R1 leaves out, and give a skipped fold a trace row.
- A fold with no positive weight: confirmed for the log ratio (`DataError`). The difference and identity routes run today. The `ValueError` of the logit `msm=` comes through `_solve_by_fold`,
  outside `solve_with_projection`, so put the rule in the common path and test the logit link too.
- `retarget` with another level than the fit's: every caller in the library passes the fit's own level, so only a direct call reaches it. Run the check in `retarget` when the level differs, or document it.

## M5. Tests

Take: the drift test of B1 at 0/50,000, the repeat test of B2, and equal sets of surviving replicates across codings rather than equal counts. Take both sides of
the 50% line, all three links, and the two estimators of M4.
State the residual rule of the span test: each predicted row scaled to unit norm in the scaled columns.

- **The boundary example** (residual 7.07e-8, under the tolerance 1e-6) is right and harmless. A direction that small needs a coefficient of about 1e6 to show.
- **The fold slice.** `MSMSet.subset` does recompute the unscaled rank, so a fold that passes only the scaled rule still raises, and the plan names no way round it.
  The case is narrow. The whole-sample rule on main is unscaled too and refuses an additive model from a standard deviation of 6e4 ([m5_subset.py](evidence-review/m5_subset.py)).
  Name the way round, or drop the promise that such a fold is reported.

## m1. Sampling assumptions

Confirmed. State independent units, a fixed number of folds and a growing number of units with the feature; with clusters the unit is the cluster.
Say that uniqueness is that of each update, and that the alternation has no proof of convergence, as on main.

## What the review missed

- The DR-TMLE number above is the largest error found in this row, and it needs only the default scheme.
- R2 and R3 fix wrong estimates that ship today, while R1 replaces an error message. They are needed under either direction, so they need not wait for the owner's choice.

## The direction

The review would refuse every affected fit. Its two reasons, B1 and B2, hold just as much for fits that nobody
proposes to refuse. The coordinator chose the direction, so it is the project owner's to settle. R2 and R3 are the same in every option.

| option | what it leads to |
| --- | --- |
| **1. Report the estimate, leave out that fold's values (rev 4, corrected). Recommended** | The fit runs at every coding with a warning. The estimate solves the same equations as any fold-targeted fit. In the plan's trial its spread is 7% over pooled targeting, against 8% with full folds. The interval is mostly withheld: 128 of 128 in the plan's trial. Replicates with an empty fold stay in the bootstrap |
| 2. Refuse a fit with such a fold | A clear error that names the fold and offers pooled targeting, the default, which runs on the same data. Less code. It also refuses fits that return a sound estimate today at codings other than 0/1, and it drops bootstrap replicates with an empty fold, the selection that M3 is about, in fits that lose none under option 1 |
| 3. Two PRs: R2 and R3 first, then option 1 or 2 | The wrong estimates close sooner, and the choice can wait. One more review and CI round |

Option 1 is better on the merits: no theory supports refusing an update that is identified wherever it is used. Its gain is modest, an
estimate that mostly comes without an interval, so option 2 is defensible if a smaller change matters more.

## Next

1. Plan rev 5 closes M3 and M4 and corrects the text for the others.
2. **A repeat of the independent challenge is due** ([early-challenge.md](../../guide/early-challenge.md)), on the changed text only: the fixes change a refusal, when an interval is shown, and by B1 some estimates.
3. No hold: no blocker is left. Code waits for the repeat, as for every statistical row.

## Not run

`strata=`, dose models, sensitivity sweeps, a missing-outcome fit, and bootstrap coverage under other laws than the plan's.

## Remediation (rev 5)

| finding | answer | where |
| --- | --- | --- |
| B1 | adopted, with the stratum blocks and `effect_curves.py` | R6, 3, 4 |
| B2 | adopted as text and test | 2, 4 |
| M1 | adopted | 1 |
| M2 | adopted | 5 |
| M3 | adopted: above half, for this route only | R5, 2a, 3, 4 |
| M4 | adopted: `CTMLE`, `DRTMLE`, NaN fold coefficients, the common path for a fold without weight, `retarget` at another level | 1, 2a.2, 3, 4 |
| M5 | adopted. The promise to report a fold that fails only the unscaled rule is dropped | 3, 4 |
| m1 | adopted | 2 |
| direction | put to Eric on a card; no answer yet | header |
