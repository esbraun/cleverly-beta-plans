**Verdict: amend then implement.**

Read: plan rev 1 at plans commit `48974201`, code at cleverly-tmle `908fdb1e`.
Counts: 1 blocker, 5 majors, 7 minors, 0 nits.

The df itself holds up. On prototypes of the plan's own laws it covers 0.950 to 0.959 on every thin estimate that
today's reference covers at 0.85 to 0.90. The findings are about what the rule breaks around it, and about what the study leaves ungated.

## How the numbers were made

A prototype wraps `StructuralNestedMean._estimates` with section 2's rule and draws section 5's laws. The thin rows
are chosen among the A1 = 1 rows. The sizes are single-seed runs, with a coverage Monte Carlo SE of 0.003 (`packed`) to 0.007.
The commands were `sim.py <law> <seconds> <seed>` then `read.py`, in a scratch folder that is now deleted.
Coverage uses the plan's rule on kept estimates.

| law, fits | estimate | today | moment df, floor 5 | plan | RMS SE / SD | median `K_e` |
| --- | --- | --- | --- | --- | --- | --- |
| `spread0`, 2,729 | first, modifier | .901, .898 | .942, .941 | .951, .952 | .992, .991 | 6.23, 6.38 |
| `spread1`, 2,519 | modifier, contrast | .894, .895 | .936, .938 | .952, .952 | .990, .987 | 6.37, 6.23 |
| `spread1` | level (1,1), ungated | .898 | .943 | .957 | .994 | 6.10 |
| `packed`, 5,847 | first, modifier | .853, .856 | .908, .910 | .959, .958 | .979, .978 | 3.87, 4.05 |
| `few`, 1,292 | first, modifier | .927, .923 | .944, .940 | .957, .951 | .987, .981 | 8.98, 9.40 |
| 40 clusters of 50, A2 balanced, 2,046 | second blip | .931 | .940 | .939 | .978 | 38.7 |
| 45 clusters of 45, A2 balanced, 2,058 | second blip | .944 | .950 | .944 | .989 | 43.5 |

## Verified claims

| claim | verdict |
| --- | --- |
| every cited `S`, `I`, `C`, `_inference_status`, `vocabulary`, `_support_rows` and docs line | right, except `S:3560-3580`, which is not `_warn_thin_cell`. That is at `S:4039` |
| Imbens and Kolesár at `861e276f:rows/X151/sources-1.md`, line 13 | says what the plan says |
| `B_gh`, `E v = 1`, the closed form, `K - 1` at equal shares, 1 at two clusters | right. Re-derived by hand. Against explicit matrices on 100 random share vectors (`ck.py`) the worst error is 1.2e-13 |
| loadings `IC_i = H_i' x_i`, `h = G^-T l` | right against `_solve`, `_reference_curve` and `_level_curve` |
| linear-remainder verdict | right. The audit table already has the `StructuralNestedMean` row: no nuisance is fitted on an estimated index |
| truths 1.4, 0.4, 0.6, 2.4 | right by hand: 1 + 0.8 x 0.5 = 1.4, and 1.4 + 1.0 = 2.4. Simulated bias is at most 0.05 SD, except -0.083 SD (Monte Carlo SE 0.031) for the modifier of `dense`, part of which is real (finding 9) |
| the thin-row conditioning leaves the truths unchanged | right if A2 alone is chosen given A1. The levels (0 and 2.4) are then exact too |
| pass probabilities 0.705, 0.996, 0.99999, and 0.9996 at 20,000 | right (exact binomial, `size.py`). At 0.965 the probability is 0.99999 |
| both controls fail as declared | right: today's reference on all six thin gates, the moment df on `packed` |
| a repeated fit keeps the smallest df | right. `with_precedent_status` (`I:4194`) also withholds when any split withholds |
| section 6, "unchanged" | false for `inference_status`, `summary(detail="full")`, `check_model()` and support labels. See 1 and 2 |

## Findings

### 1. Blocker: a withheld thin estimate beside dense ones breaks the result object

`no_cluster_variance_plugin` is not in `PARAMETER_STATUSES` (`_inference_status.py:2276`). `reported_status` (`results.py:257`) raises
when a report mixes fit statuses. Today every SNMM estimate of a fit shares one design count, so the mix cannot occur. The plan creates it.

Evidence, from the prototype on 100 clusters with the eight thin rows in two of them, one split, `simultaneous=False`:

- `result.inference_status` raises `ValueError: the selected estimates [...] declare different inference statuses`.
- `result.summary(detail="full")` raises the same error (`_structural_summary.py:288`). On the unpatched library both calls work.
- `check_model()` refuses the whole fit, because it loops over every estimate (`S:4673`). It does so even when the withheld ones are blips it does not test.

Section 4's withholding test would pass, since it reads only the estimates.

*Fix.* Give the thin estimate a parameter status, new or an existing one that withholds, with its own `StatusRecord` text. The current
text says "in the whole fit or in one reported stratum", which is false here. Then correct section 6, which says no status is added.
State what `check_model()` does on such a fit. Test `inference_status`, both summary levels, `assess()`, `check_model()`,
`contrast()` and `save()` on a mixed fit, with one split and with repeats.

