**Verdict: amend then implement.**

Read: plan rev 2 at plans commit `1e10f3b7`, code at cleverly-tmle `908fdb1e`.
Counts: 0 blockers, 3 majors, 4 minors, 1 nit.

The parameter status repairs the blocker of review 1, and the thin gates are safe. The three majors are each a change of a few
lines in the plan: which `D` a derived contrast reads, what the support row licenses, and the size of `dense40`.

`S`, `I` and `C` are the plan's abbreviations. `R` is `src/cleverly/inference/results.py`.

## The findings of review 1

| finding | fixed | evidence |
| --- | --- | --- |
| 1 blocker, status | yes, with gaps in the texts (4, 5) | `reported_status` (`R:257`) and `inference_status` (`R:225`) drop a parameter status beside the fit's, and return it when every estimate has it. `with_precedent_status` (`I:4194`) withholds when any split does. `support_for` asks for `point` on a withheld status. `band_member` leaves the estimate out of the band |
| 2 major, licence | in part | the kind is added, but it covers estimates that no matching cell gates (2) |
| 3 major, switch at 40 | in part | `dense40` exists. Its modifier gate is likely to go red for a reason that is not the rule (3) |
| 4 major, dense widths | yes | six gated widths. In 7,607 `packed` fits the second blip and the contrast never read a t (smallest `K_e` 170) |
| 5 major, levels | yes in the study | level (1,1) of `spread1` is gated with its control. That cell does not match the support row (2) |
| 6 major, `contrast()` | in part | the loadings are right and enough. The `D` it is combined with is not defined (1) |
| 7 minor, infinite `d` | yes | the rule, the code table and a test name it |
| 8 minor, weak tests | yes | an independent `d` at 1e-10, and equality on one node only |
| 9 minor, learners | yes | re-derived below. `packed` departs from it by a negligible amount (8) |
| 10 minor, law | yes | mass, cluster choice and order of draws are stated |
| 11 minor, `uneven` | yes | reported cell and docs limit |
| 12 minor, `T_REFERENCE_NOTE` | yes | in the code table |
| 13 minor, docs list | yes | all pages are in section 7 |

## New findings

### 1. Major: "the fit's `D`" does not exist, so the reference of a derived contrast is undefined

Section 2 gives a derived contrast `min(D, d)` "with the fit's `D`". `D` belongs to an estimate, not to a fit.
`restamp_cluster_reference` (`I:900`) reads `effective_clusters` with the estimate's own curve, and `cluster_reference_df` (`C:1603`) uses the
within-cluster count `K_df` of that curve. The only fit-level value is the design-only `_reference_df` (`longitudinal/estimator.py:5633`).

Evidence: one unpatched fit of the study's outcome law with balanced A2 and `u` SD 1, on 110 clusters (10 of 60 rows, 100 of 14), through `nf.fit`,
`numpy.random.default_rng(5)`. The script printed the design-only value, each `reference_df`, and `contrast(p[1] - p[0])` of the two levels:

| quantity | df |
| --- | --- |
| design-only `_reference_df` | normal |
| levels (1,1) and (0,0) | 30.3, 27.6 |
| `ate_regimen[a vs n]` | normal |
| today's `contrast()` of the two levels | 27.6 |

With 10 clusters of 60 and 40 of 20 the same script gives 35.7 design-only, 20.6 and 20.3 for the levels, and 35.7 for the regimen contrast.

An implementer who takes the design-only value removes a protection that works today: the mean of these two levels would go from a t with 27.6 df to the
normal. One who keeps the inputs' minimum breaks the promised equality with `ate_regimen`. The tests of section 4 do not separate the two, because no listed law
has uneven clusters and a correlated level.

*Fix.* Define `D` for a derived contrast as `ClusterReference.reference_df` read with the derived curve, the call every reported estimate makes. So the callback needs
the derived curve as well as the slopes. Test `contrast(level a - level n)` against `ate_regimen`, and the mean of two levels against a t below 40 df, on the
110-cluster design. Name how a split finds its record: `median_derived` (`R:1136`) passes the callback only the split's estimates, and `as_reported` may have replaced them.

### 2. Major: the row would license a t for estimates that no matching cell gates

`support_for` (`_support.py`, from line 3796) checks the kind for the whole row. Its one restriction by estimate, `wald_estimands`, applies to kind `wald` only, and `_estimates`
passes no estimand. So `wald_t` on `G42.clustered` makes every thin estimate `supported`: blips, levels, regimen contrasts and the reference mean.

