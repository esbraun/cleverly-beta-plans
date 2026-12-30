# X338 design review of `msm-cumulative-bound`

**Verdict: queue after fixes.** The laws, truths, pairing and gates are sound. Two things block the queue. The pilot as sized would most likely stop on its own rule, and no code can start, load or judge a run.

Read at cleverly-tmle `d897047f`. Counts: 2 blockers, 6 should-fix, 4 nits. Nothing in the repositories was changed.

"Computed" below means computed for this review. "Read" means taken from the code or an existing artifact. My rates come from three sources:

- `fast.py` rebuilds the in-sample saturated laws and Mix from cell counts, without the library. On 9 library draws, points, R, H and standard errors agree to 1.3e-4 or better. Its standard errors omit a leverage factor of .02% to .4%, which the rates correct approximately. It ran 40,000 to 200,000 draws per stream and 1,000,000 for Mix.
- `fastglm.py` and `satblip.py` are one-step versions of the small-bound fits on O, C8, I8, C6, C7 and N2, 8,000 draws each. They approximate the library's targeting. Side by side on 2 to 4 draws each, O agreed closely, and the blips differed by the fold split.
- The build probes, for C2, C3, C9 and E2. The E2 file was still growing, so I read 5,572 pairs (5,804 for the pilot remedies).

## Pass probability

