# X345 plan review 2

**Verdict: amend then implement.** Rev 2 closes 14 of the 17 findings. Findings 1, 2 and 16 are closed only in part: four routes or inputs that the new text covers or calls closed still show an interval with coverage near 0. No blocker.

Read: plans commit `ee37e5c187003bdc52ece792ecda65692d788e7e` (rev 2), its diff from `186ab03992c0f7c7c0107552fbd7574cc3a3a4b4`, and the [first review](plan-review.md). Code: the local merge of X336 `2ad10a22` and X337 `6d0e6ed6` with the prototype patch. Lines of `src/` are lines of that merge. Lines of the plan are lines of rev 2.

| severity | count |
| --- | --- |
| blocker | 0 |
| major | 4 |
| minor | 5 |
| nit | 0 |

## The 17 old findings

| finding | state | why |
| --- | --- | --- |
| 1 `targeting_curve()` | **not closed** | the route is in and the whole-sample case is right. The rule for TOC(q) misses the rows below the cut (new finding 3) |
| 2 mixed regimens | **not closed** | right for an end-of-study outcome. Survival and repeated outcomes are left out (new finding 1). The rejected part holds only for levels with enough rows (new finding 2) |
| 3 natural incremental block | closed | 2.2 and T11, with the right mutation |
| 4 strata of `AdaptiveIPTW` | closed | line 8 and T10 |
| 5 label rule | closed | see "The rejected parts" |
| 6 parametric g-formula | closed | line 14 and T14. The followers' case is a stated limit |
| 7 registered studies | closed | the claim is open and the list comes first. The start list has gaps (new finding 7) |
| 8 custom target | closed | with the guard removed, a cost and a yes/no outcome give the same statuses for `ate`, `ey0`, `ey1`, `att`, `atc`, `ey_obs` and `par`. `ey_obs` stays shown |
| 9 operations | closed | one line and one test per operation |
| 10 mutation of T1 | closed | moved to T3 |
| 11 T18 | closed | one case and one mutation per consumer |
| 12 bootstrap | closed | the sentence is right now, and T9 pins it |
| 13 `submodel_alpha` | closed | section 1 and T11 |
| 14 rounding | closed for a point fit | the tolerance is right in kind. Its scale needs two words more (new finding 5) |
| 15 docs | closed | all places are listed |
| 16 scope list | **not closed** | `BlipProjection` is right. The claim on `LTMLE(msm=)` is false beyond two regimens (new finding 4) |
| 17 line number | closed | |

### The rejected parts

- **Finding 2: use the supplement per level in place of withholding. Accepted in part.** The shipped code does read the rows of each cell, and hazard fits do build cells per level. So the construction carries over when a level has enough rows. The probe had about 270 rows in the constant level. It does not carry over to a level of a few rows (new finding 2).
- **Finding 5: do not keep the reads on the result. Accepted.** The per-column split needs only `names` and `score`, which are stored for the arm-mean group in sample and with fold targeting. A group with one column for several estimates errs toward `experimental`. In my fits (a yes/no outcome and a cost, arm means, `att`, fold targeting, weighted targeting, `DRTMLE` on the cost) every group row passed. The only failing row was `ey0`, `influence curve`, on the yes/no outcome. So `ey1` keeps its label.

## New findings

### Major

#### 1. Survival and repeated outcomes are left out, with 0 coverage

Line 12 (plan line 139) reads "the last node of an end-of-study fit". A longitudinal fit also takes `outcome=["Y1", "Y2"]` (a survival curve) and `outcome=Repeated([...])` (a mean at each time). Section 1 does not name them as out of scope. Each horizon has its own last node with the observed outcome or event as its target (`sequential.py`, `seed_carried` and `_pseudo_outcome`), so 2.1 applies there without change. A static regimen of a repeated cost is the plain case of this row.

`rep.py`, n = 600, horizon 1, only draws with a constant group:

```
repeated cost, LTMLE, never against always: 35 draws
  ey_regimen[never @ t=1]             shown 35  covered 0
  ate_regimen[always vs never @ t=1]  shown 35  covered 0
survival, IPSI, no event in the untreated at node 1: 23 draws
  risk_regimen[down @ t=1]            shown 23  covered 15
```

T14 and T14a fit end-of-study outcomes only, so they pass with this defect present.

**Fix.** In 2.2a and lines 12, 13 and 15 say: "the last node of each reported horizon, for an end-of-study, a repeated and a survival or competing-risk outcome". On a survival fit read the observed event at that node among the rows at risk. The hazard fits already do it (`hazard.py:959`). The survival branch of the IPW and g-computation baselines (`baselines.py:657-669`) takes the same rule by level. Say that an earlier node of a survival fit whose level has no event stays a limit, as for a static regimen today. Add to T14 a repeated cost under static regimens, and to T14a a survival and a repeated outcome under `IPSI` and a known stochastic regimen. The mutation is "end-of-study only". Add the `repeated` and `survival` studies to section 5.