The cells that match the row are `spread0` and `packed`. They gate the first blip and the modifier. In `packed` the regimen contrast and both levels have `K_e` of about 150
or more. The only gated thin level and thin contrast are in `spread1`, which has 150 uneven clusters. The row needs 200 (`CLUSTER_COUNTS`) and an
imbalance of 1.00 (`CLUSTER_LIMITS`), so `spread1` cannot be its evidence. A thin level is also the one estimate whose own term is not leverage-corrected, and the plan gives it a red reading of its own.

The range of `K_e` has the same gap. The rule shows a t from `K_e` = 3. The gated cells sit near 3.9 and 6.3. Three clusters rest on an unregistered pilot.

*Fix.* Give `spread1` equal clusters that match the row (250 of 8), or add that mirror cell. `dense` still covers uneven clusters. Cite the cell on the row. State in the row's limits
that `K_e` below about 3.8 is not measured. If uneven thin clusters must stay gated too, add the equal cell and keep `spread1`.

### 3. Major: `dense40` is likely to go red for a reason that is not the rule, and the size claim is wrong

The modifier of `dense40` has `K_e` just under 40, which rounds to 40, so it keeps today's normal reference. A t with 39 df read against the normal covers 0.943 at best.

`pilot_laws.py dense40 100000 <seed> <out>` at seeds 9001 to 9003, with the matrix df switched off for speed, stopped at 290 seconds each. 8,837 fits:

| estimate | today | the rule | share on a t | median `K_e` |
| --- | --- | --- | --- | --- |
| first | 0.9429 | 0.9494 | 0.935 | 39.27 |
| second | 0.9424 | 0.9507 | 1.000 | 38.31 |
| modifier | 0.9405 | 0.9405 | 0.000 | 39.99 |
| contrast | 0.9440 | 0.9500 | 0.940 | 39.27 |

The Monte Carlo SE is 0.0023. Pooled with the plan's pilot (0.938 on 2,704) the modifier covers 0.940.
The exact binomial pass probability of the dense gate, from Clopper-Pearson 99% limits inside [0.935, 0.965]:

| true coverage | 0.938 | 0.940 | 0.941 | 0.942 | 0.943 |
| --- | --- | --- | --- | --- | --- |
| 20,000 fits | 0.194 | 0.624 | 0.820 | 0.936 | 0.984 |
| 60,000 fits | 0.662 | 0.993 | 0.9998 | 1.0000 | 1.0000 |

So at 20,000 fits the gate fails about three times in eight. "At the pilot's coverages they sum to less than 0.001" is false: the pilot's own 0.938 misses with probability 0.81.
The other claim holds: at 0.945 everywhere the misses sum to 0.029.

*Fix.* Give `dense40` 60,000 kept fits now (40,000 more, about 1.3 CPU-hours). Or gate the three estimates that read the switch and report the modifier,
whose interval this row does not change. Correct the sentence. Say in the red reading that the modifier reads the normal reference there.

### 4. Minor: the new status record is underspecified

`test_inference_status_registry.py` pins more than the plan names. Every record needs a `reopened_by` item with a heading in `docs/roadmap.md`, or a place in the owner's `NO_REOPEN_ROUTE`.
The reason must name that item. The literal `PRECEDENCE` tuple, the row order of the status table in `inference.md`, and a distinct `diagnostic_noun` must agree. The plan gives no item and no position, and says
the test "reads the status".

*Fix.* Use F28, "Finite-sample limits of clustered intervals", which already holds the case below three clusters. Place the record after `no_cluster_variance_plugin`. List the
`PRECEDENCE` edit. Add a line to F28 in the roadmap.

### 5. Minor: two fit warnings would be false on a mixed fit

- `_warn_statuses` (`S:4079`) prints "this StructuralNestedMean fit takes the '...' status" for each withheld status among the estimates. On a mixed fit that is not the fit's status. The code table does not list it.
- `_warn_thin_cell` gets `corrected` from the fit status. On a mixed fit it says that the intervals there carry a correction, and the plan adds that they read a t. The estimates may be withheld.

*Fix.* Name the estimates for a parameter status, as `_warn_parameter_statuses` (`longitudinal/estimator.py`) does. Let the thin-cell sentence depend on whether the affected estimates show an interval. Test both texts.

