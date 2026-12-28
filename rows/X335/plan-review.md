# X335: review of plan rev 1

**Verdict: amend then implement.** The theory holds, the pilots reproduce, and the term can be built where section 3 puts it. One failure path would make fits that run today raise. The hardest input I found is not in the plan. The study needs a third outcome for a straddling ratio, one more cell and larger sizes.

- Read: [plan.md](plan.md) rev 1 at plans `7478e055d97ecde24caa20dd02dcbac40f7220a1`, with [evidence/](evidence). Code: cleverly-tmle `0c2e4d0b`, and X332 at `8fead5c7`.
- Findings: 0 blocker, 5 major, 10 minor, 1 nit.
- Not checked: the full test suite, the three-node copy against the package, the run times of three-node fits, and the boosting and forest rows (read from the table only).
- My scripts are in `/tmp/x335-review` on the review machine, and that folder is temporary. Each number below names its script. Every script ran as `OMP_NUM_THREADS=1 PYTHONPATH=. .venv/bin/python -B <script>` from the cleverly-tmle checkout. The laws I tried are written out in the Early challenge section, so that they can be run again.

## Plan claims checked

| claim | verdict |
| --- | --- |
| E[F_u F_v] = E[T_uv T_vu] at any K | Right. Each of the three dropped products has mean 0 given the rows outside one fold, or outside both. None needs a node count or a correct model. `enumerate_identity.py`: .190265067412 on both sides, difference 1.1e-15 |
| Refit the recursion without both folds, where X332 keeps Q_v | Right choice. It is the exact form, and one recursion serves both orders. No known regime can stand beside a learned regimen, so X332's reason is absent |
| The mechanism stays that of the fold | Right to first order. "Changes nothing measurable" is false at a rare arm (finding 2) |
| Containment | Right: the added part is never negative and the interval is symmetric on its scale |
| Linear remainder: the form does not arise | Right. The node regressions condition on the history, not on an estimated index |
| The label lookup would use the wrong rules | Right. `sequential.py`, `_cumulative_with_unbounded`, reads `self.treatment[time - 1][plan.label]`, and `with_assignment` keeps the label |
| The curve function can be pinned to the package | Right. With targeted predictions it equals `influence_curve_scaled + psi_scaled` to 1.7e-15 at default settings, and to 1.0e-15 with node bounds (`compare.py`, `routes.py`) |
| The copies equal the package | Right at two nodes. On three samples (no effect, constant .2, the study's law) with a tight solver: the estimate to 6.4e-14, the SE up to n against n - 1 to 2.2e-13, and C equal to 7 digits (6.613732e-05, -8.195821e-05, 4.090199e-05) |
| Cost: about 1.7 s after | About right: .40 to .43 s for the fit and 1.02 to 1.06 s for the term, one core (`compare.py`) |
| 360 and 765 more regressions, 5.5 times | Right: 45 x 8 beside 80, and 45 x 17 beside 170 |
| No effect: .878 to .947 | Reproduced on new seeds. `run_copy.py null 200 3 7000000 <folder>`: 4,848 draws, needed .646, added .705, coverage .875 to .946, SE ratio 1.011 |
| The numbers of section 0 | They match `summary.csv`, except finding 11 of that table (finding 8 below) |
| N1 and N2 can show their failure | Yes. On those 4,848 draws the SE ratio is 1.64 with T * T and coverage is .875 without the term (`nulls.py`) |
| The enumeration control "regressions of node 2 from the fold's fit" can fail | Yes: .187459 against .190265 (`enum2.py`) |
| `refute`, the truncation curve and `benchmark` refuse | Right (`readers.py`). `refit()` refuses by code (`estimator.py:11304`) |
| File and line citations | Right, except `_memory_guard.py:2499` (finding 16) |

## Early challenge

Section 2a answers the four questions. Its route list has two wrong routes (findings 6 and 7) and leaves out two readers (finding 10).

I tried these laws on the plan's own copy (`stress.py <name> <seconds> <processes> <offset>`; `stress2.py` for the second rare-arm run). Each has no effect of A1 or A2 on Y, no effect of A1 on L2, 2,000 rows and 10 folds, unless stated.

| input | draws | needed, added | today | after | SE ratio |
| --- | --- | --- | --- | --- | --- |
| strong confounding, weights at the bound: G1 (3, -1), G2 (-.2, 1.5, .8), Y_MAIN (-.2, 1.5, -.5, 1) | 3,408 | .41, .33 | .891 | .941 | .963 |
| the same, 500 rows, 5 folds | 13,488 | .25, .25 | .903 | .951 | 1.004 |
| rare outcome, mean .042: Y_MAIN intercept -3.2 | 3,168 | .63, .62 | .873 | .942 | .984 |
| A1 moves L2 by -.8, A2 has no effect | 3,552 | .51, .60 | .894 | .949 | 1.024 |
| opposite effects: +.15 at node 2, -.15 at node 1 | 3,648 | .54, .62 | .885 | .943 | 1.021 |
| node 1 constant 1.0, node 2 .1 L2 | 3,408 | .40, .41 | .904 | .947 | 1.002 |
| effect .6 at both nodes, only where W2 = 1 | 2,752 | .38, .40 | .906 | .944 | 1.006 |
| 3 folds | 13,104 | .38, .39 | .906 | .960 | 1.045 |
| **rare arm at both nodes: G1 (.8, -2.5), G2 (-2, .3, .4)** | 2,688 | .72, .58 | .860 | **.931** | **.933** |
| **the same, new seeds** | 7,232 | .70, .58 | .859 | **.929** | **.938** |

## Findings

### Major

1. **A pair without a follower raises, and the fit is lost.** Section 2a says that an arm prefix without followers falls back, and that any `ValueError` does. Section 3.6 reuses X332's `pair_errors`, which catches `ValueError` only. Here that case raises `LongitudinalError(CleverlyError)`, which is not a `ValueError` (`src/cleverly/exceptions.py:158`).
   - Evidence, `fallback.py`: a panel of 1,000 rows and 3 folds whose stratum (1, 1) has no row in one fold. Today the fit runs and reads `supported`. The pair fit then gives "NOT a ValueError, propagates: LongitudinalError no unit followed regimen 'learned regimen' through time 2".
   - With the default on, such a fit would stop with an error where it gives an estimate today.
   - Fix: check every pair before any learner. Run the follower check of `branch_plans` on each pair's complement, as X332's `check_pair_support` does for arms, and turn a failure into `PairFitError`. In the longitudinal pair loop also catch `LongitudinalError`, because the followers of a pair's own rules are known only after its rules are learned. Test both places, and keep the test that a `RuntimeError` propagates.

2. **A rare arm is the hardest input for a common learner, and the plan does not have it.** With the study's own learners and correct mechanisms, coverage goes from .859 to .930 (9,920 draws in the two runs) and the SE ratio is .933 to .938, against 1.00 to 1.03 in the plan's cells with these learners at 2,000 rows. The term adds .58 where .70 is needed.
   - Two sentences do not hold there. "Refitting it changes nothing measurable": on the 7,232 paired draws the refitted mechanism adds .637 against .582, and covers .932 against .929. "The term is therefore a little too large ... which is the safe side": here it is too small. Strong confounding points the same way (.33 added, .41 needed, error .04).
   - The rule still helps, so this does not stop the row. But the study as declared would never show it, and the text would claim more than was measured.
   - Fix: put the rare arm in 2a.3, and add it as a study cell with its reading declared before the run. Say in section 2 that the kept mechanism costs something when an arm is rare. Compare the refitted mechanism on this law before the code is written: it needs the treatment and censoring fits once more per pair. Then either ship it or give the reason for not doing so in numbers. The label stays as it is.

3. **The sizes and the budget do not reach a .90 chance for the whole study, and only the coverage legs are shown to pass.** The chance paragraph gives above .99 for the .92 floor. The SE-ratio legs decide.
   - Evidence, `nulls.py`: true ratio at the pilot's value, standard error .707/sqrt(R), the pilot's error averaged in. With a sizing pilot of 4,000 draws, 8,000 in each cell and 16,000 in P2, the chances are P2 .84, U6 .954, U5 .963, P1 .964, U7 .984 and U4 .991. The misses of the twelve cells with a ratio gate sum to .31. With 16,000 everywhere they still sum to .19, of which P2 is .16. The declared limit is .10.
   - The plan says that a sizing pilot sizes every cell. At 4,000 draws the pilot's own error is too large for that, so the 90 and 32 CPU-hours are too low.
   - Fix: give P1, P2, U5 and U6 at least 8,000 sizing draws, name the replications that bring the sum to .10, and restate the budget. If P2 takes the conservative reading, declare it for every calibration cell of its arm, as [studies](../../guide/studies.md) requires, with the chance of each reading.

4. **The red-cell table leaves outcomes open.** A gated SE-ratio interval that straddles an edge means "inconclusive, and the term waits. No draws are added". Nothing ends that wait, so a study can finish with neither a pass nor a red. By finding 3 this is the likeliest unwanted result. The primary's SE band has no row of its own, and U8's row does not say what happens to a ratio far from its pilot value.
   - Fix: say who decides after a straddle and on what. For example: a diagnosis, then one fresh declaration of that cell with new seeds, sized from both runs, and the fallback of 2a.4 if it straddles again. Add the primary's SE band to a row. Say that U8's ratio gates nothing at any value.

5. **The weakest three-node law of the pilots is not in the study.** `const05_3` reads .943 after and .862 today, the lowest "today" at three nodes. The plan cites it as the weakest three-node reading, but the only small-effect cell at three nodes is U6, no effect (.948). The claim "no effect or small effects, at any number of nodes" would then rest on 1,904 pilot draws of a copy.
   - Fix: add constant .05 at three nodes, 3,200 rows, 10 folds, gated like U6 and with U6's row in the red-cell table. At 8,000 draws the floor of .92 is passed with a chance above .99, at about 11 CPU-hours.

### Minor

6. **A stratum with one outcome class is not an unfittable pair.** The package fits it as that constant (`constant_target`, `sequential.py:5255`). `oneclass.py`: a pair complement whose stratum holds only 1 learns its rules without an error. So the fallback of 2a.2 and the second witness of the fallback test never happen. Fix: drop both, and test instead that such a pair gets a term equal to the longhand.

7. **The boundary node supplement cannot meet the term.** `_boundary_reach` puts a learned regimen out of reach (`estimator.py:12000`, key `learned_rule`), so its variance never holds the supplement. X332's `make_estimate` also raises a `ValueError` when it gets both. Fix: remove the route from 2a.2 and from the options row of section 4. Test that a constant node keeps its withheld status with the term on.

8. **Finding 11 of section 0 overstates the agreement.** "Within .003 of each other in every cell" is false in `summary.csv`: `const05_binary` reads .9361, .9380 and .9338 (spread .0042), `const1_mean_v5` spreads .0039 and `null_n500` .0033. Fix: "within .005", with the rare arm as the exception.

9. **The argument for the uncentred term leaves out the cross terms.** E[m_vu m_uv] >= 0 is right, but E[m_vu (F_u - F_u^v)] is not 0, because both read fold u. X332's plan says that these terms have no known sign. Fix: say so in section 2 and in the page, and replace "therefore" by what the pilots measured.

10. **Section 6 leaves out readers that work today.** "Contrasts: none exist" is true of reported ones only. `result.contrast(logit, ["ey_regimen[learned regimen]"])` returns an estimate with an SE (`contrast.py`: .1333), and `1 - value` does too. They pass through `smooth_contrast`, where X332 combines the records. `diagnostics.learners()` prints the full SE in its header (`_learner_assessment.py:3272`). `wald_test()` and `covariance()` read the variance. Fix: add these to the table, with a test that a logit contrast of the value scales C by the squared slope.

11. **`ratio_trim=` is listed as "corrected", but it reports no interval.** Its status is `trimmed_ratio_plugin`, also at a quantile of .9999, and `.std_error` refuses (`routes.py`). Only `plugin_std_error` changes. The trim's threshold is also a quantile over all rows, so the identity is not exact there. Fix: say both in the table of section 1 and under "What is not in the term".

12. **The option is not in the plan's fingerprint by itself.** `_plan_fingerprint` digests `plan.values` only (`estimator.py:1760`), so `True` and `False` give one digest. Fix: name the place that records the option, and test that the two configurations differ.

13. **Study declaration gaps.** O1 names no outcome law, no node-2 learner and no truth for a continuous outcome. The quadrature and `outcome_learner()` of `_learned_regimen_law.py` are for a binary one. N1 and N2 use U1's draws, while the design rules of [studies](../../guide/studies.md) ask for controls in their own cells with their own seeds. X332 does the same, so either cite an accepted exception or give the controls their own seeds.

14. **The documentation list misses pages.** The roadmap's X11 part (b), `docs/roadmap.md:941-957`, says that both fits read supported, and the plan names F27 only. `nuisance-learners.md:399-401` lists the fits that are not kept, and the pair fits join it. `docs/development/example-notebooks.md` describes the notebook. Fix: add the three.

15. **Tests that pin the two rows are not named.** They are `tests/end_of_study_targets.py:190` and `:616`, `tests/unit/test_measured_target_inventory.py:1009`, `tests/unit/test_measured_targets.py:183` and `:1065`, `tests/unit/test_support_rows.py:196`, `tests/studies/support_cases.py:2995-3018`, `test_longitudinal_learned_regimen.py:732`, `test_longitudinal_learned_regimen_k.py:1035`, and the design tests of the three studies. The text of `_support_rows.py:614` names the rows too. Fix: list them in step 3.7, so that the registry commit is complete.

### Nit

16. `_memory_guard.py:2499` is the sentence of the refusal, not the count. The count enters through `learned_nodes` at `:411` and `:2916`.

## Scope and tests

No other finding on scope. The extension uses standard steps, every composition that the plan leaves out still refuses, and no choice trades quality for study time. Each other row of section 4 has a witness that is not zero at the truth, or a control that can fail.

## Remediation, rev 2

Every finding is adopted. Checked by the plan's author on the scripts in [evidence/](evidence).

| finding | in rev 2 | where |
| --- | --- | --- |
| 1 (major) pair without followers | All pairs are checked before any learner, and the pair loop also catches `LongitudinalError`. Both places have a test, with "catch `ValueError` only" as the mutation | 2a.2, 3.6, 4 |
| 2 (major) rare arm | Reproduced on new seeds: .863 today; .932 with the fold's mechanism and .935 with a refitted one (4,480 draws); at 5 folds .938 and .944 (4,864). The mechanism is now refitted for each pair, which is the exact form. It agrees with the package to 7 digits. The rare arm is in 2a.3 and is gated cell R1, with its reading declared | 0 (findings 11, 12), 1, 2, 2a.3, 5 |
| 3 (major) study sizes | Sizes raised, the sizing pilot is half the study's draws in each gated cell, the chances come from `chances.py`, and the budget is restated. The conservative reading is declared for P1 and P2 alike | 5 |
| 4 (major) open outcomes | A straddle gets one fresh declaration of its cell, then an end. The primary's SE band has a row. U8's ratio gates nothing | 5 |
| 5 (major) three nodes, constant .05 | Gated cell U9, read as U6 | 5 |
| 6 one-class stratum | Dropped from the fallback; tested as a pair that has its term | 2a.2, 4 |
| 7 boundary supplement | Route and test row removed; a test that a constant node stays withheld | 2a.2, 4 |
| 8 "within .003" | Replaced by the measured spread and the rare arm | 0 (finding 11) |
| 9 cross terms | Stated; the claim is now what the pilots measured | 2 |
| 10 readers | Three rows added, with tests | 4, 6 |
| 11 `ratio_trim=` | Own row in the table; the threshold is named among what the term leaves out | 1, 2, 2a.2 |
| 12 fingerprint | The place that records the option is named, and a test compares the two | 3.5 |
| 13 declaration gaps | O1 has its law, learner and truth. N1 and N2 have their own seeds | 5 |
| 14 documentation pages | Added | 7 |
| 15 tests that pin the rows | Listed | 3.7 |
| 16 (nit) `_memory_guard.py` | Corrected to `:411` and `:2916` | 3.8 |

Findings 2 to 5 change the method or the study, so the review is repeated on the fix.

## Repeat, rev 2

**Verdict: amend the text, then go on to the independent challenge.** Read at plans `4d82d0ebed61b96a492484b69ce2369fa7f9a4f5`, rev 1 to rev 2 only. The refitted mechanism is right and works through the call that the plan names. All 16 findings are answered. The change brings 0 blocker, 0 major and 4 minor findings, all in the text of the plan. None needs a new pilot or another repeat.

### Findings 1 to 16

| finding | holds as answered? |
| --- | --- |
| 1 | Yes. Pairs are checked before any learner, `LongitudinalError` is caught in the pair loop, and "catch `ValueError` only" is the mutation |
| 2 | Yes. The mechanism is refitted, and the rare arm is in 2a.3 and is cell R1. Finding 18 asks for its known-mechanism form too |
| 3 | Yes. `chances.py` gives the plan's numbers, and its assumption holds (below) |
| 4 | Yes. Each straddle now ends. One overlap between two rows is left (finding 19) |
| 5 | Yes. U9 is gated as U6 |
| 6 to 12, 14 to 16 | Yes, in the text at the places that the table names |
| 13 | Yes for N1, N2 and the law of O1. The truth of O1 needs one more sentence (finding 20) |

### Checks

- **The refitted term, package against copy** (`rev2.py`, one new sample a law, tight solver): 6.2471866e-04 (no effect), 3.4449900e-03 (rare arm) and 4.3306287e-05 (the study's law), equal in all 8 digits. With the fold's own mechanism the rare arm gives 3.0103742e-03, so the mutation control of section 4 can fail there.
- **The identity.** With g_uv the fitted parts of F_v^u all come from outside both folds, so the proof covers them, and the centring is the only step left. For `ratio_trim=` the plan now says that the threshold is another.
- **A pair complement with nobody censored at a node** (`rev2.py`): `fit_mechanism(fit_rows=)` returns retention 1 there and does not raise. No new failure route.
- **Chances** (`chances.py`): sum of the misses .0567, U9 .985, U6 .988, P2 calibrated .962 and conservative .038, a true ratio of 1.10 conservative with chance .0098, and 184 and 92 CPU-hours, as the plan says.
- **Its standard error of .707/sqrt(R)** leaves out that the reported SE varies between samples. From new draws the constant is .709 (error .022; no effect, 3,168 draws) and .705 (error .031; three nodes at .05, 1,056 draws). At the rare arm it is .86 (error .065; 960 draws), and R1 has room for that. So .707 stands. The margin is thin: with .75 in every cell the sum is .105. The sizing pilot should therefore use the constant that it measures.
- **The numbers of section 0 and 2a.3** match `summary.csv` where I compared them, and the largest spread between forms outside the rare arm is .0042, inside the stated .005.
- **The rare arm, all draws.** The first review's second run read the refitted form at .932 with an SE ratio of .952 (7,232 draws). The plan's run reads .935 and .961 (4,480). Together they give about .933 and .955. R1's gates hold at those values too.

### New findings

17. **Minor. `hazard_pooling="pooled"` cannot reach a learned regimen.** `refuse_pooled_designs` refuses every design with a treatment decision at more than one node (`src/cleverly/longitudinal/pooled_hazards.py:69`), and a learned regimen has at least two. `pooled.py`, with and without a time-varying covariate: `CapabilityError`, "its node designs differ". So the route in 2a.2, "pooled retention" in the options row of section 4 and `hazard_pooling` in step 3.1 describe a test that cannot be built. Fix: mark the route as refused today, and drop the test and the argument.

18. **Minor. The weakest reading of the study's own learners is in no cell.** The rare arm with a known mechanism reads .923 with an SE ratio of .922 (2,368 draws), under the band and under R1's .935. O2 measures a known mechanism only where no arm is rare. The plan names the number in 0, 2a.3 and 2b, but the page would rest on a pilot of a copy. Fix: add it as a reported cell beside S1 to S5, 4,000 draws, about 3 CPU-hours, and give its number in the limits.

19. **Minor. Two rows of the red-cell table claim R1.** "Any gated SE ratio wholly outside its band" makes the row wait and can end in the fallback. R1's own row says that the term ships for coverage or SE ratio. The straddle row has the same overlap, which R1's row settles for a straddle only. Fix: write "any gated SE ratio but R1's" in the general row, and "but R1's" in the straddle row.

20. **Minor. O1's truth does not come from the quadrature as written.** Its node-2 learner is quadratic in L2, so the sign of the blip can change twice. `RulePair` holds one slope and one offset (`tests/studies/_learned_regimen_law.py:397`), one threshold per row. The truth is still right at this law, because with no effect and L2 unmoved by A1 every rule has one value. Fix: say that the truth is that constant, and that `oracle_se` is not reported for O1. Otherwise use a node-2 basis that is linear in L2.

### Remediation, rev 3

All four are adopted: 17 in 2a.2, 3.1 and 4 (the route is marked as refused); 18 as reported cell S7; 19 in the red-cell table; 20 in O1's law. The sizing pilot also uses the spread of the SE ratio that it measures. Text only, so the review is closed.
