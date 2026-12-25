# X345 plan review 3

**Verdict: amend then implement.** Rev 3 closes the 9 findings. One of the fixes goes too far: the floor on the supplement also reaches static regimens. There it removes intervals that a registered study shows to cover, and turns that study's gate red. The amendment is small. No blocker.

Read: plans commit `edfa1fdf20f101294f61bd27c9d9de3da9220b28` (rev 3), its diff from `ee37e5c187003bdc52ece792ecda65692d788e7e`, and the [second review](plan-review-2.md) with its remediation table. Code: the local merge of X336 `2ad10a22` and X337 `6d0e6ed6` with the prototype patch. Lines of `src/` are lines of that merge. Lines of the plan are lines of rev 3.

| severity | count |
| --- | --- |
| blocker | 0 |
| major | 1 |
| minor | 6 |
| nit | 0 |

## The 9 old findings

| finding | state | why |
| --- | --- | --- |
| 1 survival and repeated outcomes | closed | 2.2a, lines 12, 13 and 15, T14 and T14a name each kind of outcome, with "end-of-study only" as the mutation |
| 2 levels of a few rows | closed for a mixed regimen | one to five units take the status. The same sentence also covers static regimens, which the finding did not ask for (new finding 1) |
| 3 TOC(q) reads both sides | closed | the algebra is right. The table needs `q < 1` (new finding 3) |
| 4 `LTMLE(msm=)` | closed | the claim is gone, and line 12a withholds. The hazard form is not settled (new finding 2) |
| 5 scale of the tolerance | closed | own units, and the scale of the whole fit. One mutation of T2 can survive (new finding 4) |
| 6 label per estimate | closed | set per estimate, as the sparse-arm label is |
| 7 study list | closed | all named families are in, with the gated ratio. `hazard_msm` is missing (new finding 2) |
| 8 tied block | closed | a divided block counts on both sides, as `_shares` weighs it, and T20 has the case |
| 9 pooled cell | closed | "in place of the pooled cell and never beside it", with a mutation in T14b |

## New findings

### Major

#### 1. The floor removes good intervals of static regimens and turns a registered gate red

2.2a (plan line 97) ends with: "The rule also covers a static regimen with so few followers at that node." This changes shipped behaviour that `boundary-node-ltmle` measures. That study counts a withheld interval as a miss (`tests/studies/boundary_node_ltmle.py:403-412`), and gates the coverage of draws with a flagged last node: the exact lower end must reach .90.

`bn3.py` draws the committed seeds of `interior_n100`, regimen "always", again. The flag of node 4 agrees with the committed row in 3,983 of 3,983 draws. The median cell holds 5 units.

| units in the cell | draws | covered by the shipped interval |
| --- | --- | --- |
| 1 | 78 | .897 |
| 2 | 196 | .985 |
| 3 | 352 | .997 |
| 4 | 478 | .998 |
| 5 | 466 | 1.000 |
| 1 to 5 | 1,570 of 2,749 flagged | 1,557 of 1,570 |

`bn2.py` counts what the floor would do to the gated rows:

| gated row of `interior_n100` | flagged draws covered, now | with the floor | all draws covered, now | with the floor |
| --- | --- | --- | --- | --- |
| `always` | .995 | .429 | .923 | .533 |
| `contrast` | .992 | .429 | .951 | .563 |

So both rows fail their gate. Section 5 would find this and stop the row under question 4 of section 2a, although the new intervals of the row are not at fault. The argument on `h(1 - h)` is right, but it only says that the bound is not proved at so few units. The failing probe has a true risk of .5 in the small level and gives that level half the weight. It fitted a stochastic regimen, not a static one.

**Fix.** Apply the floor only to a cell that is one of several levels of a mixed regimen, on an iterated-mean fit. When the rows of the last node hold one level, and at every earlier node, keep the shipped supplement and its numbers.

- 2.2a: replace the last sentence of the paragraph with: "The floor applies only where the last node mixes levels. A cell that is the whole node keeps the shipped supplement, which `boundary-node-ltmle` measures down to one unit. At a larger hazard five units or fewer give no proved bound there either. That is a limit of the shipped supplement, which this row does not change."
- Line 15: "the choice is made only for a node with more than one level".
- T14b: add a static regimen with three followers, all 0, whose interval, label and node record stay bit for bit. The mutation is "the floor on every cell".
- Section 5 (plan line 235): drop "any regimen with five or fewer units at a last node".

### Minor

