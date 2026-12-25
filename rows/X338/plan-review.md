# X338: plan review (of plan rev 1)

**Verdict: amend then implement.** Blockers 2, major 4, minor 5, nit 0.

Read at plans commit `9e247ce57fe1406707318eab7be325451d582283`, against cleverly-tmle `482e8188` in `/tmp/w319`, with `ed215ace` and `25364f4d` for differences. The gap is real, the status is the right remedy, and no new interval is proposed. But the rule as written keeps two kinds of interval that miss as badly as the ones it withholds (findings 1 and 2).

Scripts are in `/tmp/rev338` (`strat.py`, `ret.py`, `few.py`, `cond.py`, `plans.py`), run with the project's venv. Each imports the library from `/tmp/w319/src`. `strat.py` and `ret.py` apply the plan's rule to the public fits, because no library code exists yet.

## Verified plan claims

| claim | verdict |
| --- | --- |
| `estimator` lines 5913, 6873, 8641, 10576, 11141, 11421, 14741 and 14909 | correct |
| `blip` lines 476, 651, 1764 and 2319; `msm` lines 1107-1150 and 1344 | correct |
| `_inference_status.py:1391` is the status record; `inference.md:1229` is its row | wrong at the cited commit: 1434 and 1424 (finding 7) |
| a coefficient never reads the rule, and a test pins that (`test_longitudinal_bounds.py:551`) | correct |
| the loading is $M^{-1}h\varphi$, from `projection.jacobian` and `weighted_design` | correct under every link: `_influence` inverts the same matrix, and `solve_projection` puts the slope in $M$ alone |
| the term of an unread cell does not reach the coefficient | correct for a whole cell. The same argument holds row by row, and the plan does not use it (finding 1) |
| the $10^{-9}$ tolerance | sound. Rounding left at most 2.9e-12 of the largest loading at covariate mean 2010 and SD 3, a design the rank check already refuses (`cond.py`) |
| a blip coefficient reads exactly its level's cell and the reference's cell | false with fitted censoring before the visit (finding 2) |
| the refit paths drop a refit that carries this status (`cluster_jackknife.py:648`, `replicate.py:963`) | correct |
| the withholding status comes before the floor statuses | correct (`STATUS_RECORDS` order). It erases the earlier one (finding 3) |
| linear-remainder check | passes. The omitted term is linear in the outcome error, and the plan withholds there |
| coverage at bound .15, a0 = -.9 | reproduced: `always` .775, SE/SD .664, on 200 draws (plan .785, .64) |
| pass probabilities | reproduced with exact two-sided 99% limits: .811, .975 and .992 at 3,000, 5,000 and 6,000; .871, .956 and .996 for .942 against .925 |
| changes at `ed215ace` | the cited functions still exist, at moved lines (`_truncation_status` 5932, `_msm_estimates` 6892, `_truncation_mode` 11160, `_node_status` 2324). I found no change there that alters the plan |

Not checked: Petersen et al. (2014), Appendix B. The plan says that it did not read it either. The census and the 1,000-draw tables were not rerun.

## Findings

### 1. Blocker: the rule asks which plans a coefficient reads, but not which rows

T1 takes a plan's clipped share over all its scored rows. A coefficient can read a plan on a few rows only: a stratum term, or a plan by modifier interaction, has a loading of exactly 0 on the other rows. The share is then diluted by rows that the coefficient does not use. The rule keeps bad intervals, and it withholds good ones.

Law of `strat.py`: two visits, 4,000 rows, a binary stratum S, plans `never` and `always`, terms `S0, S1, always:S0, always:S1`. Treatment is rare in S = 1. GLM learners, in sample, bound .06.

| command | term | clipped, whole plan | clipped, rows it reads | the plan's rule withholds | coverage of the kept intervals |
| --- | --- | --- | --- | --- | --- |
| `strat.py .06 .3 -1.6 4000 800` | `always:S1` | .025 | .313 | 0 of 800 | **.728** (SE/SD .544) |
| same | `always:S0` | .025 | .012 | 0 of 800 | .950 |
| `strat.py .06 .5 -2.0 4000 400` | `always:S1` | .052 | .541 | .598 | **.466** on 161 fits |
| same | `always:S0` | .052 | .012 | .598, although it covers .940 over all fits | .925 on 161 fits |

So the row's first two acceptance criteria both fail on an ordinary effect-modification model. Every design in the evidence uses plan dummies or a dose, whose loadings are nonzero on every row, so the evidence could not show this.