#### 2. The supplement per level does not work for a level of a few rows

2.2a (plan line 81) says that `s_m^2 = h(1 - h)` at the binomial bound bounds the missing variance, and line 15 says that `boundary_loadings` needs no change. At few units this is not a bound: `h(1 - h)` falls again once `h` passes .5 (`node_variance.py:69`, `sequential.py:5244`).

```
m   h_U    h(1-h)   largest variance over h <= h_U
1   .975   .024     .25
2   .842   .133     .25
3   .708   .207     .25
6   .459   .248     .248
```

A whole regimen with one to five followers is rare. A level of a mixed regimen with that few rows is not, and with one row it is always constant. The clever covariate can also be cut at its bound there, so its size no longer matches the weight of the level in the estimate.

`small.py`: one node, n = 300, yes/no outcome, a known stochastic regimen that treats half, `m` treated rows, risks .5 and .1, draws with a constant treated level. The cell is patched in as in `mixed.py`.

| m | draws | covered without the cell | covered with it | with the variance held at .25 when h > .5 |
| --- | --- | --- | --- | --- |
| 1 | 60 of 60 | 0 | 0 | 32 |
| 2 | 35 | 0 | 18 | 18 |
| 3 | 19 | 0 | 11 | 15 |

Every interval is shown. So holding the variance at .25 is not enough. T14a checks the code against the same formula, so it passes.

**Fix.** When a constant level has so few units that its bound exceeds .5 (five or fewer at 95%), give the estimate `constant_node_plugin`. Use the supplement only above that. State the reason in 2.2a, drop "`boundary_loadings` needs no change" or say that the choice is made before it, and correct the row of 2.3. Run the probe of `mixed.py` with a level of 6 to 30 rows and a known stochastic regimen before the threshold is final, and raise it if coverage on the constant draws is poor. T14a: a level of one row and of five is withheld, and a level of six is supplemented. The mutation is "no floor".

#### 3. TOC(q) also reads the rows below the cut

2.2 (plan line 71) checks "the top fraction for a gain or TOC at q". But TOC(q) is the top mean minus the overall mean, which is (1 - q) times the top mean minus the bottom mean. It reads the rows below the cut as much as those above. With five groups, TOC(.8) is .2 times the difference between the top 80% and group 5. The plan withholds group 5 and shows TOC(.8).

`toc.py`, n = 600: arm 0 has an ordinary spread in the top 80% of the score and one value in the bottom 20%, with a rare large cost that these draws missed. 36 draws.

| row | truth | mean estimate | mean SE | coverage | label | plan |
| --- | --- | --- | --- | --- | --- | --- |
| group effect 5 | 0 | 9.95 | .42 | .000 | `supported` | withheld |
| TOC(.8) | .6 | -1.39 | .09 | .000 | `supported` 36 of 36 | **shown** |
| gain(.8) | 2.4 | 2.40 | .16 | 1.000 | `supported` | shown, right |

T20 tests "the same for a top fraction", so it passes.

**Fix.** TOC(q) is withheld when an arm is constant above the cut or below it. A gain at q reads the top only. A difference of two scores follows its sides. One withheld TOC row also removes the band of that score at every fraction, as the few-rows guard does today (`band_withheld` in `targeting_curves.py`, `score_rows`). Say so. Say too that AUTOC, Qini and the gain at 1 read the whole sample only, which is the limit that F41 records for a marginal mean. T20 gets an arm that is constant below the cut only, with "check the top only" as the mutation.

#### 4. `LTMLE(msm=)` with one constant regimen is not already withheld

Section 1 (plan line 42) lists it under "Already withheld or refused, checked", and section 7 of the probes says that the route is closed. The check used two regimens and two coefficients. There one regimen alone sets a direction. With more regimens than coefficients nothing withholds.

`msm.py`, n = 1,500, two nodes, linear duration model that is true, "never" constant at 100 (its true mean is 102):

```
2 regimens (always, never):              19 draws  shown 0
4 regimens (always, never, early, late): 20 draws  influence_curve
  intercept  shown 20  covered 0   mean 100.51, truth 102
  duration   shown 20  covered 0   mean 2.49,   truth 1.5
```