### 2. Major: the fix turns every thin clustered estimate `experimental`, and the plan does not say so

`support_for` asks for the kind `wald_t` when `reference_df` is set (`_support.py:3858`). `G42.clustered` licenses `_LONG_WALD`, which is `point` and `wald`
(`_support_rows.py:5141`). On a `spread0` draw the prototype gives the first blip and the modifier 3.75 and 3.86 df and the label
`experimental`: "Row G42.clustered licenses no Student t interval for this estimate." Today the label is `supported`.

This contradicts the plan's answer to its second open question. The passing study would also license nothing.

*Fix.* Decide it in the plan. Recommended: add `wald_t` to the clustered row (or a sibling row) with `snmm-clustered-thin` as its evidence, and
limits that name the `K_e` the study measured. The row covers 200 or more equal clusters, so only `spread0` and `packed` match it.
`spread1` (150 uneven clusters) does not. Test the label of a thin and of a dense estimate.

### 3. Major: no cell sees the switch at 40, though the red reading says one does

The `dense` cell has 50 clusters of 24 and 100 of 8. Its median `K_e` is 104 to 113, and no fit of 1,044 read a new t. So its width ratio is
exactly 1.0000, and the declared reading "the switch at 40 fires on dense estimates" can never occur.

The switch does matter near 40. At 40 equal clusters, 67% to 100% of fits read the t on five of six estimates, they widen by 2.2% to 3.3%, and the band goes.
At 45 clusters no fit does, so the plan's "about 40 to 45" is too wide.

*Fix.* Add a dense cell of 40 equal clusters. Gate its coverage, and report its width, its t share and its lost bands. Correct the range in section 1.

### 4. Major: the acceptance criterion on dense estimates "of the same fit" has no gate

The scope asks that dense estimates of the same fit do not widen. The width gate reads only `dense`, a cell with no thin row. In the prototype the dense
estimates of `spread0`, `spread1` and `packed` had width ratio 1.0000, so the gate costs nothing.

*Fix.* Gate the width of the dense estimates in the three thin cells: second blip and contrast in `spread0` and `packed`, first and second blip in `spread1`.

### 5. Major: the rule ships for levels, and no level is gated

Section 1 ships the df for the reference mean and the levels. Their own term is neither leverage-corrected nor exact in the working model, and the study gates only
blips and contrasts. The level (1,1) of `spread1` is thin (`K_e` 6.10) and covered 0.898 today and 0.957 under the rule. Its truth is exactly 2.4 under this law.

*Fix.* Gate the level (1,1) in `spread1`, with the fit-wide control. Recompute the joint pass probability with the added gates.

### 6. Major: `contrast()` can repeat the defect this row fixes

`minimum_reference_df` reads the inputs' df. The difference of two levels cancels their dense own noise and leaves the thin noise. On `spread1` with the
coefficient of W raised from 1 to 20, `contrast(level(1,1) - level(0,0))` has the same value and standard error as `ate_regimen[a vs n]`. It reads about 20 df where the
regimen contrast reads 5.2. Over 1,914 fits it covered 0.906 against 0.951 (`der2.py`).

The plan calls the case "every input is dense". It needs only inputs that are less thin than the combination. Differencing two
regimens, neither of them the reference, is an ordinary use and reaches this path.

*Fix.* Keep what a derived df needs. One way is to store each clustered estimate's loadings by cluster, or the per-cluster working covariance of the reported estimates, so that `contrast()`
computes its own `d` through the delta-method gradient. If that is too large, refuse or label a clustered SNMM `contrast()` whose own curve is
thinner than its inputs, and say in the docs to refit with `reference=`. A sentence in the docs alone leaves a silent short interval.

### 7. Minor: an infinite `d` takes the t branch

`deciding_clusters_df` returns `inf` for no positive share, and `rounded_clusters(inf)` is -1 (`C:1049`; `ck.py` prints it). So `inf` satisfies
"below 40", and the reference becomes `min(D, inf)`. *Fix.* Test for a finite `d` first, and add the case to the tests.

### 8. Minor: two of the listed tests are weaker than they read

- "Own term dropped (the level under a rare A2 = 1 sees it)": there `d` moves from 5.09 to 5.06. The level (1,1) of `spread0` moves from 235 to 244, and from 178 to 201 with weights. `Sigma` as the identity moves
  the first blip of `spread0` from 5.22 to 5.30, and dropping its cross terms moves it to 5.37. The modifier does not move at all. *Fix.* Compare `d` with an independent computation at a tight tolerance, on the estimate that moves most.
- "The variance equals `2 / d` times its squared mean" is exact only for one direction, equal weights and a variance with no re-centring. The plan's own medians are 5.35 against 5.30. *Fix.* Use a one-node design for the equality, and a stated tolerance elsewhere.

### 9. Minor: the learners are not correct on the declared law