| Stream | Gate | Rate used | Source | Declared pass (posterior) | Pass at the adverse rate | P(pilot predicts .90) | Smallest cell |
|---|---|---:|---|---:|---:|---:|---|
| C1 | available | 0.9998 | own | >.9999 | 6.4e-35 | >.9999 | 19 |
| C1 | coverage | 0.9411 | own | >.9999 | 4.4e-20 | 0.9591 | 19 |
| C1 | miss | 0.1710 | own | >.9999 | 8.8e-42 | >.9999 | 19 |
| C2 | available | 1.0000 | build probe | >.9999 | 6.4e-35 | >.9999 | 15 |
| C2 | coverage | 0.9495 | build probe | 0.9993 | 4.4e-20 | 0.9902 | 15 |
| C2 | miss | 0.1710 | build probe | >.9999 | 8.8e-42 | >.9999 | 15 |
| C3 | available | 1.0000 | build probe | >.9999 | 6.4e-35 | >.9999 | 15 |
| C3 | coverage | 0.9500 | build probe | 0.9997 | 4.4e-20 | 0.9924 | 15 |
| C3 | miss | 0.1595 | build probe | >.9999 | 8.8e-42 | >.9999 | 15 |
| C4 | available | 1.0000 | own | >.9999 | 6.4e-35 | >.9999 | 11 |
| C4 | coverage | 0.9453 | own | >.9999 | 4.4e-20 | 0.9990 | 11 |
| C4 | miss | 0.1756 | own | >.9999 | 8.8e-42 | >.9999 | 11 |
| C5 | available | 1.0000 | own | >.9999 | 6.4e-35 | >.9999 | 11 |
| C5 | coverage | 0.9441 | own | >.9999 | 4.4e-20 | 0.9960 | 11 |
| C5 | miss | 0.1398 | own | >.9999 | 8.8e-42 | >.9999 | 11 |
| C6 | available | 0.9995 | own one-step; miss and quota from screens | >.9999 | 6.4e-35 | >.9999 | 27 |
| C6 | coverage | 0.9485 | own one-step; miss and quota from screens | >.9999 | 4.4e-20 | 0.9995 | 27 |
| C6 | miss | 0.2100 | own one-step; miss and quota from screens | 0.9979 | 8.8e-42 | 0.9960 | 27 |
| C7 | available | 0.9995 | own one-step; miss and quota from screens | >.9999 | 6.4e-35 | >.9999 | 18 |
| C7 | coverage | 0.9441 | own one-step; miss and quota from screens | >.9999 | 4.4e-20 | 0.9819 | 18 |
| C7 | miss | 0.3100 | own one-step; miss and quota from screens | >.9999 | 8.8e-42 | >.9999 | 18 |
| C8 | available | 0.9995 | own one-step; miss and quota from screens | >.9999 | 6.4e-35 | >.9999 | 1,101 per arm (GLM, one draw) |
| C8 | coverage | 0.9465 | own one-step; miss and quota from screens | >.9999 | 4.4e-20 | 0.9972 | 1,101 per arm (GLM, one draw) |
| C8 | miss | 0.8100 | own one-step; miss and quota from screens | >.9999 | 8.8e-42 | >.9999 | 1,101 per arm (GLM, one draw) |
| I8 | available | 0.9995 | own one-step; miss and quota from screens | >.9999 | 6.4e-35 | >.9999 | 1,101 per arm (GLM, one draw) |
| I8 | coverage | 0.9437 | own one-step; miss and quota from screens | >.9999 | 4.4e-20 | 0.9796 | 1,101 per arm (GLM, one draw) |
| I8 | miss | 0.4700 | own one-step; miss and quota from screens | >.9999 | 8.8e-42 | >.9999 | 1,101 per arm (GLM, one draw) |
| C9 | available | 1.0000 | build probe | >.9999 | 6.4e-35 | >.9999 | GLM, not counted |
| C9 | coverage | 0.9550 | build probe | >.9999 | 4.4e-20 | 0.9994 | GLM, not counted |
| C9 | miss | 0.1555 | build probe | >.9999 | 8.8e-42 | >.9999 | GLM, not counted |
| S1 | available | 1.0000 | own | >.9999 | 6.4e-35 | >.9999 | 19 |
| S1 | coverage | 0.9510 | own | >.9999 | 4.4e-20 | >.9999 | 19 |
| S1 | retained | 1.0000 | own | >.9999 | 1.3e-27 | >.9999 | 19 |
| S2 | available | 0.9995 | own rate of S1 | >.9999 | 6.4e-35 | >.9999 | 15 |
| S2 | coverage | 0.9510 | own rate of S1 | >.9999 | 4.4e-20 | >.9999 | 15 |
| S2 | retained | 0.9995 | own rate of S1 | >.9999 | 1.3e-27 | >.9999 | 15 |
| S3 | available | 0.9995 | own rate of S1 | >.9999 | 6.4e-35 | >.9999 | 15 |
| S3 | coverage | 0.9510 | own rate of S1 | >.9999 | 4.4e-20 | >.9999 | 15 |
| S3 | retained | 0.9995 | own rate of S1 | >.9999 | 1.3e-27 | >.9999 | 15 |
| S4 | available | 1.0000 | own | >.9999 | 6.4e-35 | >.9999 | 11 |
| S4 | coverage | 0.9503 | own | >.9999 | 4.4e-20 | >.9999 | 11 |
| S4 | retained | 1.0000 | own | >.9999 | 1.3e-27 | >.9999 | 11 |
| N1 | available | 1.0000 | own | >.9999 | 6.4e-35 | >.9999 | 19 |
| N1 | coverage | 0.9420 | own | >.9999 | 4.4e-20 | 0.9799 | 19 |
| N1 | retained | 1.0000 | own | >.9999 | 1.3e-27 | >.9999 | 19 |
| N2 | available | 0.9995 | own one-step; miss and quota from screens | >.9999 | 6.4e-35 | >.9999 | 41 |
| N2 | coverage | 0.9499 | own one-step; miss and quota from screens | >.9999 | 4.4e-20 | 0.9998 | 41 |
| N2 | retained | 0.9995 | own one-step; miss and quota from screens | >.9999 | 1.3e-27 | >.9999 | 41 |
| O | available | 0.9995 | own one-step; miss and quota from screens | >.9999 | 6.4e-35 | >.9999 | 566 per plan (GLM, one draw) |
| O | coverage | 0.9419 | own one-step; miss and quota from screens | 0.9994 | 4.4e-20 | 0.9407 | 566 per plan (GLM, one draw) |
| O | retained | 0.9985 | own one-step; miss and quota from screens | >.9999 | 1.3e-27 | >.9999 | 566 per plan (GLM, one draw) |
| E1 | shown | far from the line | own | >.9999 | 8.9e-86 | >.99 | 11 |
| E1 | withheld | far from the line | own | >.9999 | 6.8e-162 | >.99 | 11 |
| E1 | coverage | 0.9346 | own | >.9999 | 7.4e-18 | >.9999 | 11 |
| E1 | reference | 0.9418 | own | 0.9998 | 1.0e-14 | 0.8878 | 11 |
| E2 | shown | far from the line | build probe, 5,572 pairs | >.9999 | 8.9e-86 | >.99 | 18 |
| E2 | withheld | far from the line | build probe, 5,572 pairs | >.9999 | 6.8e-162 | >.99 | 18 |
| E2 | coverage | 0.9438 | build probe, 5,572 pairs | >.9999 | 7.4e-18 | >.9999 | 18 |
| E2 | reference | 0.9470 | build probe, 5,572 pairs | 0.9988 | 1.0e-14 | 0.9751 | 18 |
| Mix | withheld | far from the line | own | >.9999 | 0.0e+00 | >.99 | 2 |
| Mix | shown | far from the line | own | >.9999 | 4.3e-259 | >.99 | 2 |
| Mix | added | far from the line | own | >.9999 | 4.3e-259 | >.99 | 2 |
| Mix | shown_coverage | 0.9133 | own | 0.9999 | 4.5e-13 | 0.8966 | 2 |
| Mix | added_coverage | 0.9118 | own | 0.9989 | 4.5e-13 | 0.7446 | 2 |