**Fix.**
- Take T1's share, and T2's small-probability flag, over the scored rows where the coefficient's loading on that cell is nonzero under the same tolerance. For a stratum term this equals the rule of the stratum's own plan mean.
- `cells_read()` must return a row mask per cell and term, not cell indices.
- State what happens when the loading varies smoothly with a modifier. A share weighted by the size of the loading within the cell is the natural candidate. I did not find a law that separates it from the unweighted one, so measure it before choosing.
- Add a unit test with both stratum terms, and a control that uses the whole-plan share.
- Add two study cells: `always:S1` as control and withheld share, `always:S0` as selectivity.
- The blip needs the same rule, because its features can be stratum indicators.

### 2. Blocker: a blip coefficient also divides by a clipped retention that the rule never reads

With censoring before the declared visit, `fit_prefix_retention` bounds the cumulative retention with the same `g_bounds` (`_prefix.py:235`). The coefficient's curve divides by it, in the pre-visit stage and through `kappa` (`blip.py:1379`, `:740-753`). The visit's own working-model fit does not hold this probability in its cells, so its flags stay clean. The plan reads "exactly those two" cells.

Law of `ret.py`: censoring at visit 1 depends on W, treatment at visit 2 is a fair coin, 4,000 rows, two folds. The coefficients are those of visit 2.

| command | retention clipped | the plan's rule withholds | `intercept`: coverage, SE/SD | `W`: coverage, SE/SD |
| --- | --- | --- | --- | --- |
| `ret.py .25 -0.8 4000 600` | .163 | 0 of 600 | **.817**, .691 | **.902**, .806 |
| `ret.py 1e-6 -0.8 4000 600` | 0 | 0 of 600 | .947, .988 | .972, 1.001 |

Coverage here is of the estimates' own mean, as in the plan's blip table, so the short standard error alone causes the miss. `blip.py` raises no truncation warning for the retention.

**Fix.**
- Compute both flags from `PrefixRetention.factors` and `.cumulative` at each earlier visit, on the rows that stage scores, and pass them to `_truncation_status` with the two cells' flags. Every coefficient of that visit reads them, subject to finding 1.
- Make the truncation warning name the retention.
- Test 4 needs a frame where only the retention clips, with a control that drops these flags. Add a study cell for it.
- Repeat the blip census with the retention included.

### 3. Major: dropping the visit fit's truncation status also drops its few-cluster status

`_truncation_status` returns one status and does not record the one it replaced. `few.py 5` (5 clusters) gives:

    bound .4:   ey_regimen[always] truncated_cumulative_plugin, design_status None
    bound .001: ey_regimen[always] few_cluster_plugin,          design_status None

The plan has `_node_status` drop the truncation status as it drops the few-units one. That branch reads `design_status or inference`, and here `design_status` is `None`, so the earlier status is gone. `BlipProjection._estimates` adds only the floor of three clusters, because it relies on the visit fits for the rest (its comment before `restamp_cluster_reference`). A blip with few clusters, whose visit fit is withheld on every inner coefficient, could then lose its few-cluster label at the other visits.

**Fix.** Store the replaced status in `design_status` when truncation is stamped, or have `_node_status` read the fit status from before the truncation step. Test it: 5 clusters, two visits, only the second clips, and the first visit's coefficients keep the few-cluster status.

### 4. Major: the study declares no red-cell reading and does not say that it is gated

`guide/studies.md`, "The path of a study", step 1, asks for both before the first run. Section 5 gives gates, and section 2a says only when the row ends. Cell E is the likely red. Its pilot value .942 rests on 189 fits, a Monte Carlo SE of .017. At 6,300 kept fits its pass probability is .998 if the truth is .942, .679 if .935 and .133 if .93.

**Fix.** Say that the study is gated, and give the reading of a red cell of each kind (C, W, S, D, E, N, B). For E, say now what a true coverage just under .925 means: the 5% constant is too loose for coefficients, which returns to the plan and is not an owner row. Recompute the joint probability with the new cells. With my inputs (S1 to S3 and B2 at .95, N at .968, E at .942) it is .967, so there is room.

### 5. Major: the study's gated arms may not be correctly specified

Section 5 says that the GLMs "approximate the outcome regressions" and leaves an exact law to the design review. `guide/studies.md`, "Nuisances in estimator studies", asks for a correctly specified arm, and its cells gate. The omitted term is linear in the outcome error, so a wrong outcome model adds bias to the very cells that measure the standard error.

**Fix.** Decide it in the plan. Use a law where every sequential regression is in its learner's model, for example a discrete history with saturated GLMs. Keep the present law as a second, reported arm if wanted.

### 6. Major: section 6 does not answer for the assessment operations

It says that the truncation curve is the one operation whose output changes, because a row loses its interval. Both halves are wrong. An `LTMLE` working model's curve reports point estimates and an `inference_status` column, with no interval (`msm-projections.md:449-451`, `estimator.py:15427`), so only the status changes. Other operations do branch on the status:

- refutation: `refute.py:4793` drops the SE-ratio and coverage readings, `:4987-4996` relabels the standard error as a plug-in, and `:7691` reads it for each refit;
- the summaries and rejection tests: `_refute_summary.py:352`, `sensitivity/_summaries.py:453`.

