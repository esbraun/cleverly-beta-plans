# X335 design review of learned-regimen-fold-covariance

**Verdict: queue after fixes.** 1 blocker, 4 should-fix, 4 nits. All five main fixes change the declaration, and none changes a law, seed, size, gate or fit. The laws, truths, controls, seeds and sizes hold. The diagnosis of R1's red leg is **approved**.

Read at cleverly-tmle `dcfd2c1b`, against [plan.md](plan.md) section 5 (rev 5). Nothing was written to either repo.

## Cells

"Pass" is my own calculation from the raw pilot draws. It uses a joint normal for the coverage and SE-ratio readings, with the pilot's error averaged in, exact binomial limits, and the declared study size. "Smallest cell" is the mean count of uncensored rows in the smallest arm stratum, first in the sample and then in the fit without a pair of folds. It is a mean over 60 samples.

| cell | pilot draws | coverage | SE ratio | study draws | pass | smallest cell |
| --- | --- | --- | --- | --- | --- | --- |
| primary | U1's | .946 | 1.011 | 2,000 | 1.000 | as U1 |
| P1 | 8,000 | .958 | 1.037 | 16,000 | .960 calibrated, .040 conservative (red) | not measured |
| P2 | 8,000 | .960 | 1.047 | 16,000 | **.775 calibrated, .225 conservative (red)** | as U10 |
| U1 | 4,000 | .946 | 1.011 | 8,000 | .996 | 347, 278 |
| U2 | 4,000 | .941 | .987 | 8,000 | .995 | not measured |
| U3 | 4,000 | .943 | 1.001 | 8,000 | .999 | not measured |
| U4 | 8,000 | .949 | 1.013 | 16,000 | 1.000 | not measured |
| U5 | 8,000 | .951 | 1.023 | 16,000 | .999 | not measured |
| U6 | 8,000 | .950 | 1.032 | 20,000 | .994 | 210, 168 |
| U7 | 8,000 | .949 | 1.029 | 16,000 | .995 | U1's sample |
| U8 | 4,000 | .959 | 1.062 (reported) | 8,000 | 1.000 | 86, 52 |
| U9 | 8,000 | .951 | 1.034 | 26,000 | .993 | not measured |
| U10 | 640 so far | .973 | 1.107 (reported) | 4,000 | 1.000, coverage only | 218, 174 |
| R1 | 28,421 shown of 32,000 | .940 | .977 | 64,000 | 1.000 on coverage and ratio; the 2% leg is red | 87, 69 (least 62) |
| O1 | 4,000 | .945 | 1.005 | 8,000 | .999 | not measured |
| O2 | 4,000 | .938 | 1.009 | 12,000 | .995 | U1's law |
| O3 | 4,000 | .949 | 1.017 | 11,000 | .994 | not measured |
| N1 | 4,000 | .880 | .783 | 8,000 | power 1.000 | as U1 |
| N2 | 1,000 | 1.000 | 1.723 | 2,000 | power 1.000 | as U1 |

**All together.** The misses sum to .041 when a conservative P1 or P2 counts as passing and R1's declared leg is left out. The design test's own function also gives .041. With P1 and P2 counted as the study colours them, the sum is **.307**. With R1's leg counted, the chance that no gated row is red is 0.

## Findings

### 1. Blocker: a `gated` record with a certain red cannot be published, and its shards cannot be rescued

- `tests/studies/learned_regimen_fold_covariance.py` sets `publication_policy="gated"`, and `EXPECTED_RED` declares R1 red. The pilot lost 3,579 of 32,000 intervals, so the 2% leg is red with certainty.
- `tests/canonical/regenerate.py:2816` raises when a gated study has a red row. The sharded driver does not accept `--allow-failures`.
- `tests/unit/test_red_cell_ledger.py` also fails on a red row in a gated study (`docs/roadmap.md`, "Red-cell owners").
- A change of policy after the run does not help here. The late change of policy exists only in `tests/canonical/primary_shards.py`. This study uses `ShardedRun`, whose `merge_refusals` refuses shards that ran at another commit. The whole run would have to be repeated.
- **Fix:** declare `publication_policy="reporting"` now, with the reason. Every gate, band and verdict stays. Changes the declaration: yes.

### 2. Should-fix: R1's declared red has no declared end and no owner