2. **Hazard fits are not settled, and one claim is false for them.** 2.2a (plan line 94) says that a whole regimen at 0 or 1 in a working model "is refused already". That holds for the iterated-mean recursion (`longitudinal/msm.py:712`). With `survival_model="hazard"` the fit runs and shows every coefficient (`hmsm.py`). Read as written, "each reported horizon" would then withhold every coefficient of such a curve model when one regimen has no event at one node. Those intervals cover today: `hmsm2.py`, n = 600, four horizons, an empty node 2 under "never" gives 89, 88 and 91 of 93 draws for the three coefficients at a hazard of .004, and 20 of 20 at .01. A hazard fit also has no steps (`hazard.py:5207`), so line 12a has no last-node target to read. The last sentences of 2.2a keep its cells and labels but do not mention the status. **Fix.** Say in 2.2a and line 12a: "This rule and the floor read the iterated-mean recursion only. A `survival_model="hazard"` fit, with or without `msm=`, keeps its cells, status and label." Limit "refused already" to the recursion. Name the hazard working model as a limit in section 1, add `hazard_msm` to section 5 with an expected count of 0 changes, and add one hazard `msm` case to T14 that stays bit for bit.

3. **TOC(1) would remove every band.** 2.2 says that an arm with no row in a set counts as constant, and that one withheld TOC removes the band. The grid always ends at 1 (`targeting_curves.py:1149`, `check_grid`), where no row lies below the cut. Read as written, every curve loses its band. **Fix.** Write "TOC at `q < 1`" in the table and add: "TOC(1) is 0 by definition, keeps its own reason, and does not count for the band." T20 asserts that a fit with no constant set keeps its band.

4. **The mutation "read the scaled step" of T2 can survive.** The scale is now the largest `|Y|` of the whole fit, so on the 0 to 1 scale it is no longer small. `tol.py`: two values equal at 100.3 with `q_bounds=(100, 1000)` differ by 1.6e-17 after scaling. The scaled tolerance is 9.9e-18 when the largest outcome of the fit is 105, but 2.0e-17 at 110 and more above that. So the mutated helper still flags the level unless every outcome is small. **Fix.** In T2, say that every outcome of that fit lies between 100 and 105, and assert in the test that the scaled gap exceeds the scaled tolerance.

5. **The closed form of T14b is wrong for clusters.** The test names one formula, the sum over rows of `s_m^2 C_i^2 / n^2`, for both cases. With clusters the code adds within a cluster before it squares (`node_variance.py`, `NodeLoadings.bound`, and `sequential.py`, `boundary_loadings`). **Fix.** Clustered: the sum over clusters `u` of `(sum over cells and rows of u of s_m |C_i|)^2 / n^2`. Use at least two flagged rows in one cluster.

6. **The warning text is not in the plan.** `_warn_parameter_statuses` (`longitudinal/estimator.py:6858-6866`) adds to every constant-node warning: "Report horizons at which the followers of every regimen hold both outcome values, or declare a coarser grid". That is wrong advice for an end-of-study cost, and for a level of five units. A fit in reach has no out-of-reach key, so the floor would withhold with no reason given. Line 17 lists only `_inference_status.py`. **Fix.** Add this function to line 17. The advice about the grid stays for a survival fit. A cost names the regimen and level that hold one value, and the floor names the level, its units and the bound. T14 and T14b read the warning.

7. **Section 1 and section 5 do not say what the floor takes away.** Section 1 (plan line 32) says that an `LTMLE` of a yes/no outcome under a mixed regimen keeps its interval and gets a wider one. Section 5 says that the supplement per level "only widens". Both are false for a level of one to five units, where the interval disappears. Some of these intervals are good: `rare.py`, n = 600, a known stochastic regimen that treats 1% where .5% are treated, one to five treated rows with one outcome value, gives 97 of 104 covered today. **Fix.** In section 1 write: "wider when the constant level has six units or more, withheld below that". Add there that a rare level of little weight also withholds, because the rule reads the count and not the weight. In section 5 write "widens or withholds", and count both for the mixed families.

## New text tested with no finding

| text | result |
| --- | --- |
| threshold of five units at 95% | right: the bound is .522 at 5 units and .459 at 6 |
| TOC(q) is `(1 - q)` times the top mean minus the bottom mean | right, and it agrees with the block weights, a divided block included |
| the projection of a working model with four regimens | T14 has the case that the two-regimen check missed, and its mutation fails there |
| an iterated-mean survival `msm` with an empty node | refused, as the plan says |
| hazard cells of the registered study (`held_n200`, `held_zero_n200`, "always", 1,500 draws each) | no cell of five units or fewer, median 23 and 24 |
| the label per estimate | the sparse-arm label is a working model for it: it stamps names one by one |

The scripts are in [probes/review3/](probes/review3/). They run from the root of a cleverly-tmle checkout with `PYTHONPATH` at the merge and `OMP_NUM_THREADS=1`. The coverage counts of `hmsm2.py` and `rare.py` read only draws with a constant cell, so they are conditional.

## Remediation, plan rev 4

Every finding is adopted.

| finding | section of the plan |
| --- | --- |
| 1 | the floor applies only to a level of a last node that mixes levels: 2.2a, 3 (line 15), 5, T14b with a static regimen of three followers |
| 2 | hazard fits are out, with and without a working model: 1, 2.2a, 3 (line 12a), 5, T14 |
| 3 | 2.2, T20 |
| 4 | T2 |
| 5 | T14b |
| 6 | 3 (line 18), T14, T14b |
| 7 | 1, 5 |