[X343's scope](../../archive/closed/2026-12-29-X343.md) describes a small group inside a two-regimen model. It does not name this case, and it can read this plan as saying that the case is closed. A point `msm` with a constant arm is withheld under this plan, so the two families would differ.

**Fix.** Remove the claim. Withhold every coefficient that reads a constant regimen here: at the last node of a horizon, a cell of the working model whose followers with positive weight hold one outcome value counts as a constant cell, and a coefficient whose projection row is nonzero on it takes the status. This is the rule that `_modifier_cells` applies to a point `msm`. Keep only the smaller group inside a regimen for X343. Add the four-regimen fit to T14, with "read only the few-deciding-units check" as the mutation. Correct section 7 of `probes/results.md`.

### Minor

5. **The tolerance depends on the scale it is read on.** 2.2 (plan line 58) takes the largest `|Y|` "over those rows", and line 4 sends every route through one helper. Longitudinal steps hold the outcome mapped to 0 to 1. `scale.py`: two values that are equal at 100.3 differ by 213 machine precisions after `q_bounds=(100, 1000)`, so the helper misses them. A change score that is truly 0 has the same problem: 5.6e-17 beside 0 fails, because the largest value of the arm is itself rounding. **Fix.** Every caller passes the outcome in its own units, never a scaled step. The scale is the largest `|Y|` over all scored rows of the fit. T2 gets a longitudinal case with a nonzero lower bound, and a change score.

6. **The label of line 15 is per fit, and 2.2a says per estimate.** Line 15 (plan line 142) lowers "the label of a fit". `with_floor_condition` (`_support.py:5125`) changes the classification of the whole fit, so a static regimen beside a mixed one would lose its label, against T14a. A hazard fit already has cells per level, and the text does not say whether its label changes. **Fix.** Lower only the estimates whose supplement holds such a cell, and the contrasts that read them. Say whether the hazard fits are included. T14a fits a static and a mixed regimen together.

7. **The start list of section 5 has gaps.** It lacks static regimens of a non-binary longitudinal outcome (line 12), the baselines (`sequential_baselines`, line 13), `parametric_gformula_study` (line 14) and `assess_score` (`score_assessment`, line 11). Finding 1 adds the survival and repeated families, and finding 4 adds `ltmle_msm` and `lmtp_ltmle_msm`. A count of widened draws also does not show whether a two-sided gate moves: the shipped supplement study has two rows red on the ratio of the standard error for that reason. **Fix.** Add the families. For a study with widened draws, compute the change of its gated ratio from the added variance, or refit the widened draws alone.

8. **"Top fraction" and "group" have no definition when a cut falls inside a tied block.** The curve then takes a share of the block (`block_weights`). **Fix.** The rows of a quantity are the rows of the blocks with a nonzero weight in it, and for TOC the blocks above the cut and those below, each counting the tied block. Add a tied score to T20.

9. **A mixed regimen whose levels are all constant at the same value.** Today it has one pooled cell. The new text gives one cell per level, which changes the number. The two must not be added. **Fix.** Say "in place of the pooled cell" in 2.2a and line 15, and test the two-level case in T14a.

## New text tested with no finding

| text | result |
| --- | --- |
| the row for each kind of score row in 2.4 | the rows that `score_check()` builds match the table, `(mechanism)`, `(reduced)` and the corrections `(D*_g)[a]`, `(D*_Q)[a]` included |
| half-samples keep the scores fixed | holds (`half_sample_draws`) |
| no boundary count for the 0 or 1 of two levels at one node | the loadings add over rows that do not overlap |
| the few-rows guard as a model for the new reason | a withheld row loses its standard error, interval and p-value in `_TargetingRows.add` |
| the binary law of `targeting-curves` | n is 2,000 and no risk is near 0 or 1, so a constant arm in a group has negligible probability |

Scripts ran with `OMP_NUM_THREADS=1` on the local merge. They patch at run time and are in [probes/review2/](probes/review2/). The coverage counts read only draws with a constant group, so they are conditional.

## Remediation, plan rev 3

Every finding is adopted.

| finding | answer | section of the plan |
| --- | --- | --- |
| 1 | adopted: each reported horizon, for all four kinds of outcome, the survival branch of the baselines included. The earlier-node limit is stated | 1, 2.2a, 3 (lines 12, 13, 15), T14, T14a |
| 2 | adopted: a cell whose bound exceeds 1/2 takes the status. The probe with 6, 10, 20 and 30 units covered 346 of 346 constant draws with the cell and 12 without it, so the threshold stays at the point where the bound stops being one. The rule also reads a static regimen's last node, and section 5 counts that | 2.2a, 2.3, 3 (line 15), T14b |
| 3 | adopted, with the band, and the limit for AUTOC, Qini and the gain at 1 | 2.2, 3 (line 16), T20 |
| 4 | adopted: the claim is removed and the coefficients are withheld here. X343 keeps groups smaller than a regimen's followers at one level | 1, 2.2a, 3 (line 12a), T14, [probes](probes/results.md) section 7 |
| 5 | adopted | 2.2, 3 (line 12), T2 |
| 6 | adopted: the label is set per estimate. The hazard fits keep their cells and labels | 2.2a, 3 (line 15), T14b |
| 7 | adopted | 5 |
| 8 | adopted | 2.2, T20 |
| 9 | adopted: cells per level in place of the pooled cell | 2.2a, 3 (line 15), T14b |
