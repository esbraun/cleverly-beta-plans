# X336 design review of `replicate-thin-projections`

**Verdict: queue after fixes.** No blocker and five should-fix findings. Findings 1 and 2 change a law, so apply them before the sizing pilot. With a correct estimator all gated cells pass together with probability of at least .99. The controls are the fits that main reports.

Reviewed at cleverly-tmle `d3e71287`, against main `36006ebb`. The study has not run.

## Gated cells

"Expected" is the coverage I expect from a correct estimator. It comes from the working law of each fitted sample (400 a cell) and, for the point cells, a unit-level simulation of the study's error law with 25,000 draws. "Seen" pools the 1,600 trial fits and my 400. Pass probability covers the coverage and SE-ratio gates at 60,000 fits, at the expected values.

| cell | target | expected | seen (standard error) | pass | first-order control: seen, power | smallest cell of a fit |
| --- | --- | --- | --- | --- | --- | --- |
| `proj_jkn` | V | .952 to .956 | .950 (.005) | > .999 | .885, 1 | 22 treated and 33 untreated thin rows |
| `proj_fill` | V | .952 to .956 | .962 (.004) | > .999 | .89, 1 | 22 and 34 |
| `proj_fill` | joint test | .050 | .047 (.005) | > .999 | rejects .10, 1 | the same |
| `proj_brr` | V | .950 to .953 | .952 (.005) | > .999 | .89, 1 | 22 and 33 |
| `msm_boot` | V | .952 to .955 | .955 (.005) | > .999 | .90, 1 | 22 and 33 |
| `msm_boot` | A V | .950 to .955 | .957 (.005) | > .999 | .90, 1 | 22 and 33 |
| `ltmle_jkn` | V | .955 | .950 (.005) | > .999 | .89, 1 | 22 followers of each regimen |
| `ltmle_jkn` | regimen times V | .954 | .951 (.005) | > .999 | .91, 1 | 22 of each |
| `score_brr` | calibration of V | .950 to .953 | .946 (.005) | > .999 | .88, 1 | 22 and 33 |
| `score_brr` | risk difference | .942 to .950 | .944 (.005) | > .99 | none | every row |
| `dense_jkn` | intercept | .950 | .954 (.005) | > .999 | none | 384 and 576 |
| `dense_jkn` | V | .950 | .946 (.005) | > .999 | none | 384 and 576 |

**All together: at least .99.** The cells share no draws, and the chances of a miss add up to less than .01. The other gates add nothing to that:

- Withheld: no attempt of 11,200 was lost.
- Width: the largest true ratio is 1.003, against 1.005, with a Monte Carlo error below .0001.
- Primary phase at 2,000 fits: bias is at most .1 SD against .25, and coverage near .95 clears the .90 floor.

**What this probability does not say.** It assumes that the rule works as derived. The fits seen so far cannot show that: from 2,000 fits alone, the predictive chance of a pass is .70 to .99 a gate. The gate is sharp. A thin cell passes with probability .30 at a true coverage of .942, .71 at .943, .95 at .944 and .996 at .945. The pilot of 20,000 (standard error .0015) is needed.

### Cells that the trial fits put at risk

**`msm_boot`, SE ratio 1.056 (V) and 1.047 (A V): Monte Carlo error.**

- V is a contrast in the untreated arm, which holds no shared effect. There the rule's expectation is exact, and the SD follows from the law. The root-mean-square SE of 400 fits is 1.008 of the theoretical SD for V and 1.010 for A V, each with an error of .017.
- On the same fits, the bootstrap's SE is within .3% of the SE under a JKn or BRR form. A shift that belongs to the bootstrap is excluded.
- A V, `proj_brr` V and `score_brr` V have one estimand and one data law. Their trial ratios are 1.047, 1.022 and .987.
- The two high numbers come from the same 1,600 samples and share the untreated thin rows, so they are one event of about 2.5 standard errors.
- At a true ratio of 1.01 the gate passes with probability 1. It passes with probability .98 even at 1.055.

**`score_brr`, risk difference, coverage .9425: a small real shift, inside the band.** See finding 4.

**Shared effect U.** It raises the variance of a thin effect 17% to 19% above the SE that independent rows would give. The rule reads unit totals and picks this up: the unit-level simulation gives an SE ratio of 1.00 and coverage of .950 to .952.

## Would the gates catch a wrong rule?

Each row changes the rule on the same 400 fits a cell. The ratio is the changed SE over the shipped SE. A gate sees a ratio below .939 or above 1.062.