- With the pilot's readings, `disposition("R1", ...)` returns `wait`. In the plan's table that means "the row waits for a diagnosis". The diagnosis is already made, so the declaration does not say whether the term ships when this leg alone is red.
- `guide/studies.md` ("Sizing") asks for the diagnosis, the owner, and the chance with and without the cell. Only the diagnosis is there.
- **Fix:** declare that R1 red on `without interval` alone, all with the status `truncated_cumulative_plugin`, ends as a limit with a named owner. Any refusal, other status or other red leg still waits. State both chances. Changes the declaration: yes.

### 3. Should-fix: U10 drops the SE-ratio gate where the pilot forecasts a miss

- The registered adaptive study gates the SE ratio on this law with these learners. U10 has no reading at all for the ratio: `disposition` returns `pass` at a ratio of 1.30.
- The pilot reads 1.107 on 640 draws (99% interval about 1.03 to 1.19). `guide/studies.md` calls an interval wholly above 1.07 a defect suspect. The implementation review calls its explanation (the term is not centred) "a likely reason, not tested".
- R1 was handled the other way: its limit stayed and its red was declared. U10 should follow R1.
- The coverage gate cannot see the term here. The older study covered .953 without it. So U10 shows only that the interval is not too short.
- **Fix:** take U10 out of `COVERAGE_ONLY`, add `"U10": ("SE ratio",)` to `EXPECTED_RED`, and end it as "longer than needed, with an owner". Label the explanation as untested. No extra draws. Changes the declaration: yes. U8 stays as accepted.

### 4. Should-fix: the chance of a red P2 is not declared, and the design test hides it

- `summarize_properties` colours a conservative P1 or P2 red. `pass_chance` in `tests/diagnostics/x335_fold_covariance/run.py` counts the same reading as a pass. The test's docstring says that every verdict holds together at .10, which is not so: P2 alone is red with chance .225.
- The conservative reading needs its chances stated in the declaration. The plan's figures (P1 .998 and .002, P2 .962 and .038) come from older pilots and no longer hold.
- **Fix:** state these figures in the declaration and the page, and have the design test compute the two readings apart:
  - P1: .960 calibrated, .040 conservative.
  - P2: .775 calibrated, .225 conservative.
  - A true ratio of 1.10 reads conservative with chance .011 at 16,000 draws.
- Optional, before the run only: P2 at 32,000 draws reads calibrated with chance .904, for about 24 more CPU-hours at the implementation review's times. Changes the declaration: yes, in its stated chances.

### 5. Should-fix: U10 does not report its nuisance error

- `guide/studies.md` ("Nuisances in estimator studies") asks an adaptive arm to report it, so that a learner miss can be told from an estimator defect. `_learned_regimen_k3_law.py` has `weight_errors` and `WEIGHT_ERROR_COLUMNS`. The row built in `_learned_regimen_fold_covariance_law.py` (`draw`) and the `COLUMNS` of the properties module leave them out.
- They cannot be added after the run without refitting the cell.
- **Fix:** add the three columns to U10's rows, reported only. Changes the declaration: the published schema, not a gate.

### Nits

6. The rows keep the status but not `bound_ratio` and `omission_reach`. The page's claim that the reach withholds R1's fits then rests on refits. Store both. Schema only.
7. R1's gates read the shown fits. Over all its completed fits coverage is .932 and the SE ratio .938. `counts` publishes the first and not the second. Publish both. No gate change.
8. U10's row in the pilot table is from 512 draws and the pilot is still running. Update the row when it ends, before the declaration is frozen.
9. Plan section 5 still has fifteen gated cells and the old sizes and chances. Add a dated note for U10, U6, U9, O2, O3, N1 and R1. Plan only.

## The changes after plan rev 5

| change | reading |
| --- | --- |
| (a) U10 | right law and learners, coverage gate sound; findings 3 and 5 |
| (b) R1 | diagnosis approved, limit stays; findings 1 and 2 |
| (c) sizes of U6, U9, O2, O3, N1 | approved: .994, .993, .995, .994 and 1.000. They were set from pilot draws on separate seeds, before any study draw |
| (d) primary and controls in the sum | right. They add less than .001 |
| (e) conservative P1 and P2 stay red | right; finding 4 is about stating the chance |

**Why R1's diagnosis is approved.**

- All 3,579 lost intervals have the status `truncated_cumulative_plugin`. No fit was refused and no pair fell back.
- I refitted 8 withheld and 4 shown fits. All 8 have a bound ratio below .95 (.45 to .85) and a reach above .65 (.74 to 1.34). All 4 shown ones have a reach below .65.
- With `fold_covariance=False` all 12 keep the same status, ratio and reach. The reach divides by the SE of the curve, not by the longer one.
- The second route to this status needs a bound below .01. The bound here is .01.
- The withheld fits are the worse ones: coverage .868, SE ratio .846, error +.38 of an SD. The shown ones cover .940.