A2 follows `expit(0.3 L2)` at A1 = 0 and a constant at A1 = 1, and the `GLM`s have main effects only. In the population limit (`bias.py`, 2,000,000 rows) the fitted probability is
off by up to 0.20 on `dense`, and the modifier is biased by -0.0039, or 0.04 SD. That is harmless to coverage, but guide/studies.md asks for a correctly specified gated arm.
*Fix.* Let A2 at A1 = 0 not depend on L2, or give the learners the interaction. Update the truths if the law changes.

### 10. Minor: the law is underspecified

The plan gives no mass for "binomial given six", and no rule for choosing the clusters of `packed`. *Fix.* State both. Choose A2 alone given A1, after W and its cluster part are drawn. The pilot's
row shuffle would destroy the cluster component of W.

### 11. Minor: more uneven packing makes the standard error short

With thin rows (6, 2, 2, 2, 1) and `u` SD 1, the RMS SE over the SD is 0.91 (2,672 fits). Coverage is still 0.958, because `d` is about 3. With `u` SD 0 the ratio
is 1.01. *Fix.* Report this cell and state the limit in the docs.

### 12. Minor: `T_REFERENCE_NOTE` is missing from the code table

`_inference_status.py:993` prints "K - 2 degrees of freedom, where K is the effective number of clusters" on every such fit. For a thin SNMM estimate the df is `K_e - 1` on another count. *Fix.* Add it to section 3.

### 13. Minor: the docs list is incomplete

These pages state the fit-wide rule or a single fit status, and section 7 does not name them: `docs/technical-reference/scope-and-refusals.md:154` and `:158`,
`docs/architecture-invariants.md:325-341`, the `reference_df` and status tables of `docs/technical-reference/inference.md` (from `:801`), and
`docs/user-guide/inference.md:225-240` and `:317`. The user-guide sentence section 7 means is in `docs/user-guide/longitudinal-estimators.md`, at its `snmm-near-floor` link.

## Checks with no finding

- **Theory** and the choice of estimand. The design-based count does not read a cluster's own residual.
- **Sizing.** Attempts lost were under 1% on every gated law, and none was withheld.
- **Nuisance standard.** All four points hold: no learner is added, read, tracked or certified.
- **Study time.** No choice trades statistical quality for it.
- Not checked: the memory claim for `_structural_memory.py`, the X319 probe's numbers, and the pilot's coverages beyond the comparison above.

## Row questions

| question | answer |
| --- | --- |
| (a) independence within a cluster | safe for coverage as far as probed: 0.958 to 0.959 at a residual correlation of 0.5, on (4, 2, 2, 2) and (6, 2, 2, 2, 1). The standard error can be 9% short (finding 11) |
| (b) `min(D, d)` at 20 to 39 clusters, and the switch | `min` is right: at 30 clusters the thin estimates cover 0.951 to 0.957 and the dense ones do not widen. The switch is not harmful: at 40 clusters it moves the second blip from 0.931 to 0.939. The cost is the band, whose normal reference is short there too. Measure it (finding 3) |
| (c) withholding below three | right. Two clusters give `d` = 1 at any split. The pilot's 0.953 and 0.956 at three supports showing them |
| (d) derived `contrast()` | yes, materially: 0.906 against 0.951 (finding 6) |
| (e) `d` for levels | behaves well: 0.957 on a thin level, and dense levels are unchanged. It is not gated (finding 5) |
| (f) the outcome through `Sigma` | not materially. Replacing `Sigma` by the identity moves a thin `d` by at most about 0.1 |

## Open questions of the plan

| question | answer |
| --- | --- |
| Is `K_e < 3` too strict? | no, keep it. Change the status that carries it (finding 1) |
| Should 3 to 5 deciding clusters be experimental? | not if `packed` passes, but the code labels them so today, and the plan must license the t (finding 2) |

## Remediation, plan rev 2

| finding | response | section |
| --- | --- | --- |
| 1 blocker | adopted: a new withheld parameter status, a narrowed `check_model()` refusal, and tests on a mixed fit | 1, 2, 3, 4, 6 |
| 2 major | adopted: `G42.clustered` licenses `wald_t` on the evidence of the gated cells its key matches | 1, 3, 4 |
| 3 major | adopted: `dense40` gates coverage and reports width, t share and lost bands. Range corrected to 40 equal clusters | 1, 5 |
| 4 major | adopted: dense widths of the three thin cells are gated | 5 |
| 5 major | adopted: level (1,1) of `spread1` is gated, with its control | 5 |
| 6 major | adopted, in the full form: `contrast()` computes its own `d` from stored loadings | 1, 2, 3, 4 |
| 7 minor | adopted | 2, 3, 4 |
| 8 minor | adopted: the mutations are judged against an independent `d`. The equality uses a one-node design | 4 |
| 9 minor | adopted: the law changed so that the main-effects learners are correct. Truths re-derived and simulated | 5 |
| 10 minor | adopted | 5 |
| 11 minor | adopted: cell `uneven`, reported, and a docs limit | 5, 7 |
| 12 minor | adopted | 3 |
| 13 minor | adopted | 7 |