| wrong rule | effect | caught? |
| --- | --- | --- |
| no correction, the design's degrees of freedom (the control) | coverage .88 to .91 | yes, every thin target |
| no correction, the right degrees of freedom | ratio .91 to .93; .990 in `proj_fill` | yes, except in `proj_fill` |
| shipped SE, the design's degrees of freedom | working coverage .89 to .92 | yes |
| shipped SE, half the degrees of freedom | working coverage .98 to .99 | yes |
| shipped SE, K - 1 degrees of freedom | .93 in `proj_fill`, .950 to .954 elsewhere | in `proj_fill` only |
| **strata ignored** (clustered correction and its degrees of freedom) | ratio 1.061 and coverage .938 to .942 in `proj_fill`; no change elsewhere | **not by design: finding 1** |
| the form of another design | ratio within .1% outside `proj_fill` | no, and it does no harm there |
| the scale of the form | none: it cancels in C | cannot matter |
| the scale of the variance, for example 1 for .5 in JKn | ratio 1.41 | yes |
| joint test on the corrected curves without the simulated law | rejects .098 | yes |
| **no leverage correction of the projection's own piece** | ratio .997 to 1.004 | **no: finding 2** |
| **own piece left out of the curve** | `dense_jkn` V .893; `proj_fill` 1.16; others .998 to 1.07 | **only on the projection route: finding 2** |

## Findings

### 1. Should-fix: no gate is designed to fail the rule that ignores the strata

`tests/studies/replicate_thin_projections.py:70` (red reading) and `:161` (no verdict); `FILLED` in `replicate_thin_projections_law.py`. **Changes the declaration: yes** (one law, one control).

Matching the correction to the strata is what this row adds to X319. Only `proj_fill` can show it, because the thin units of the other cells are placed at random and all forms then agree within .1%. In `proj_fill` the wrong rule sits on the edge of each gate:

| gate | wrong rule, eight units in four strata | chance that it passes |
| --- | --- | --- |
| SE ratio | 1.0606 times the shipped ratio, so 1.057 to 1.064 | .90 to .23 |
| coverage | .938 to .942 (.947 seen in 2,000 fits) | 0 to .3 |
| joint test, with the clustered fit's own law | .053 (.011) in 400 fits | likely |

So the study may well turn red under the wrong rule, but only by luck. The docstring's red reading "a high SE ratio in `proj_fill` alone points at leverage counted twice" describes a value that can stay green. The reading `unmatched` exists and has no verdict, so a green run would show nothing about it.

**Smallest fix.** Let six units of nine rows fill three strata: `FILLED = (9,) * 6`. Make `unmatched` of V a gated control that must fail the SE-ratio gate. I ran 300 fits of that law:

| | shipped | `unmatched` |
| --- | --- | --- |
| SE over the shipped SE | 1 | 1.086 |
| SE over SD | 1.003 (.04) | 1.09 |
| coverage, smoothed (seen) | .956 (.963) | .937 (.943) |
| median degrees of freedom | 3.1, smallest 2.4 | 4.9 |

- The control then fails the SE gate with probability 1 to rounding, and the coverage gate too.
- The shipped rule still has room: the unit-level simulation gives coverage of .950 and an SE ratio of .993.
- The joint test rejects .040 (.011) on these fits.
- An interval is withheld below 2 degrees of freedom. None of the 300 came near, and the pilot must confirm the 1% limit.

This makes the study harder to pass, not easier. Update the row counts in the docstring, the law module and the design test.

### 2. Should-fix: the gates do not see the projection's own piece as the docstring says

`replicate_thin_projections.py:14-16`, `replicate_thin_projections_law.py:13-14`, `test_replicate_thin_projections_design.py`, `test_the_projections_own_piece_carries_variance`. **Changes the declaration: yes.**

The docstring gives the larger effect of W (1.2) as the reason that a gate can see an error in this piece. Measured, it cannot in most cells:

- **Correction of the piece missing.** The SE moves by at most .4% in every cell. No band of 7% can see that at any size.
- **Piece missing from the curve.** Only `dense_jkn` V fails (ratio .893, coverage .92), and `proj_fill` runs 16% high. On `TMLE(msm=)` A V the ratio is 1.002, on `proj_brr` 1.009, on the score 1.056, on `LTMLE(msm=)` V 1.069 and regimen times V 1.055.

The reason is that part of the piece is noise of the out-of-fold regression at V = 1. That noise enters the fluctuation with the opposite sign and cancels in the sum. The design test's share above 10% counts it, so the test does not show what its name says.