"P(pilot predicts .90)" is the chance that a pilot of the planned size gives that gate a predictive pass of at least .90. Rates carry a beta posterior. A rate of .9995 is my assumption where every one of 30 to 120 screen draws succeeded. Cell sizes are expected followers in the smallest history cell (per training fold where folds are used), except where the entry says otherwise.

| All gates together | Now | With the remedy in B1 |
|---|---:|---:|
| Declared run passes | .994 | .996 |
| Every stream meets the pilot demand | .44 to .49 | .95 |
| The whole study meets the pilot demand, union bound | **.22 to .29** | **.93** |

The ranges are two calculations. The lower one includes the quota gates and treats Mix's two nested coverages as independent. The higher one, and the remedy column, use the coverage and miss gates only and model that nesting.

## Blockers

### B1. The pilot would probably stop a study that is likely to pass

`msm_cumulative_bound.py:25-31, 87-101, 584-590`. The declared run passes with probability .994, but `pilot_review` lets it start with probability of only .22 to .29. The pilot would then have to be repeated.

| Weak gate | Plan's rate | Computed rate | Line to clear | P(pilot demand met) |
|---|---:|---:|---:|---:|
| Mix `added_coverage` | .915 | .9118 | .9055 | .74 |
| Mix `shown_coverage` | .915 | .9133 | .9055 | .90 |
| E1 `reference` | .945 | .9418 | .9322 | .89 |
| O `coverage` | .942 | .9419 | .9305 | .94 |
| C1 `coverage` | .942 | .9411 | .9305 | .96 |

I8 is not a weak cell. Its reference covers .9438 in 8,000 draws, so the 92 of 100 in the old screen was chance. E2 is not weak either: its shown reference covers .9470 in 3,397 shown pairs, up from .9402 in the first 1,237.

**Fix.** Keep every null rate and the .005 error. Raise the quotas to what the declared pairs already supply, and enlarge the pilot.

- Quotas: Mix added 27,000 (minimum 24,427), Mix shown 29,000 (26,232), E coverage 12,000 (10,885), E reference 12,000 (11,175). The chance of too few draws is below 1e-10 for E1 and Mix. The E `shown` quota must rise from 9,000 to 12,000 as well.
- Pilot pairs: Mix 150,000, E1 30,000, E2 20,000, O and N1 16,000, C1, C7 and I8 12,000. The rest stay at 6,000. By the plan's timings the pilot goes from 80 to 118 CPU-hours.
- Larger quotas alone give .43, and with Mix at 150,000 they give .63, so the other streams need the larger pilots too.
- Update `test_prospective`, which hard-codes the old rates and pilot counts.