### 6. Minor: the line at three clusters is decided by rounding

Three equal deciding clusters have `K_e` = 3 exactly and are shown. In floating point, 326 of 1,000 rescalings of three equal shares gave `d + 1 < 3`. The library guards its own count with
`_integral` (`C:1201`).

*Fix.* Return `d` through `_integral`, and test three equal shares at several scales.

### 7. Minor: the row's cluster limits are recomputed from its cells

`tests/unit/test_cluster_limits.py` compares `CLUSTER_LIMITS` and `CLUSTER_COUNTS` with `_g42_clustered` (`tests/studies/evidence/cluster_limits.py:693`), which reads the `s2c` draws only. With new licensing
cells and no edit there, the test passes without reading them.

*Fix.* Add the cells' draws to `_g42_clustered`. List it in section 3.

### 8. Nit: "A2 depends on A1 alone" is not exact in `packed`

A cluster takes a count only if it holds that many A1 = 1 rows, which favours clusters with more W = 1. Over 20,000 draws of the design P(A2 = 0 | A1 = 1, W) is
0.0106 at W = 0 and 0.0097 at W = 1. The outcome learner stays correct up to about 0.001, and the truths are structural, so they stay exact. *Fix.* Say so in one clause.

## Checks with no finding

- **Parameter status paths.** `inference_status`, both summary levels, the frame, repeats and the narrowed `check_model()`. The check reads the first-order curves and its own Hotelling law, so a withheld blip does not affect it.
- **`contrast()` apart from `D`.** SNMM estimates are on the level or difference scale, so the slopes on the reported scale are the right gradient. A ratio or a transform multiplies it by a constant, which leaves `d` unchanged, and
  `transform_estimate` keeps the df. Withheld inputs stay withheld. Loadings and own terms are linear, so one record per split is enough for any combination.
- **Other routes to a derived estimate.** `contrast()` is the only one on a structural result: `ratio`, `linear_functional` and the plan contrasts have no structural caller. Bands refuse a t reference, `covariance()` gives no reference, and refuters refit.
- **The matcher.** With at least 200 equal, unweighted clusters both fit-wide counts equal the number of clusters, so there the kind can only mean a deciding-cluster t. An uneven or weighted fit does not match.
  Derived estimates stay `experimental`, because the row licenses no `derived` kind.
- **Truths.** The first blip is 1 + 0.8 x 0.5 = 1.4. The contrast is 1.4 + 0.4 + 0.6 = 2.4. The level (0,0) is 0.5 + 0.8 x 0.25 = 0.7, and (1,1) is 3.1.
- **Learners.** At node 1 the history is the binary W, so the outcome mean and the means of A1, A2 and A1 x A2 are saturated. At node 2 the logit of A2 is linear in A1, and the outcome mean is linear in W, A1 and L2, because E[A2 | A1] is a function of a binary A1.
- **`packed`.** 7,607 fits at the same seeds: coverage 0.961 and 0.958 against 0.852 and 0.855 today, SE ratio 0.975 and 0.973 (bootstrap SE 0.009). Pooled with the plan's pilot the ratio is about 0.97, clear of 0.93. The smallest `K_e` is 3.85, so none is withheld.
- **Thin gate sizes.** 0.705, 0.996 and 0.99999 at 60,000 are right. The 270,000 fits and the counts of seven thin and eight dense gates add up.
- **Tests.** Apart from findings 1, 5 and 6, each listed test fails when its component is wrong.
- **Rev 1 text.** None is left.
- Not checked: the memory constants, the `few`, `mid`, `weighted` and `skewed` cells, and the prototype coverages of `spread0` and `spread1`.

## Remediation, plan rev 3

| finding | response | section |
| --- | --- | --- |
| 1 major | adopted: `D` is read with the derived curve, tested on the 110-cluster design. `median_derived` passes the split's index | 2, 3, 4 |
| 2 major | adopted: `spread1` now has 250 equal clusters of 8. A new gated cell `sizes` keeps thin estimates on uneven clusters. The row states the `K_e` limit | 3, 5 |
| 3 major | adopted: `dense40` has 60,000 fits, and the size claim is corrected | 5 |
| 4 minor | adopted | 3, 7 |
| 5 minor | adopted | 3, 4 |
| 6 minor | adopted | 3, 4 |
| 7 minor | adopted | 3 |
| 8 nit | adopted | 5 |