**Smallest fix.** Two parts:

1. Raise the coefficient of W in the point law from 1.2 to 2.0 and `BOUNDS` to (-20, 20) or wider. At 14, one of my samples was refused. With 200 fits a cell, leaving the piece out then gives .87 (`proj_brr`), .93 (`score_brr`) and .90 (`msm_boot` A V), and the SE gate fails all three. The truths do not change.
2. Say in the docstring that no gate reads the leverage correction of this piece, that the exact tests of `test_replicate_projection_leverage.py` settle it, and that `ltmle_jkn` does not see the piece go missing. Let the design test assert the ratio with the piece left out, and not the share.

If the law stays at 1.2, part 2 alone is enough, with `dense_jkn` V named as the only gate that sees the piece.

### 3. Should-fix: the joint row of `unmatched` is not the test that a clustered fit makes

`replicate_thin_projections.py:267-296` (`_read_as`) and `:331`. **Changes the declaration: yes** (one reported reading).

`_read_as` drops the deciding record, so the joint test of `unmatched` reads Hotelling's F at the smallest K - 1. A clustered fit reads the simulated law of its own units. The trial fits show .024 for the published reading, and the clustered law gives .053 on my 400 fits. A reader would conclude that the wrong rule makes the test conservative, which is false.

**Smallest fix.** Give the estimates of `unmatched` the deciding record of the clustered correction, or do not publish its joint row.

### 4. Should-fix: declare the expected coverage of the risk difference

`replicate_thin_projections.py:68-76`. **Changes the declaration: yes** (text only).

The risk difference holds the square of the estimated average effect, so its bias is the variance of that estimate: about .09 SD. A simulation of this formula with the law's variances gives coverage of .942 and an SE ratio of 1.008. The fits seen give .944 (.005). First-order intervals have the same shift (.942), so the correction does not cause it.

The dense gate still passes: probability 1.000 at .9425 and .993 at .940. But the declared red reading says that coverage off with a green SE ratio "points at the degrees of freedom", which would send a reader to the wrong place here.

**Smallest fix.** One sentence: the risk difference is expected near .942 to .945 because its estimate squares the average effect, and a low value there does not point at the degrees of freedom.

### 5. Should-fix: the design test does not compute that all gates pass together

`test_replicate_thin_projections_design.py`, `test_the_size_gives_the_gates_the_stated_power`. **Changes the declaration: no** by itself; it can change sizes.

`guide/studies.md`, "Sizing", asks the design test for the probability that all gated cells pass, at least .90. The test holds single-gate powers only, and none for the SE ratio. The pilot's counts are not there yet, which is right at this stage.

**Smallest fix.** After the pilot and before the declaration, add its covering counts and SE ratios for all 11 estimates and its rejections of the joint test. Assert that the predicted misses add up to at most .10, as `test_projection_thin_cells_design.py` does with `_predicted_miss`.

### 6. Nit: a low SE ratio in one design does not point at that design's form

`replicate_thin_projections.py:69`. With thin units placed at random, the wrong form moves the SE by at most .1%, and the scale of the form cancels. A low ratio in one cell points at that design's variance or that route's pieces. Text only.

### 7. Nit: a number in a test comment

`test_the_size_gives_the_gates_the_stated_power` says that the test on the first-order curves "rejects 0.11". The trial fits give .101 and mine .105. The assertion uses .1 and is right.

## Checks

1. **Law: no finding.**
   - I derived the truths by hand and checked the `LTMLE` and point contrasts on 4,000,000 draws of potential outcomes: always minus never is .76 + .6 V, and the thin effect is .9. The risk is p - 1.8 p + (.4 + .5 p)^2 = .14919 at p = .0275. All equal the declared values.
   - The weights are independent of everything, so they move no truth.
   - The strata carry no effect and the units are independent given V, so JKn pairs, BRR (40 orthogonal columns of 64) and three draws of four with the factor 4/3 are correct estimators.
   - Training folds hold a median of 12 thin rows in the smaller arm, and 5 or more in 99% of samples. In 3,000 simulated assignments the smallest count was 0. I forced that case on seven data sets, and each fit returned with its intervals.