**Fix.** Add a table with one line for each plot and each refutation, validation and sensitivity operation, for a withheld working-model coefficient and a withheld blip coefficient. Each line gives supported with a test, refused with its code and text, or unchanged with the reason. Test at least `refute()` on a withheld coefficient.

### 7. Minor: two anchors and two pages

The record is at `_inference_status.py:1434`, and the table row at `inference.md:1424` (1511 at `ed215ace`). `msm-projections.md` is missing from the page list, although it is the reference page for working models. `user-guide/longitudinal-estimators.md:601-603` needs the coefficient case too.

### 8. Minor: a contrast of two withheld coefficients can be sound

With one dummy per plan and a clipped reference plan, every dummy is withheld. `always` minus `first` does not read the reference, yet `result.contrast()` inherits the status. The same contrast of plan means would show its interval. This errs on the safe side. State it in the docs with the remedy (choose another reference plan, or fit without `msm=`), and pin it in test 9.

### 9. Minor: the evidence table calls `second` a coefficient whose plans "hardly clip"

At bound .15, a0 = -.9, the plan's rule withholds `second` in .855 of 200 fits, and it covers .985 (`plans.py /tmp/w319/src OUT ltmle .15 -.9 4000 200`). `first` is withheld in all of them and covers .965. Say in results.md, section 2, that the rule withholds these too, as it does for the equal contrast of means. The S cells do need the changed law that section 5 promises.

### 10. Minor: the census covers three studies

Section 5 says that no registered study is expected to rerun, but only three were replayed. The plan schedules the others before the first code change, which is enough. Name them in the plan: `longitudinal_msm`, `crossfit_longitudinal_msm` and `longitudinal_sdr` fit `msm=` too, as does `few-cluster-longitudinal-msm`. The census must use the amended rule.

### 11. Minor: the mode for the blip is not stated

`_truncation_status` needs `"auto"` or `"fixed"`. `BlipProjection` has no `_truncation_mode`, and its truncation curve refits at a numeric pair. Say that the mode is `"auto"` when the projection's own `g_bounds` is a string, and what a replay at the fitted bound reads. As written, that replay would be `"fixed"` and could show an interval that the fit withholds under T2. `LTMLE` avoids this in `_replay_truncation_mode`.

## Checks with no finding

- **Rule, other shapes.** Saturated and unsaturated models, both nonidentity links, one-plan models and rank deficiency: a zero loading is a true zero, and singular designs are refused. Hazard and survival cells carry their own horizon's nodes.
- **Repeats, folds, bands and joint tests.** The strictest status over the draws applies before the median, and each reader checks `supplies_inference`.
- **Serialization.** The status is stored on the estimate.
- **Nuisance standard, points 1, 2 and 4.** No learner is added, tracked or recommended. Point 3 is finding 5.

## Open question

Log and logit models lose more intervals than they must. Accepting that is right: the two weighted cuts across plans kept intervals that cover .88. Finding 1 does not reopen it. It restricts the rows within a plan, and an exactly zero loading is not a materiality cut.

## Remediation (plan rev 2)

| # | severity | outcome |
| --- | --- | --- |
| 1 | blocker | Fixed, section 2. The share counts the rows that a coefficient reads. For a smooth loading the choice was measured ([results](evidence/results.md), section 7): the plain and the loading-weighted share each miss a case, so the rule reads the larger. Test 12 with three controls, study cells C, W and S |
| 2 | blocker | Fixed, section 2, "The blip". Three sources, with the retention on the rows followed to the visit and on the rows scored before it. The warning names it. Test 13, study cell B3, and the census repeats |
| 3 | major | Fixed another way, section 3. `design_status` is not used: `_status_before_deciding` (`results.py:935`) reads it, and a contrast could lose the withholding. `MSMRegimenFit.floor_status` keeps the earlier status. Tests 4 and 9 |
| 4 | major | Fixed, section 5: the study is gated, and each red cell has its reading. E's pass probabilities at .935 and .93 are stated |
| 5 | major | Fixed, section 5: a discrete law with cell means gates, and the law with approximate outcome models only reports. Piloted, with an unclipped reference cell R |
| 6 | major | Fixed, section 6: one line for each operation. Tests 9, 10 and 14 |
| 7 | minor | Fixed, sections 5 and 7 |
| 8 | minor | Documented as a limit in section 7 and pinned by test 9 |
| 9 | minor | Fixed in results, section 7 |
| 10 | minor | Fixed, section 5. The census uses the final rule |
| 11 | minor | Fixed, section 3: a `_truncation_mode` for the blip. Test 13 |

The measurements for finding 1 also showed plan means that miss under the 5% line. Row X340 holds that.
