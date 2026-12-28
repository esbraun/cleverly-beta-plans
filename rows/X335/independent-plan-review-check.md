# X335: check of the independent plan challenge

Checked: plan rev 3 at `1fc6be62` against the library at `0c2e4d0b` with X332's branch at `8fead5c7`. The challenge is [independent-plan-review.md](independent-plan-review.md). The checker did not write the plan. Scripts: [evidence-review/](evidence-review), last section.

**Recommendation: amend the plan, then go on. No blocker, 3 majors, 9 minors. No hold.** The repair itself held in every probe. The three majors are about the study: what it does with a rare arm, with a failed gate and with a fit that shows no interval. They must close before the study is declared. All twelve amendments are text and fit in one revision.

| finding | their rating | verdict | checked severity | new with the plan or older | must close before |
| --- | --- | --- | --- | --- | --- |
| B1 the known-mechanism rare arm is a fit the package refuses | blocker | confirmed, and more often than they say: 95% of samples | **major** | the pilot is new, the refusal older | the study's declaration |
| B2 "the mean of C is right" | blocker | confirmed as a false sentence | minor | new | no |
| B3 red cells that ship at any value | blocker | confirmed | **major** | new | the study's declaration |
| M1 the "true variance" reading | major | confirmed | minor | new | no |
| M2 the harness rejects the corrected SE | major | confirmed. It stops the run and cannot give a wrong result | minor | new | no |
| M3 fits that refuse, withhold or fall back | major | confirmed, with a worse case below | **major** | new for the study | the study's declaration |
| M4 failure contract | major | partly confirmed | minor | X332's wrapper, reused | no |
| M5 witnesses | major | confirmed, all three | minor | new | no |
| M6 memory | major | partly confirmed | minor | new | no |
| m1 `ratio_trim=` | minor | confirmed | minor | new | no |
| m2 time and length | minor | confirmed | minor | new | no |
| E1 (added here) R1's chance to pass is overstated | | | minor | new | no |

"No" means that the finding goes into the same amendment as a sentence or a test.

Coverage below is of the fit's own fold rules, from the plan's copy with new seeds and the refitted form. Brackets hold the Monte Carlo standard error.

## B1. The rare arm with a known mechanism

Confirmed. The package checks every row it observes, under every arm, against `g_bounds`, and the default lower bound is .01. In the copy 94.7% of 5,000 samples have such a row. Of 60 package fits, 60 raised `CapabilityError`. The challenge's 31.9% is a lower bound.

So S7 as written would hardly give one fit, and the .923 of sections 0, 2a.3, 2b and 5 is not a number of the package. With the bound that the message tells the user to pass, the fit runs (40 of 40) and shows its interval:

| rare arm, known mechanism, 2,000 rows, 10 folds, 5,000 draws | today | after | SE ratio after |
| --- | --- | --- | --- |
| clipped at .01, as the plan's pilot | .842 | .924 (.004) | .91 |
| `g_bounds=(.00001, 1)`, the route that exists | .849 | **.930 (.004)** | .94 |
| the 265 samples that the default accepts | .740 | .883 (.020) | .76 |

The honest number is a little better than the plan's. The last row is a selected 5% of samples, so its reading does not describe the method, but it shows why refusals must be counted.

A major and not a blocker: S7 gates nothing, R1 estimates its mechanism, and no choice of the plan rests on .923 alone.

**Plan change.** S7 declares `g_bounds=(.00001, 1)`. Replace .923 by .930 in the four sections, and say that the default bound refuses this design in 19 of 20 samples.

## B2. "The mean of C is right"

The sentence in section 2 ("At a law where rules do not settle the mean of C is right") is false in general. The challenge's example reproduces: covariance 0, mean of the raw term .167, .200 and .225 at 3, 5 and 10 folds. It needs a learner that flips everyone's arm on the parity of the sample, which nobody uses.