## What was checked and holds

- **Truths.** Own law, own Q-learning and Monte Carlo of the fold rules, one pilot draw each. The gaps are at most 1.7 Monte Carlo errors and at most 1% of an SE.

  | cell | mine | harness |
  | --- | --- | --- |
  | P1 | .553513 | .553679 |
  | P2 | .870997 | .870866 |
  | U4 | .533155 | .533315 |
  | U9 | .504016 | .503925 |
  | R1 | .436988 | .437091 |

- **The pilot stands for this commit.** `src/` moved after the pilot's commit. Sixteen refitted pilot draws (P1, P2, U4, U9 and twelve of R1) return the same SE at HEAD, with no difference.
- **Seeds.** The four modes use different labels. No two attempts share both the sample seed and the fold seed. Pilot and study share 13 single 32-bit sample seeds among 232,000 and 294,000, where chance gives 16. No smoke seed is shared with another mode. The primary's sample seeds meet no other cell's, and its property rows reuse its draws by design.
- **Something to measure.** By arithmetic from U1 and N1, half the term gives a ratio near .90 at U1 and twice the term near 1.20. Both fail. The primary's floor of .90 fails without the term (.880).
- **Controls.** N1 and N2 have U1's law, their own seeds, and fail in the direction they target.
- **Positivity.** R1's rarest path is near the bound of .01, which is why its fits are withheld. The other laws measured keep at least 50 rows on average in every arm stratum of a pair fit.
- **Linear remainder.** The form does not arise: no regression is fitted on an estimated index.
- **Nuisances.** Correct models in the gated cells apart from U10. No cell gates or labels a learner.
- **Comparator.** None, as declared. Nothing is paired.

## Not checked

- The truths of S1 to S7, U2, U3, U5, U6, U10 and O1 to O3 by my own code. The design test covers O1 and U6, and the implementation review covers U2, U5 and S1.
- U10's final pilot, and the reason that its interval is too long.
- No smoke of the registered driver was run. The blocker is read from its code.

## Repeat

**Verdict: queue as is.** 0 blockers, 0 should-fix, 2 nits. Read at cleverly-tmle `5638348d`, as the diff from `dcfd2c1b`. Only the fixes and the cells they touch (R1, U10, P1, P2) were checked.

| finding | fix | reading |
| --- | --- | --- |
| 1. policy | `publication_policy="reporting"` | closed. The gates and bands are unchanged |
| 2. R1's end | `declared_limit` accepts R1 only when `without interval` is its one red leg and every lost interval has the status `truncated_cumulative_plugin` | closed. A single refusal, or another red leg, keeps `wait`. The owner row opens at registration, where the ledger test requires it |
| 3. U10's ratio | the gate is back, the red is declared, and the page says that no check has established the reason | closed. At 832 pilot draws the ratio is 1.101 (99% interval 1.03 to 1.17) and coverage .972 |
| 4. P1 and P2 | P2 at 32,000 draws, with the two readings computed apart | closed. My figures: P1 .960 and P2 .904 calibrated, as on the page |
| 5. nuisance error | the three columns are in U10's rows | closed. A refitted pilot draw gives .057, .088 and .197, with the estimate and SE unchanged |
| nits 6 to 8 | `bound_ratio`, `omission_reach` and `plugin_ratio` published, U10's pilot row updated | closed |

**U10 at 4,000 draws.** The declared limit is the reading with chance .969. The ratio is green with chance .017. Its interval passes 1.20 with chance .014, which `disposition` reads as `revert term`. Stopping the pilot at 832 draws is sound: it was stopped for the coverage leg, and the study uses other seeds.

**All together.** The chance of any undeclared action is at most .055: .041 from before, plus U10's .014. The limit is .10.

The approval of U10 covers its declaration, not a cause. Its row keeps `diagnose_first`, and its owner row must carry the open question.

**Checked:** the design test passes (18 tests). **Not checked:** the smoke and merge of the registered driver, which I take from the request.

**Nits**

10. `test_no_undeclared_action_together` leaves out U10's chance of .014 to pass 1.20, although that reading is an undeclared action. The sum stays under .10 with it. Test only.
11. `guide/studies.md` asks the declaration to say how often a true ratio of 1.10 reads conservative. It is .011 for P1 at 16,000 draws and about .00001 for P2 at 32,000. One sentence on the page. Text only.

Nit 9 of the first review (plan section 5) was not checked again.