Changes the declaration: yes.

### B2. No code can start, load or judge a run

`msm_cumulative_bound.py:1, 150, 593`. The module says that it holds no declaration or registration. Outside the module, only the design test calls `run_shard` and `pilot_review`. Missing are:

- an entry point that supplies the declaration bytes and the library digest, and limits workers, time and memory;
- a reader that loads the shards of one digest and checks that every declared ID is there;
- a declared-run verdict. `pilot_review` is the only function that combines streams, and it accepts pilot counts only. The plan's rule that a conflicting full-sample reading blocks release is not in code for the declared run;
- the study record: failure bound, publication policy, red-cell reading, artifacts and descriptions. Root 338903 appears only in the law module, and the test checks that seeds differ only within this study.

**Fix.** Add the driver, the reader and the verdict, with a two-draw smoke of each, and write the record. Changes the declaration: yes, it creates it.

## Should-fix

**S1. The phase is never checked.** `msm_cumulative_bound.py:155, 567`. `report` asks only that all rows share one phase. In a synthetic check, 16,000 rows of phase 0 and of phase 3 each passed every S1 gate. `pilot_review` does not read the phase either. Separate seeds and folders do keep the streams apart when files are written. Fix: pass the expected phase and count, and refuse others. Changes the declaration: no.

**S2. The digest misses the sources of Mix.** `msm_cumulative_bound.py:603`. It covers the study and law modules. Mix takes its law, plans and learners from `cumulative_bound_omission.py`, `_cumulative_bound_omission_law.py` and `tests/discrete_law_hazard_time_varying.py`. An edit there would resume into the same folder and mix two designs. Fix: add the three files. Changes the declaration: no.

**S3. Six of the seven `retained` gates cannot fail.** `msm_cumulative_bound.py:106, 485`. On S1 to S4, N1 and N2 the bound does not touch the gated coefficient, so both fits give the same interval. Computed: 0 lost hits in 60,000 draws each of S1, S4 and N1. S2, S3 and N2 show R = 1 and H = 0 in all 30 screen draws. Only O has losses, about .001 against a limit of .015. The `available` gates of these streams do have content, because they catch a rule that withholds too much. Fix: call these six identity checks and claim nothing from them, or drop them. Changes the declaration: yes.

**S4. The Mix claim needs its number.** Among Mix intervals that stay shown with R below .95, coverage is .912 and the reference covers .957 on the same draws. That net loss of 4.5 points is larger than the 3 points by which the C gates define harm. Withheld Mix intervals cover .891, so the rule separates the two groups by only about 2 points. The gate is correct as a test of at least .90, but it does not show that shown intervals keep their nominal level. Fix: declare the claim as "at least .90", and publish the net loss beside it. Changes the declaration: yes, its wording.

**S5. An empty support denominator passes silently.** `msm_cumulative_bound.py:559, 575`. Every coefficient label was `experimental` before and after the rule, in all 8,000 readings of C4 and on the O draw I fitted. The supported-label stop then has nothing to count, returns `None`, and `pilot_review` reads that as no stop. The plan asks for "unassessed". Fix: report it as unassessed, and do not claim that label losses were tested. Changes the declaration: yes, its wording.

**S6. The report hides one group and all neighbours.** `msm_cumulative_bound.py:158-168`.

- Shown draws are not split by reach. On E1 the shown draws with R at least .95 and H at least .65 are 10% of all draws, and they cover .916 (reference .928). That is the weakest shown group in the stream, below its overall .935. It can be derived by subtraction, but no table shows it.
- `report` reads the target coefficient only. The plan promises the neighbours too, and the inner reading's own centre for I8. The raw rows keep them.