2. **Controls: no finding, apart from 1 and 3.** I ran main's own source on 92 of the same samples, on all nine cells. Estimate, SE, limits, p-value and degrees of freedom of `first_order` equal main's to 1e-14, the joint test, the risk difference, the jackknife and the refit included. The power of each control is 1 to rounding.
3. **Sizes: no finding.** Each outcome regression has at most four parameters on 640 or more treated rows. The followers of a regimen are about 400 a training set.
4. **Pass probability:** above. Findings 4 and 5.
5. **Something to measure:** the table above. Findings 1 and 2.
6. **Declaration: no finding beyond the text named above.** The policy is `gated`, and the red reading comes before the run and is stricter than the guide. The docstring's table, gates and counts match the code. The missing evidence page is right for an unregistered study.
7. **Nuisances: no finding.** The mechanism is declared and the outcome regressions are correct. No cell gates a learner. No reduced regression is fitted, so the linear-remainder check does not apply.
8. **Harness: no finding.**
   - The five roots are distinct and no other study uses them. Each key has three parts, and a key alone decides its draws.
   - No attempt was lost, so conditioning on kept fits changes nothing here.
   - The refactor of `projection_thin_cells.py` changes no result. The 218 names, roles and bands are equal. 16 fits on eight cells are identical under main's module and this one, and so are the gate, attempt and count tables on synthetic rows. From the 9,580,000 committed rows, every value in `gates.csv` is reproduced exactly, with every limit and verdict except the bootstrap limits of the SE ratio, which I did not recompute.

## What I ran, and limits

- 400 fits a gated cell on a separate seed root, 300 for the law of finding 1 and 200 for each of three cells in finding 2. The scripts are deleted; the numbers above are their full result.
- The unit-level simulation holds the thin rows only and has no outcome regression. It does not cover `ltmle_jkn`, whose expected coverage rests on the working law and the fits.
- I did not run the design test or the smoke, and I did not repeat the 1,600 trial fits.
- The laws proposed in findings 1 and 2 were probed one at a time, not together. The pilot must read the final laws.

## Remediation and repeat

The findings are closed in `e9d5a494`, except the last. A second review read the changed laws, control and gate at `f31a0e55`, with about 7,000 library fits on its own seeds. It found no blocker.

| finding | result |
| --- | --- |
| 1 | closed. Six thin units of nine rows fill three strata, and the standard error of `unmatched` must fail the SE gate. Second review: 1.086 times the shipped one, 1.110 (1,452 fits) times the SD, coverage .937 |
| 2 | closed in part by the law, in part by the text. The effect of W is 2.0 and the bounds are 24 either way. Leaving the piece out moves the SE by 24% in `dense_jkn`, 13% in the risk difference and 10% to 15% in `proj_fill`, `msm_boot` (V) and `ltmle_jkn`. The other thin estimates move by 3% to 6%, which no gate sees. The docstring says so |
| 3 | closed. `unmatched` carries the clustered fit's own record, and its joint test rejects .064 (.013) |
| 4 | closed, with new numbers. The second review's simulation (520,000 draws) and its 871 library fits put the coverage near .939 to .941 and the bias at .11 SD. The docstring says .939 to .941, and the plan gives the sizing rule for this row. No band moved |
| 5 | closed in `89fd4bbc`. The design test computes the predicted misses of all 11 estimates, their SE ratios and the joint test from the pilot. They sum to .079 at the declared sizes, .109 with 160,000 fits in both larger cells, and above .25 with 60,000 |
| 6, 7 | closed |

At 60,000 fits the risk difference passes its band with probability .925 at .939, .975 at .9395, .993 at .940 and 1.000 at .941. The pilot decides its size.

**Pilot** (20,000 fits a cell, `study/pilot-20000.txt`). Every gate passed and every control failed as it should, except the risk difference: .9389 (.9344 to .9432) against a band that starts at .935. That is the low end of what this page predicted, with the SE ratio at 1.012 and first-order coverage at .9379, so the correction is not the cause. The plan's rule gives it more fits. 160,000 leave the sum of misses at .109, above the plan's .10, so it keeps 240,000. `ltmle_jkn` V covered .9460 and keeps 160,000. No band, law or seed moved.

**Second review, shipped rule under the final laws.** Coverage of the thin estimates is .939 to .958, all within 1.3 standard errors of .95. The joint test rejects .052 (80 of 1,550). No fit is withheld. The smallest degrees of freedom are 2.22, against a limit of 2. The largest width is 1.0026 against 1.005. It did not check `jack_msm` and `refit_msm`, the primary phase or sharding.

**Smoke of the final laws.** 200 fits a cell on the smoke seed ran without a loss (`study/smoke-200.txt`), and `regenerate.py --replicates 24` wrote every artifact. Its gates cannot pass at that size. A fit of all seven gated cells takes 1.4 CPU-seconds.