What an ordinary law gives (`b2.py`: the plan's enumeration under 20,000 random outcome laws, 3 folds of one row). The identity holds in all of them to 1e-15. The raw term less the covariance, over Var(F_v): median .003, 1% to 99% range -.012 to .067, extremes -.023 and .193. It is too small in 27% of the laws, never by much.

Minor, because the error is mostly on the long side, the plan says two paragraphs earlier that the cross terms have no known sign, and no code or gate reads the sentence. The same finding on X332's plan was minor for the same reason.

**Plan change.** Replace the sentence: "Where no unit has an effect every rule has one value, so with a known, unclipped mechanism the mean of C is exactly the missing covariance of the one-step form. Elsewhere the uncentred term is an approximation. It is usually too large, and theory does not bound it." Also add to "Why not centred" that the two factors have one law only if the learners' randomness is exchangeable over folds. The parity example becomes a line in the theory test, not a permanent test of its own.

## B3. Red cells that ship

Confirmed. Read as written, R1 ships the term at .851 coverage, which is what no term at all gives. O2 and U8 ship at any coverage, and an O cell that fails coverage and SE ratio has two outcomes.

What the gates see at R1 (`r1.py`, 5,961 draws):

| term | coverage | SE ratio | R1 | the plan's decision |
| --- | --- | --- | --- | --- |
| none | .851 | .73 | red | ships |
| half of C | .907 | .85 | red | ships |
| as planned | .933 | .95 | near the edge (E1) | ships |
| twice C | .951 | 1.11 | red | ships |
| squares in place of products | .986 | 1.53 | red | ships |

A term that is wrong everywhere is stopped by U1 to U7. A defect only in the refitted mechanism, the known mechanism, the uncensored panel or the outcome scale is not. The unit tests of section 4 are the real guard there, and `guide/studies.md` ("Red cells") already orders a diagnosis of every red cell. The plan's table reads as an exception to it. That is why this is a major and not a blocker: the cell is reported red, so nothing passes that should not.

The challenge is right that R1 also passes with the fold's own mechanism (.932, ratio .947). The study cannot replace the longhand test, and section 5 should say so.

**Plan change.** Put three rules above the table, and take "the term ships" in the R1, U8 and O rows as subject to them:

1. Every red gated cell is diagnosed first. A defect is fixed and the cell runs again under a fresh declaration. "Ships" applies only after a diagnosis that finds no defect.
2. When several rows apply, the strictest holds: the fallback, then the wait, then shipping with a limit.
3. A tolerated miss has a floor. In R1, U8 and O1 to O3 the lower end of coverage must be at or above .90, and in R1 and O1 to O3 the SE-ratio interval must lie inside .90 to 1.07. Below that the row waits, and the option concerned does not ship with the term until the miss is explained.

Rule 3 turns away every wrong term in the table above. A paired "no worse than without the term" rule, as the challenge proposes, would always pass, because the new interval contains the old one.

## M1. The "true variance" reading

Confirmed. The column rescales each draw's own estimated variance by one factor, so it keeps the link between a small SE and a large error. With one constant SE (the root of the mean squared error of the other half of the draws):

| cell | after | rescaled, as the plan | constant |
| --- | --- | --- | --- |
| no effect | .953 | .958 | .956 |
| rare arm, estimated mechanism | .932 | .944 | .958 |
| rare arm, known mechanism, open bound | .930 | .930 | .958 |

Minor: the feasibility answer of 2a.1 stands. But section 0, finding 12 ("the true variance would cover .940") and "with the true variance it would cover .95" are not about the true variance. The rare arm's miss comes from a variable SE that goes with the error, and not from a limit on any interval.

**Plan change.** Name the column "today's SE, rescaled", and give the constant reading beside it.

## M2. The harness

Confirmed: on the challenge's sample the curve's variance is .000669 and the corrected one .001329, 50% apart, and both harnesses compare them at 1e-8. The run would stop with `HarnessMismatch` at the first positive term.

**Plan change.** Section 3.9 names `_learned_regimen_law.py:792` and `_learned_regimen_k3_law.py:876`. Both read `curve_std_error`, and both also check that the reported variance is the curve's plus max(0, C). The three standing studies use the same harness.

## M3. Fits without an ordinary interval

Confirmed. Three facts the plan lacks:

- **R1 as planned stops its own run.** The package withholds the interval when more than 5% of a node's scored rows sit at the bound. That happens in .65% of R1's samples in the copy (1 of 150 package fits), so in about 200 of 32,000. The harness reads `.std_error`, which raises there.
- **The 8,000-row numbers are not the package's.** The copy keeps the bound at .01. The default is .00622 at 8,000 rows, and with it the package withheld 31 of 60 intervals (copy: 57% of 1,500). After the term the interval covers .946 (.009) where shown, and .932 (.009) where withheld. All draws together: .938, as the plan says.
- **The fallback for a pair is very rare in the study.** In 400 samples each of the rare arm (2,000 rows) and no effect (500 rows, 5 folds), the smallest arm stratum of any pair's complement had 36 and 30 rows. At 500 rows of the rare-arm law it had 2.

**Plan change.** Section 5 declares, for every cell, the counts of attempts, corrected intervals, fallbacks, withheld intervals and refusals by cause. The gate reads the intervals that the package shows, fallbacks included. A cell with more than 2% of its fits without an interval is red, whatever its coverage. The coverage of all fits, through `plugin_interval`, is reported beside it. Section 0 says that the 8,000-row rare-arm cell uses a bound that the default does not.

## M4. Failures of a pair

The four routes reproduce. A `ValueError` of a real defect becomes a fallback, and with two failing jobs the first in order wins.

Minor. The wrapper is X332's and has been reviewed there. The fallback is not silent: it warns with the original message and changes the label. A Super Learner that drops a failing candidate does so in every fit of the library, and a pair in which all candidates fail raises `DataError` and falls back, which is right.

**Plan change.** In 2a.2: the wrapper holds only the fits and predictions of the pair, and the moves and C are computed outside it. "Any other exception propagates" gains "that leaves the learner". One test: a `ValueError` raised while the moves are summed stops the fit.

## M5. Witnesses

All three are right.

- **Zero witness.** One known rule and constant regressions with a refitted mechanism give C = 3.1e-6, not 0 (`fixed.py`). With the mechanism held, C is exactly 0.
- **Clip.** The term is negative in 6 of 12 samples of 503 rows and 3 folds (seed 10: -.00253). At 2,000 rows and the rare arm it is negative in 16% of samples. The witness must be such a sample.
- **Identity.** The enumeration checks the centred form. The shipped sum is checked by the longhand row, so nothing is left untested.

Minor: the first test would fail on correct code and be seen at once. The clip mutation would pass unseen, but the mutation control of section 4 is there to find that.

**Plan change.** Zero: hold the mechanism too (a known one does it). Clip: seeds with C below and above 0, named in the test. Enumeration: also pin the uncentred value .209375362.

## M6. Memory

The arithmetic is right: at a million rows and 20 folds the returned curves take 152 MB beside the 160 MB of moves. It is a few numbers per row, so this is a gap in the forecast and no wrong result. What the plan gets wrong is the worker count: 45 pairs can use 32 workers where 10 folds use 10. The cache holds values weakly, so step 3.2's reason for the uncached call is wrong too.

**Plan change.** Each job returns the two weighted sums that C needs, and not rows. The (n, V) array then disappears. The guard counts min(jobs, pairs) workers for this phase and none for 2 folds or `fold_covariance=False`. Drop the cache sentence, and use the trim-aware call.

## Minor findings

- **m1.** Confirmed. A declared mechanism of .5 and .9 with `ratio_trim=.99` moves no ratio and shows its interval (`influence_curve`). An estimated one was withheld at .99, .999 and .9999. Section 1's row should read "no interval when the trim moves a ratio; otherwise corrected", with a test of each.
- **m2.** Confirmed. Section 1 gives 5 times the fit time and section 6 gives 3. Use one measured number per learner. `*_len` is the ratio of SEs. At no effect the interval's width grows by the same 30% (1.301 against 1.304), so the difference matters only near 0 and 1.

## Added here

**E1. R1's chance to pass is overstated.** The plan's .9994 uses the pilot's SE ratio .961 and a spread of .707. Three sets of draws give .961 (4,480), .952 (7,232) and .947 (5,961), together .952, and the spread at this law is .79 here and .86 in the plan review. With those numbers the SE-ratio gate of R1 passes with chance .93, and the misses of all cells sum to about .12, over the limit of .10. The sizing pilot already corrects this, since it measures both. The plan should expect it: R1 is the least certain cell and may need more draws, or a declared finite-sample reading before the run. No floor moves.

**The label.** Section 2b already says that `experimental` at every fit is the coordinator's choice and not the owner's, and that it can change until the merge. The numbers here support it: after the repair, .930 to .933 with a rare arm. For the point rule the owner has chosen the same.

## Sound

The identity at any number of nodes, the refitted mechanism, the containment of today's interval, and the coverage gains reproduce with new seeds: no effect .879 to .953 (3,000 draws), rare arm .850 to .932. The challenge's list of sound points was not checked item by item.

## Repeat

**One short repeat is due** under [early-challenge](../../guide/early-challenge.md): the answers to B1, B3 and M3 change the study. It reads only section 5 and the two sentences of section 2. The other findings close with text and tests. Code waits for X332 on main in any case, so nothing is delayed.

## Scripts

They run from a cleverly-tmle checkout at `8fead5c7`, with the row's `evidence/` files copied beside them and `copy.patch` applied. The patch adds a lower bound, refusal and withholding flags to the copy.

| script | what |
| --- | --- |
| `cov.py`, `readcov.py` | new draws of a cell at a given bound, and their coverage: B1, M1, M3 |
| `pkg.py` | which package fits refuse or withhold: B1, M3 |
| `r1.py` | wrong terms at R1, and its chance to pass: B3, E1 |
| `b2.py` | the uncentred term under random laws: B2 |
| `package_probes.py` | harness, sign of C, trims, errors: M2, M4, M5, m1 |
| `fixed.py`, `strata.py` | the zero witness; the smallest strata |

## Answers in plan rev 4

Written by the plan's author. Every finding is adopted.

| finding | in rev 4 | where |
| --- | --- | --- |
| B1 | S7 declares `g_bounds=(.00001, 1)`; .930 replaces .923; the default's refusal is stated | 0 (12), 2a.3, 2b, 5 |
| B2 | The sentence is replaced, and exchangeable learner randomness is named as a condition | 2 |
| B3 | Diagnosis first, the strictest row wins, and a tolerated miss has the check's floors. The general SE-ratio row and the straddle row leave out O1 to O3, whose own row now reads coverage and SE ratio | 5 |
| M1 | The reading is named "rescaled", with the constant one beside it | 0 (1, 12), 2a.1 |
| M2 | Both harness lines are named, with the second check | 3.9 |
| M3 | Counts per cell, the gate's denominator, the 2% limit, and the coverage of all fits; the bound of the 8,000-row cell | 0 (12), 5 |
| M4 | The wrapper holds fits and predictions only; test added | 2a.2, 4 |
| M5 | Known mechanism for the zero witness, samples with C below and above 0, the uncentred value pinned | 4 |
| M6 | Jobs return two sums; workers are min(jobs, pairs); the cache sentence is gone | 3.1, 3.2, 3.8 |
| m1, m2 | Two rows for the trim; one time factor; SE and interval length told apart | 1, 2a.2, 6 |
| E1 | R1 is read at .933 and .952 with a spread of .83. It gets 32,000 sizing draws and 64,000 study draws: chance .995, all misses .061 | 5, `evidence/chances.py` |