Fix: add the four groups of low or high R by low or high H, and a coverage table for every coefficient. Changes the declaration: no gate moves.

## Nits

- **N1. Shard time.** E2 took 1.77 CPU s per pair in the probe, so a declared shard of 15,000 needs 7.4 hours and stops at the 7-hour limit. S1 and N1 took about 1.5 s on a busy machine, or 6.7 hours for 16,000. The stop is resumable. More shards avoid it, above all for E2 and the larger pilots.
- **N2. A rule that reads only H** would be caught by one quota, the shown count of E2 (.219 of draws against .30 needed). E1 would still pass its 9,000. With an E quota of 12,000, E1 would fail too.
- **N3. The check against a fit on the old library** for IDs 0 to 19 was done in the build and lives in the plans repository. The study page should cite it.
- **N4. The `scenario` field** uses the plan's rates and is a constant, so the .90 test on it can never stop anything.

## Checks with no finding

**Truths (computed).** I recomputed the target of every law with my own code, by exact sums or a dense grid: C1, C4, C5, C6/C7/E2, C8/I8, C9 and O. All agree with the module to 1e-11 or better. Simulating the interventions, with 30 to 40 million units each, gives:

| Target | Module | Simulation | Standard error |
|---|---:|---:|---:|
| C8 `W` | .089532 | .089516 | .000066 |
| C9 `always:b1` | -.006436 | -.006481 | .000055 |
| O `always` | .213852 | .213832 | .000062 |

Mix is .012 × 2 = .024.

**Could a wrong rule pass?** No route found.

| Wrong rule | What stops it |
|---|---|
| Withholds nothing | `available` on all ten controls |
| Withholds everything | `available` on S, N and O |
| Reads only R | Mix keeps 2.4% of draws, about 1,960 against 20,000 needed (computed) |
| Reads only H | E2 shown quota (N2) |
| Any other cut | `_reading` recomputes the decision from .95 and .65 and raises |

R and H are rebuilt in `_check`, from the library's fitted regressions and products. My count version starts from the data and gives the same R and H on E1, C4, C1 and Mix.

**Could `pair` hide a failure?** No, apart from S3. The two fits use different bounds, and the reference limits are its own. Shown draws use the public interval. Controls use the plug-in interval from before the rule, as declared. That interval equalled the bounded fit's plug-in limits for every coefficient in seven streams I fitted, and the public interval equalled it wherever one was shown. `old` skips the rule and nothing else on those draws. The reference is the plug-in interval even where the small-bound fit is itself withheld (189 of 2,000 on C9). The plan declares this and the report counts it.

**Controls (computed or from probes).** Misses run from .140 (C5) to .81 (C8) against a limit of .1115. C5 has the least room and still passes with probability above .9999.

**Other checks.** The false-pass rate is at most .005 per gate, and there are no repeated looks. No cell gates a learner. Mix's constant outcome model is wrong on purpose and is known to matter. No comparator exists and none is claimed. Pilot and declared draws have separate seeds and folders. A failed draw stops its shard and is never replaced.

## Addition: more E2 draws

Another 4,000 E2 pairs of phase 0, the phase of the build probes, were fitted after this review (IDs 2000 to 5999). The pilot draws in phase 1 and shares none of them. With the first 2,000, 3,652 intervals are shown. They cover 3,446 (.944), and the reference 3,458 (.947). This agrees with the rates above.

## Not checked

- The coverage rates of C2, C3, C9 and E2 rest on the build probes alone, and S2 and S3 on the rate of S1.
- Availability and misses of C6, C7, C8, I8 and N2, and availability of O, rest on 30 to 120 screen draws each.
- I did not run the full pair on C2, C3, C5 to C7, C9, S2 to S4, N2, E2 or Rare.
- Peak memory and wall time on the run machine. The ordinary stop on O was not estimated, though H never passed .22 in 120 screen draws.
- The registered audit and X54 are outside this review.

The scripts are in `evidence/design/`.
