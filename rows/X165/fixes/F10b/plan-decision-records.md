# X165-F10b follow-up plan: a support row for repeated SNMM fits

Rev 2, 2026-12-17

Status: for plan review. Nothing implemented. Library code read on tmle `claude/x165-few-folds`
(worktree `.../scratchpad/x165ff`): f24838c2 for the study results, and f095258506 (f24838c2 with
`main` 7bd1f3b709 merged) for the line numbers below. Line numbers move with every merge, so each
citation also names its function.

**Question.** The few-fold study (`tests/studies/snmm_few_folds.py`) passed every declared gate
(`actions.single_split = floor_5_measured`, `actions.repeated = repeats_supported`). It is a
decision-file study, so no support row may cite it, and repeated SNMM fits still read
`experimental`. Eric's F10b option-B card (2026-12-10) asked for a `G42.repeated` row covering
2 folds with at least 11 repeats. This plan compares four routes to that row:

- (a) reshape the few-fold study into a standard `StudyRecord`;
- (b) a new evidence kind, the *decision record*, that a support row may cite;
- (c) documentation only;
- (d) a standard repeated-split supplement of `structural-nested-mean`: its licensing scenarios
  refitted at 2 outer folds x 11 splits, registered as an ordinary `StudyRecord`.

**Recommendation: (c) now, then (d).** (d) is the only route that measures every estimate the
row would cover, so it is the only one that meets the coverage rule (section 1) without an
exception. It needs no new evidence kind and has a direct precedent. It costs about 6 to 9
CPU-hours (section 2.6) and 4 to 5 agent days. Do not do (a). Do not build (b) for this row. Build
(b) only when a TMLE row (the D7 two-fold audits) needs a decision study as row evidence.
F10 becomes a decision record only then (section 8).

## 0. What was verified

Reproduced from the committed few-fold files, with no refit (scratch script
`.../scratchpad/timing.py`):

- From the committed `primary/kept/<arm>.csv.gz` tables plus each law's exact `truth` from
  the declaration, the `covered` flag of all 2,419,200 kept fits recomputes with 0 mismatches.
  The `(kept, covered)` counts of all 912 cells of `cells_final.csv` match exactly. Every
  reading in `g2.json` (pairs, difference, pass) matches exactly, including the variants built by
  `variant_rows`. A single-threaded naive pass takes about 32 s and peaks at 5.2 GB RSS.
- Gated arms (`glm_k5`, `spline_k5`, `glm_k2_r11`, `spline_k2_r11`): 192/192 G1 cells pass at
  R = 7,200 kept fits per cell. Every arm floor and both reference floors read 5. G2 at n = 500
  passes for all four. Lower ends of the paired 99% interval: glm_k5 -0.00097, spline_k5
  -0.0024, glm_k2_r11 +0.0050, spline_k2_r11 +0.0222, against the margin -0.005.
- Witnesses fail as declared. `glm_k2` reads -0.0064 (low -0.0073) and `spline_k2` -0.0142. The
  draw-0 variants read -0.0070 and -0.0143. Both `indep` variants fail G1 in all 48 cells.
  `inconclusive = []`, `return_to_review = []`, `repair_credit = aggregation`: the no-spread
  variants pass G1 and G2 (lows -0.00012 and +0.0071).
- The repeated spline arm over-covers at n = 500: cell coverage 0.9575 to 0.9724, paired median
  interval width 1.05 to 1.13 times the 10-fold arm's. At n = 2,000: 0.9458 to 0.9606 and 1.01 to
  1.05. The GLM repeated arm reads 0.9378 to 0.9603, widths 1.00 to 1.05.
- **The few-fold study measured one estimate per law.** `fit_arm` reads only
  `to_frame().loc[spec.target]` (`snmm_few_folds.py:556`), and `_SLIM_READING`
  (`snmm_few_folds_run.py:95`) keeps only that row: the node-2 blip coefficient of the
  least-informed cell. Support is fit-level: `support_for` runs once per fit in `_estimates`
  (`structural.py:2476`, restamped at 2532), so a row licenses node-1 blips, `ey_reference`,
  regimen levels and contrasts as well. The key carries `regimens`/`static`
  (`_support_rows.py:6786-6788`).
- **The framework's calibration SE band would turn the few-fold references red.** The band
  `Margins.calibration_se_ratio` (0.93, 1.07) is the property rule. In the few-fold study's thin
  cells the arms it turns red are the single splits, including the 10-fold references, the
  configuration the shipped `G42` rows support. The repeated spline arm is the best inside the
  band (19/24 cells at n = 500, 13/24 at n = 2,000). Cells whose 99% bootstrap SE-ratio interval
  lies inside the band:

  | arm | inside, n = 500 | inside, n = 2,000 | wholly below 0.93, n = 500 / 2,000 |
  | --- | --- | --- | --- |
  | glm_k10 | 8/24 | 6/24 | 4 / 7 |
  | spline_k10 | 3/24 | 3/24 | 12 / 8 |
  | glm_k5 | 7/24 | 6/24 | 4 / 7 |
  | spline_k5 | 3/24 | 3/24 | 13 / 9 |

  The Wald SE ratio is anti-conservative at small Satterthwaite df, and the shipped skew-t
  interval makes up for it (`snmm_cell_floor.se_gate`). Both studies declared that the SE ratio
  gates nothing. Truth rows use the sanity band (0.80, 1.20) and the 0.90 coverage floor; under it,
  eight spline single-split cells at n = 500 have a 99% lower end below 0.80 (spline_k10 r04 6-12:
  0.385), with coverage 0.933 to 0.947. This is why (a) fails (section 9). It does not affect
  (d), whose laws are the base study's thick laws, where the 10-fold fits pass the band.
- **Keys reached.** `glm` at 2 folds x 11 splits on one draw of each few-fold law: r04,
  complement, product and balanced reach the `G42.two_nodes` key; additive reaches
  `G42.covariate_feature`; three_level reaches `("2", "3")`, which no `G42` row covers even at 10
  folds. Each reads "Nearest row: G42.two_nodes (structural-nested-mean), differing on splitting".
- **The repeated key today** is `splitting=("cross_fitted", "repeated")`, with no fold count,
  split count or n. `structural_key` reads the repeated flag from `getattr(estimator, "repeats",
  1)` (`_support.py:2745`), not from the realized draws.
- **(d) smoke and pilot** (this revision; scratch `.../scratchpad/f10b-d-smoke/`, tree exported
  from f24838c2, four cores, single-threaded BLAS, CPU seconds per fit by `time.process_time`).
  The base study's own fit (`canonical_structural_nested_mean.fit`) with `n_folds=2, repeats=11`
  patched in:

  | setup | n | 10 folds, s/fit | 2 x 11, s/fit | ratio |
  | --- | --- | --- | --- | --- |
  | S2 | 2,000 | 0.141 | 0.288 | 2.04 |
  | H | 2,000 | 0.193 | 0.445 | 2.31 |
  | P | 2,000 | 0.169 | 0.388 | 2.29 |
  | M | 2,000 | 0.166 | 0.340 | 2.05 |
  | L | 2,000 | 0.141 | 0.328 | 2.33 |
  | S2 | 500 / 8,000 | 0.082 / 0.352 | 0.161 / 0.644 | 1.96 / 1.83 |
  | H | 500 / 8,000 | 0.106 / 0.428 | 0.218 / 0.939 | 2.05 / 2.19 |

  This container is about 1.6 times slower than the base study's pilot machine (S2 at 10 folds:
  0.141 s here, 0.0872 s in `PILOT_COST`). A paired pilot of 800 draws per setup at n = 2,000
  (both arms on each draw) reads:

  | setup (labels) | 10 folds: coverage, SE/SD | 2 x 11: coverage, SE/SD | SE/SD shift, 2 x 11 minus 10 folds |
  | --- | --- | --- | --- |
  | s2 (6) | 0.941 to 0.954, 0.969 to 1.019 | 0.941 to 0.956, 0.973 to 1.023 | +0.001 to +0.011 |
  | h (9) | 0.939 to 0.959, 0.968 to 1.015 | 0.944 to 0.959, 0.971 to 1.024 | +0.003 to +0.010 |
  | p (6) | 0.941 to 0.953, 0.988 to 1.015 | 0.943 to 0.955, 0.994 to 1.021 | +0.005 to +0.012 |
  | m (4) | 0.950 to 0.965, 1.013 to 1.038 | 0.952 to 0.966, 1.017 to 1.042 | +0.004 to +0.010 |
  | l (4) | 0.949 to 0.954, 0.974 to 0.989 | 0.950 to 0.958, 0.982 to 0.994 | +0.005 to +0.009 |

  Every label's standardized bias stays within 0.12 SD in both arms. One fit of law M failed in
  each arm (a singular `GLM` matrix), as in the base study's run. At 800 draws an SE ratio has a
  standard error of about 0.025, so these are pilot figures, not readings. The CPU seconds per
  five-setup draw at 2 x 11 were 1.63 here, under the 1.79 of the timing table above.

## 1. The coverage rule, and what each route licenses

**Eric's rule: a row covers only what its licensing cells measured.** A support row licenses
every estimate of a fit, so its licensing cells must measure every estimate kind the key admits,
on that key.

What each route's licensing cells measure, for the key `G42.two_nodes` with splitting
`("cross_fitted", "repeated")`:

| estimate kind on the key | (b) few-fold decision record | (d) repeated supplement |
| --- | --- | --- |
| node-2 blip coefficient | measured, weak cell only (k_eff 5 to 20) | measured, every label of s2, h, p, m |
| node-1 blips | not measured | measured |
| `ey_reference`, regimen levels | not measured | measured |
| regimen contrasts | not measured | measured, with the root-n ladder at 500, 2,000, 8,000 (s2, h) |
| covariate-feature key (blips, reference mean) | one law (additive), one blip | the `l` setup's four labels |
| n | 500 and 2,000 | 2,000, plus 500 and 8,000 on the ladders |
| k_eff | bands [5, 10) and [10, 20) | the thick cells of the base laws |

So (b) meets the rule only through one of two further steps:

- **Per-estimand licensing.** A `SupportRow` field naming the estimates a row licenses. None
  exists. `kind_families` (`_support.py:2874`) is per kind and per fit, not per estimate. The
  row would then license only node-2 blip coefficients, so a user's levels and contrasts on the
  same fit would stay `experimental`. That is a library change to `support_for` for one row, and
  a label most users would not reach.
- **An explicit exception from Eric** licensing the whole fit by transfer. The transfer is a
  sound argument: the median rule (Chernozhukov et al. 2018, Definition 3.3 and equation 3.14,
  Theorem 3.3) holds per estimand; `median_estimates` applies it per estimand (levels and
  contrasts are per-draw medians); and the split noise it repairs is largest in the thin cell the
  study targeted. Under the rule an argument is not evidence, though, so the exception would be a
  standing departure, and the row's limits would have to state all four transfers:
  - estimates: node-1 blips, the reference mean, levels and contrasts were not measured;
  - `k_eff >= 20`: the study admitted only bands [5, 10) and [10, 20);
  - n above 2,000 (a `units >= 500` option is open-ended);
  - pooling: the cells of two laws cited under a G2 reading pooled over all six laws, including
    `three_level`, which reaches no row.

**Default: no exception.** (d) needs none. Under (d) the few-fold decision study keeps the role
it was declared for: thin-cell, paired evidence that 2 x 11 is not worse than 10 folds where the
defect is largest. The row's page and limits cite it as information. It licenses nothing.

## 2. Option (d): the repeated-split supplement of `structural-nested-mean`

### 2.1 Precedent and scope

`repeated-cross-fitted-longitudinal` (`tests/studies/longitudinal_repeated_crossfit.py`, page in
the "Cross-fitting and CV-TMLE" toctree of `method-evidence/index.md`) is a standard
`StudyRecord` that measures repeated fits of estimators whose single-split rows come from other
studies. (d) does the same for the SNMM.

(d) adds no estimator capability: `repeats` shipped in F10b. It validates a shipped path for the
row Eric's option-B card asked for. So the 2026-11-14 line on non-TMLE work does not bar it.
That line does argue for the cheapest sound route, and against building a new evidence framework
whose only consumer is the SNMM (section 9).

### 2.2 Design

New modules `tests/studies/structural_nested_mean_repeated.py` (record, primary phase, labels)
and `tests/studies/structural_nested_mean_repeated_properties.py` (property families). Slug
`structural-nested-mean-repeated`. They reuse, unchanged:

- the setups, laws, exact truths and samplers of `structural_nested_mean_laws.py` and
  `tests/discrete_law_structural.py`;
- `canonical_structural_nested_mean.fit`, `learners`, `result_rows` and the property readers.

`fit` gains a keyword `repeats: int = 1`, passed to `StructuralNestedMean`, with
`n_folds=2` given through its existing `folds`. That edit is result-neutral for the base study.
Declare it in `tests/canonical/provenance-revisions.md` and do not rewrite the base manifest's
recorded hash.

| part | content | declared R | n |
| --- | --- | --- | --- |
| primary | scenarios s2, h, p, m, l, every estimand (truth rows) | 1,600 (`PRIMARY_REPLICATES`) | 2,000 |
| `interval_calibration` | every label of s2, h, p, m (25 cells) and l (4 cells), with the two derived controls of each label from the same fits | from the sizing rule, 8,000 expected (section 2.4) | 2,000 |
| `root_n_and_efficiency`, `root_n_rate` | `ate_r11` of s2 and h | 1,000 per rung (`LADDER_REPLICATES`) | 500, 2,000, 8,000 |

Every fit is `GLM`, correct on these laws, at `n_folds=2, repeats=11`, with the base study's
learner settings, Gaussian outcome and Rademacher multiplier. It reads the shared rules: the
calibration rule (SE-ratio interval inside (0.93, 1.07), coverage interval inside (0.92, 0.98)),
`bias_equivalent` at 0.25 SD, and the shared ladder rule. No negative control, model check,
positivity report or law N: no `G42.repeated` row would cite them. The repeated rows also cover
the base rows' other setups (s3, k, c, weighted, clustered) only if those setups are added. This
plan adds none (section 4.2).

Comparator: none claimed. The EconML `DynamicDML` reference of the base study is still pending,
and it has no repeated-split mode to compare. A missing comparator blocks nothing.

Seeds: new roots, distinct from every owner in `test_study_seed_roots.py`, the base study's
20261444 family and the few-fold 2026121001 to 2026121006 included.

Support records: run with `CLEVERLY_SUPPORT_RECORD` set, as for the base study
(`structural_nested_mean_study/README.md`). `SUPPORT_KEYS` declares the repeated key with its new
options (section 3), so the key options must merge before the run.

### 2.3 Optional: a 5-fold single-split arm (m7)

The shipped `G42` rows cover single splits of 5 folds and more. Their cells are at 10 folds. The
only 5-fold measurement is the few-fold study's `action/single_split`, which no row may cite.
`n_folds` is in `OPTION_ALLOWLIST` with the reason "a study covers the target at every value"
(`_support_rows.py:9032-9046`), so the gap is real under the strict rule. Adding an
`interval_calibration` fit set at `n_folds=5` for s2, h, p, m and l closes it, and lets
`G42.two_nodes` and `G42.covariate_feature` cite cells at both 5 and 10 folds. Cost: about
1.3 CPU-hours at R = 8,000 (section 2.6). Recommended (E5).

### 2.4 Sizing and the median rule's conservatism

The base study sized its calibration R by a rule: the smallest multiple of 400 at which all
cells pass with chance at least 0.95, from each cell's pilot SE ratio shrunk toward its setup
mean (`test_structural_nested_mean_design.py`, `BUDGET_CPU_HOURS`). (d) reuses the rule on its
own pilot. The risk is the upper SE band. The median variance (equation 3.14) adds the between-
split spread to the within-split variance, so a 2 x 11 SE runs above the empirical SD. At an SE
ratio near 1.05 the 99% interval at R = 8,000 (half-width about 2.58/sqrt(2R) = 0.020) still
fits under 1.07. At 1.06 or more no reasonable R passes. The pilot in section 0 reads the ratio:
the 2 x 11 SE ratio sits 0.001 to 0.012 above the 10-fold ratio on the same draws (mean
about +0.006), and the largest is 1.042 (m, `ey_reference`), against 1.038 at 10 folds. The
base study passed law M at 10 folds at R = 8,000. So the repeated arm is expected to pass at a
similar R, with the m labels the closest to the edge. The declared pilot (2,000 draws per setup,
section 2.6) feeds the sizing rule.

If the declared pilot finds a label whose ratio is too close to 1.07, the design review chooses
before the run, not after it. Either that label is declared diagnostic (reported, licensing
nothing, and the row's limits name the estimate), or the row is narrowed to the setups that pass.
It is never decided after the result.

### 2.5 What (d) licenses

`G42.repeated` and `G42.repeated_covariate_feature` (section 4) cite (d)'s cells only:

- `structural-nested-mean-repeated:interval_calibration/<setup>_<label>__correctly_specified` for
  s2, h, p, m (and l for the covariate-feature row);
- the ladder and rate cells of s2 and h.

The few-fold decision study is cited in limits and on the page. The rows then carry the same
evidence for repeated fits that `G42.two_nodes` and `G42.covariate_feature` carry for single
splits: every estimand label of the key, at n = 2,000, with a root-n ladder. They also carry the
same open transfer as the base rows, to thin cells and to other laws on the key, and the cell
floor (`CELL_INFORMATION_FLOOR`, F10) protects that transfer in the same way.

### 2.6 Cost

From the timings in section 0 (this container; the base study's pilot machine is about 1.6 times
faster):

| part | fits | s/fit (2 x 11) | CPU-hours |
| --- | --- | --- | --- |
| pilot, 2,000 draws per setup (sizing) | 10,000 | 1.789 per five-setup draw | 1.0 |
| primary, 1,600 x 5 scenarios | 8,000 | 1.789 per five-setup draw | 0.8 |
| calibration, 8,000 x 5 setups | 40,000 | 1.789 per five-setup draw | 4.0 |
| ladders, 1,000 x 3 rungs x 2 setups | 6,000 | 1.093 (s2) + 1.602 (h) per rung triple | 0.75 |
| **subtotal** | | | **6.5** |
| optional 5-fold arm (2.3), 8,000 x 5 | 40,000 | about 0.6 per five-setup draw | 1.3 |

Allow 1.3 times for drawing, writing and support records: **about 8.5 CPU-hours, or 10 with the
5-fold arm** (2.5 to 3 hours on four cores). If the sizing rule asks for R = 16,000, the
calibration part doubles, to about 14 CPU-hours in all. For scale: the base study's budget is
11.45 CPU-hours on the faster machine, and the few-fold study used about 604 (22 pilot, 582
primary).

## 3. Support-key changes

These apply under (d) and under (b). They merge first, in PR-1, with no label change: repeated
SNMM fits read `experimental` today, and still do until a row exists.

### 3.1 New options, on repeated SNMM keys only

`structural_key` (`_support.py`) gains, only when `splitting == ("cross_fitted", "repeated")`,
four options after `covariate_features`:

| option | value on the fit | value on the row | comparison |
| --- | --- | --- | --- |
| `split_source` | `"drawn"` for splits the fit drew from seeds (its own, or `frozen_seeds`), and for a refuter's `_FitSplits` slice of such a fit; `"frozen"` for user-supplied `frozen_folds` | `"drawn"` | equality |
| `outer_folds` | the realized fold count of the drawn splits (they share it; take the minimum) | 2 | equality |
| `repeats` | the number of **distinct** splits (distinct fold-label vectors) | 11 | the fit's count is at least the row's **and odd** |
| `units` | `data.n` | 500 | the fit has at least the row's |

**Odd counts only (M1).** `median_estimates` combines influence curves differently for an even
count: it takes the mean of the two central curves (`influence.py:3959-3961`). The F10b rev 3 plan
chose 11 as "odd so one central draw", and the df of a median estimate is the central curve's df
(F10b D5). No registered repeated study uses an even count: every `repeats=` in `tests/studies`
is 3, 5 or 11. So `option_covered("repeats", fit, row)` returns `int(fit) >= int(row) and
int(fit) % 2 == 1`. An even count reads `experimental` with the sentence "The fit combines {R}
splits, an even count; the nearest row's study measured odd counts (one central split) only."
Odd counts above 11 are a range by theory: more splits only shrink the split noise that the
median rule repairs. This matches the other repeated rows, which key `repeated` with no count.
Even counts stay `experimental` until a study measures one (E3).

**Distinct splits; frozen splits stay out (M2).** `refit(frozen_folds=...)` sets `repeats =
len(folds)` (`_refit_settings`, `structural.py:2205` at f095258506) and accepts any folds, so 11
identical 2-fold splits pass `_refuse_few_fold_split` (`structural.py:2980`). `frozen_seeds` with
repeated seeds does the same: `_draws` uses the given seeds as they are and does not refuse
duplicates (verified in `_draws`). Keyed by `len(draws)`, either would read `outer_folds=2,
repeats=11` and `supported`, while the median averages nothing: the `draw0` witness that fails
G2. Fixes:

- `repeats` keys the number of distinct fold-label vectors among the draws;
- the refusal reads the same count: `_draws` and `_refit_settings` pass the distinct count to
  `_refuse_few_fold_split`, so 11 copies of one 2-fold split are refused as a single 2-fold split
  is. A refuter's `_FitSplits` slice stays exempt, as today;
- a user's `frozen_folds` keys `split_source="frozen"` and so leaves the repeated rows: the
  library cannot tell how they were drawn. A refuter's `_FitSplits` keys `"drawn"`.

**Plumbing (M3).** `classify_structural_fit` has one call site, `StructuralNestedMean.fit` at
`structural.py:1628`, after `_draws`. `refit` reaches it through `settings.fit(data)`
(`refit`, 2180). Pass `outer_folds`, the distinct split count and the split source into
`classify_structural_fit` and `structural_key` from that call only. `structural_key` derives the
`repeated` flag from the distinct count (`> 1`) and the `repeats` option from the same value, so
the two cannot disagree. It no longer reads `getattr(estimator, "repeats", 1)` for the SNMM
(`_support.py:2745`; the same expression in the longitudinal key builder above it, about
line 2547, serves the other estimators and is unchanged). A
capped split (10 requested over 3 clusters) reads `outer_folds=3`. A split replaced after a learner
failure (`_replacement_split`) is drawn from the same pool and keeps the count.

**Allowlist (m1).** `n_folds` sits in `OPTION_ALLOWLIST` with the reason "a study covers the
target at every value" (`_support_rows.py:9032-9046`).
`test_no_allowlisted_option_is_a_key_option` (`test_support_rows.py:880`) passes only because the
new option is named `outer_folds`. Amend the allowlist comment, and
`docs/technical-reference/cv-tmle.md`, to say that repeated SNMM keys key the realized fold count.

In `_support.py`:

- add `repeats` and `units` to `RANGE_OPTIONS`, not to `_ROW_ONLY_RANGE_OPTIONS`, so a fit with
  either matches no row that lacks it;
- `option_covered`: the parity clause for `repeats`; `int(fit) >= int(row)` for `units`;
- `range_reason` sentences:
  - "The fit has {n} units; the nearest row's study measured no fewer than {row}."
  - "The fit combines {R} splits; the nearest row's study measured no fewer than {row}." and the
    even-count sentence above;
  - for `outer_folds`, which `_named_axis` prints as `outer_folds=3`: "The fit's splits have {k}
    folds; the nearest row's study measured repeated fits of {row} folds only.";
  - for `split_source="frozen"`: "The fit's splits were supplied as frozen folds; the rows cover
    splits the fit draws."

Single-split and in-sample keys are unchanged, so no `G42` row and no other estimator's key moves.

### 3.2 Consistency note

Other repeated rows (`C05.repeated`, `C11.repeated`, the `G41` repeated rows, `AI.*.repeated`) key
only `repeated`. These options are scoped to the SNMM because only the SNMM refuses few folds and
has a measured few-fold defect. Do not retrofit them here. The D7 audit (F10b rev 3) owns the other
estimators, including the even-count and frozen-split questions for them.

## 4. Rows

### 4.1 Which fits get `supported`

In `_structural_rows`:

| row | key | cells |
| --- | --- | --- |
| `G42.repeated` | `G42.two_nodes`'s key, splitting `("cross_fitted", "repeated")`, options `covariate_features=False, split_source="drawn", outer_folds=2, repeats=11, units=500` | (d): s2, h, p, m calibration cells, s2 and h ladders |
| `G42.repeated_covariate_feature` (E2) | `G42.covariate_feature`'s key, the same way | (d): l calibration cells |

`evidence = ("structural-nested-mean-repeated",)`. `kinds = _LONG_WALD` (point and Wald), as for
`G42`: no band is fitted, so a band stays `experimental` through `band_support`. Limits are the
`G42` limits plus:

- "Measured at two folds with 11 splits, at n = 2,000 (and 500 to 8,000 on the contrast ladder),
  on i.i.d. unweighted data with GLM nuisances (structural-nested-mean-repeated)."
- "An even number of splits, and repeated fits of three folds or more, were not measured."
- "On thin cells the few-fold study (structural-nested-mean-few-folds, a decision study)
  measured the node-2 blip at two folds with 11 splits against ten folds: no worse at n = 500
  and 2,000. With a spline learner at n = 500 the interval was conservative: coverage 0.958 to
  0.972 and intervals up to 13% wider than a ten-fold fit."
- "Below n = 500 the two-fold defect is larger (few-fold study scope); fits below 500 units are
  not covered."

The measured numbers are quoted through the claims module (`tests/studies/evidence/claims.py`),
not typed by hand. The few-fold figures need a claims entry that reads the decision files. Since
`claims` is bound to `StudyRecord` (`claims.py:24`), that entry reads `decision.json` directly,
or the figures are hand-quoted with a test that compares them to `decision.json`.

**`units >= 500`** comes from the few-fold study's declared `CLAIM_SCOPE`, which places the
two-fold defect below 500, and from (d)'s lowest ladder rung. It is the same scoping as the base
rows, whose ladder starts at 500.

**Supported:** a cross-fitted SNMM fit on one of those two keys, with drawn splits of 2 realized
folds, an odd count of at least 11 distinct splits, and at least 500 units.

**Still experimental**, each with the generated reason:

- 3 or 4 folds with repeats >= 11: "... differing on options (outer_folds=3). The fit's splits
  have 3 folds; the nearest row's study measured repeated fits of 2 folds only."
- 5 or more folds with repeats > 1: the same, `outer_folds=5`. Theory holds, but nothing was
  measured (F10b rev 3).
- 2 x 12, or any even count: the even-count sentence.
- 2 x 11 from user `frozen_folds`: the frozen sentence.
- 2 x 11 at n < 500: "The fit has 300 units; the nearest row's study measured no fewer than 500."
- three_level and any other treatment key, dose, three nodes, categorical, weighted, clustered:
  "differing on treatment" (or on weighting or dependence).
- 2 folds with fewer than 11 distinct splits stays refused (`_refuse_few_fold_split`, now on the
  distinct count). The `repeats` range is defence in depth: if `_MIN_REPEATS` ever drops, the
  label does not follow it silently.

**Refusal text.** No new refusal message. The library message (`structural.py:2983-2996`) holds
no pilot figures. The refusals row of `structural-dynamic-effects.md` (line 437) quotes the
cell-floor pilot ("0.942 with `GLM` and 0.931 with a spline learner, against 0.951 and 0.948 at
ten folds"). Replace those with the few-fold primary's unfixed 2-fold G2 offsets: -0.0064 (GLM)
and -0.0142 (spline) at n = 500 against 10 folds. Add that the repeated route at 2 folds is
supported on the `G42.repeated` keys, and that duplicate splits count once.

### 4.2 Not covered by this plan

The repeated rows mirror two base rows. Repeated fits on the `three_nodes`, `categorical`, `dose`,
`weighted` and `clustered` keys stay `experimental`. Adding them means adding the s3, k, c, s2w
and s2c setups to (d), at about 1 to 3.5 CPU-hours each. That is not proposed: Eric's card names
the two-node row, and the 2026-11-14 line argues against widening non-TMLE work without a need.

## 5. Option (c): documentation now

PR-1 ships (c) together with the key options of section 3 (no label change). Under (d) the docs
are rewritten again when the rows land, but (c) is not wasted: the page section and the refusal
text stay.

- `structural-dynamic-effects.md`:
  - "Repeated splits" (lines 264-288 on the branch): a repeated fit reads `experimental`; the
    few-fold study measured 2 x 11 on thin cells and found it no worse than 10 folds; it is a
    decision study, so no support row cites it; a repeated-split study of the full estimand set
    is planned (row id once filed);
  - "Support label": the new options and their reasons;
  - "Refusals" row (line 437): the primary figures of section 4.1;
  - "Validation": W12 rows for the new label tests.
- `docs/user-guide/longitudinal-estimators.md:291` currently reads "A repeated fit reads
  `experimental` until a support row covers it. A study measured two folds with 11 splits at n =
  500 and 2,000 on discrete-node laws: the intervals covered at or above nominal, conservatively
  with a spline learner". Add that the count must be odd and the splits drawn. Leave the rest.
- `docs/technical-reference/cv-tmle.md` and the `OPTION_ALLOWLIST` comment (m1).
- Release notes: v0.2.11 was tagged on 2026-12-14 (5535a74b62), and `main` has no 0.2.12 notes.
  Create the next version's notes from `release-notes-template.md` if they do not exist, and add:
  "A repeated `StructuralNestedMean` fit that combines an even number of splits, or 11 copies of
  one split, now reads `experimental` with a reason, and duplicate splits count once in the
  few-fold refusal." Under (d), PR-2 adds: "A `StructuralNestedMean` fit of two folds and an odd
  number of at least 11 splits at n >= 500 reads `supported` on the two-node binary and
  covariate-feature keys; other repeated fits read `experimental`, and the reason names the fold
  count, the split count, the split source or n."

Effort: about 0.5 day for the docs, plus the key options (section 3), 1 day.

## 6. Option (d): documentation and tests

### 6.1 Documentation (PR-2)

Run `python -m tests.docs_impact --worktree --body-file <draft>` and `nox -s docs` before
handoff.

- Evidence page `docs/technical-reference/method-evidence/structural-nested-mean-repeated.md`,
  generated through the standard path (`python -m tests.studies.evidence.document --slug
  structural-nested-mean-repeated`). Its limitations section names the few-fold study as thin-cell
  evidence and states the sizing choice of section 2.4.
- Placement: "Cross-fitting and CV-TMLE" toctree of `method-evidence/index.md`, beside
  `repeated-cross-fitted-longitudinal`. Rule 1 of "Adding a method row" (`method-benchmarking.md:
  782-784`) puts a cross-cutting option in its option's family, and the precedent is in that
  toctree (`method-evidence/index.md:78-88`). Rule 6 (a composition is a separate row) is met:
  `G42.repeated` is its own row, keyed apart from `G42.two_nodes` by `splitting`.
- Grid row in `validation-grid.md` through the standard derivation.
- Matrix `docs/technical-reference/index.md`, the "Structural nested mean model" row: add the
  repeated-split study.
- `docs/technical-reference/evidence.md`, the SNMM row: the new study under its repeated-sampling
  column.
- `structural-dynamic-effects.md` "Repeated splits" and "Support label": the supported scope and
  the reasons of section 4.1. User guide line 291: the supported scope.
- Release notes: the PR-2 line of section 5.
- `tests/studies/evidence/descriptions.py`: entries for the new scenarios' fit sets.
- `tests/docs_map.py`: the two new modules join the SNMM area.
- Generated pages (`red-cells.md`, navigation) are regenerated last, after a `main` merge.

### 6.2 Tests

- `tests/unit/test_structural_nested_mean_repeated_design.py`: every declared number, the pilot
  pins, the sizing rule's R, the CPU-hour budget, and a smoke at two replicates. It joins the
  tier list in `tests/tiers.py` (it imports study code) and its group stays within
  `tests/ci-budget.json`.
- The standard record checks (provenance, seed roots, verdict recomputation, citations) pick the
  record up through `registered()`. `test_study_provenance.py` checks that the module list is
  complete. Derive it from the import walk (`_required_from`) when registering.
- `support_cases.py`: one case per new row, read through the real `classify_structural_fit`:
  r04-like s2 at 2 x 11, n = 500, and l at 2 x 11.
- `test_structural_support.py` (W12), each with its reason text:
  - supported at 2 x 11 and 2 x 13, n = 500;
  - experimental at 2 x 12 (even count), with the even-count sentence;
  - experimental at n = 499;
  - experimental at 3 x 11, 4 x 11, 5 x 11 and 10 x 11;
  - experimental at 2 x 11 on three_level, weighted and clustered;
  - a capped split (10 requested, 3 clusters, repeats 11) reads `outer_folds=3`;
  - `frozen_seeds` of 11 equal seeds at 2 folds is refused (one distinct split);
  - `frozen_folds` of 11 equal 2-fold splits is refused; 11 distinct user splits read
    `experimental` with the frozen sentence;
  - a refuter's `_FitSplits` slice of a 2 x 11 fit keys `split_source="drawn"`.
- Mutation controls. Each must fail when its condition is removed:
  - remove `units` from the `G42.repeated` key: the n = 300 fit reads `supported`;
  - remove `outer_folds`: the 5-fold repeated fit reads `supported`;
  - drop the parity clause: the 2 x 12 fit reads `supported`;
  - make `repeats` an equality option: the 2 x 13 fit reads `experimental` (pins the range);
  - key `len(draws)` instead of the distinct count: the 11-equal-seeds fit, with the refusal
    bypassed, reads `repeats=11`;
  - drop `split_source`: the user-frozen fit reads `supported`;
  - read `n_folds` instead of the realized count: the capped-cluster case reads
    `outer_folds=10`.
- `option_covered` and `range_reason` doctests and unit tests for `units`, `repeats` (parity
  included) and `split_source`. Boundary witnesses: 500 covered and 499 not; 11 covered, 12 not,
  13 covered.
- Existing gates that must keep passing: `test_no_two_longitudinal_rows_cover_the_same_fit`, the
  citation tests, the dispositions table, `test_no_allowlisted_option_is_a_key_option`, and the
  sweep and plotting matrices if they enumerate SNMM keys.

Only targeted tests are run while developing, then the fast suite (`pytest -q -n auto --dist
loadgroup`) at handoff.

## 7. Option (b): the decision-record kind (not recommended for this row)

Kept here, with the review's corrections, for the case where Eric grants the exception of
section 1, or a TMLE row later needs a decision study as row evidence (the D7 audits). Under the
default (no exception), (b) for this row also needs per-estimand licensing (section 1).

### 7.1 What a decision record is

A study whose gates, witnesses and outcomes (actions) are declared in its own module before the
run, whose committed decision files hold every fit-level reading the gates read, and whose
verdicts the fast suite recomputes from those files with the module's own gate functions and
without a refit. It is gated only: a record with a non-empty `inconclusive` or
`return_to_review` licenses nothing.

New framework module `tests/studies/evidence/decision.py`:

- `DecisionRecord`, a frozen dataclass separate from `StudyRecord`, with `name`, `slug`,
  `artifacts`, `document`, `anchor`, `module`, `adapter`, `modules`, `stages`, `licenses` (an
  action unit and licensing value to the row ids it may back), `constants` (a dotted library
  constant to the unit and value that set it) and `depends_on`.
- `modules` is derived from the import walk (`_required_from`) of the run module at
  registration, not listed by hand (M4). For the few-fold record the walk reaches
  `snmm_few_folds.py`, `snmm_few_folds_run.py`, `snmm_cell_floor.py`, `snmm_cell_floor_run.py`,
  `known_sample_weights_pilot.py` (imported at `snmm_cell_floor.py:264`; its
  `calibration.coverage_half_pass` feeds sizing at `snmm_cell_floor.py:1275`),
  `known_sample_weights_law.py` and `repeated_sizing.py` (`known_sample_weights_pilot.py:33-34`),
  plus the framework modules the walk exempts. `test_study_provenance.py` checks the set.
- `registered_decisions()`, and `evidence_slugs()` = standard and decision slugs. Every
  `registered()` consumer that must see decision slugs switches to it (m4):
  `test_every_evidence_slug_is_a_registered_study` (`test_support_rows.py:221`), the exempt test
  (`test_support_rows.py:255-265`), `_records()` (`test_support_row_citations.py:23`),
  `test_study_provenance.STUDIES`, `seed_roots` (`test_study_seed_roots.py:640`), and the
  `claims` module (`claims.py:24`, bound to `StudyRecord`), which gains a decision branch.
- `write(record)` (CLI `python -m tests.studies.evidence.decision --write <slug>`) runs the
  adapter on the committed files once at registration and writes `verdicts.csv` and
  `manifest.json`. A later run is only a comparison.

### 7.2 What it commits

Hash-pinned, already committed by the few-fold run: `primary/decision.json`, `g2.json`,
`cells_first.csv`, `cells_final.csv`, `failures.csv`, `folds.csv`, `refusals.csv`, `run.json`,
`primary/kept/<arm>.csv.gz` (8 files, 216 MB), every file under `pilot/`, and
`tests/canonical/snmm_cell_floor/tune/tuning.csv` (`TUNING_SHA256`). New at registration:
`verdicts.csv` (one row per unit, with `status` and `green` columns and the gate numbers) and
`manifest.json` (hashes, the declaration snapshot, the run block from `run.json`, module hashes,
the checkpoint digest, `declared_at` 1d13fcf3, `results_at` f24838c2).

The adapter writes no `passed` or `property_passed` column:
`test_every_verdict_writer_is_read_by_a_property_module` (`test_method_evidence.py:6211`) scans
`tests/studies/*.py` for writes to those names (m8). A comment at the column definitions says so.

`primary/draws.csv.gz` (recommended if (b) is built): one row per drawn draw and arm (`stream, law, n, gen_band, draw,
arm, status, k_eff`, admission), about 2.5 million rows, derived without refits from the
checkpoint chunks after checking their digest. With it, the fast suite recomputes kept-fit
admission and failure shares. It narrows the trust boundary but does not close it: CI never sees
the chunks, so it still trusts each draw's `status` and `k_eff` (m9). Bound that by:

- a `k_eff` redraw audit that samples non-admitted draws as well as kept rows, so a falsified
  exclusion is caught;
- recomputing the kept set as exact draw ids in canonical order;
- recording the derivation script in the manifest's `modules`.

### 7.3 Recomputation

The adapter `tests/studies/snmm_few_folds_record.py` imports the declared module and calls its
gate functions on committed files. Inputs: the kept tables, the law truths, the failure
aggregates (or `draws.csv.gz`), `pilot/sizing.json`. It never reads `decision.json`, `g2.json`,
`cells_*.csv` or `verdicts.csv` as input. Steps: recompute `covered` from `ci_lower`, `ci_upper`
and the declared truth (the stored column is ignored); build the variants (`variant_rows`);
cells (`kept`, `covered`, `clopper_pearson`, `failure_share`, paired `width_ratio`, point SE
ratio; `gated_status` or `floor.cell_status`; exactly R kept fits per cell); G1 (`arm_floor`,
`g1_outcome`); G2 and witnesses at n = 500 (`g2_reading`, `inconclusive_reasons`,
`repair_credit`, `actions`, `decisive_unresolved` empty, confirmation empty); the sizing chain to
R = 7,200; then compare with `verdicts.csv` (exact on statuses and counts, 1e-9 relative on
floats) and with every gate field of `decision.json` and `cells_final.csv`. Bootstrap-only
descriptive columns are hash-pinned and labelled descriptive. Streamed per arm: the naive pass
peaks at 5.2 GB, over the 1,536 MiB per-test limit (`tests/memory_budget.py:64`).

### 7.4 Units and citations

Unit ids are `/`-separated and contain no `:`, because citations are split with
`partition(":")` (`test_support_row_citations.py:54`) (m2). Variants use `@`:

| unit | example | green when |
| --- | --- | --- |
| G1 cell | `g1/glm_k2_r11/r04/n500/5-10` | `pass`, or `conservative` for a repeated arm |
| G1 arm outcome | `g1/spline_k2_r11` | `pass` |
| G2 reading | `g2/glm_k2_r11` | `pass` (lower end >= -0.005) |
| witness | `witness/glm_k2`, `witness/spline_k2_r11@draw0`, `witness/glm_k2_r11@indep` | the witness fails as declared |
| action | `action/repeated` | its value is a licensing value |
| study | `inconclusive`, `return_to_review` | the list is empty |
| descriptive | `g1/spline_k2_r11@mean/...`, threshold and stratified pilot arms | never green or red; not citable |

A citing row must cite the action unit, every witness, `inconclusive`, the G1 and G2 arm units of
each gated arm, and the G1 cells of the laws on its key as `/`-bounded stems. G2 was declared
pooled over laws at n = 500, so it has no per-law unit; per-law G2 is reported descriptively on
the page. A cited unit must be green and citable. There is no shortfall route.

`constants`: `structural._MIN_SINGLE_SPLIT_FOLDS == 5` from `action/single_split`,
`structural._MIN_REPEATS == 11` from `action/repeated`. A fast test asserts each.

Under (b), cite the few-fold `action/single_split` unit on `G42.two_nodes` and
`G42.covariate_feature` as the 5-fold measurement, which makes the `_MIN_SINGLE_SPLIT_FOLDS`
binding a real license (m7). Under (d) the optional 5-fold arm (2.3) does this instead.

### 7.5 Guarantees

| guarantee for standard records | how a decision record keeps it |
| --- | --- |
| pre-declared gates | `declaration()` snapshots every constant a gate reads; `manifest.declaration` stores it; a fast test requires equality. That the declaration predates the results is checked once at registration from git (run head df6db2e7 descends from 1d13fcf3 and precedes both results commits; `run.json` `key.code` equals the trees there). The snapshot covers constants, not gate logic: every verdict currently passes, so a loosened `gated_status` or `g1_outcome` would change no output and pass CI. That is the same as for standard records, so it is acceptable; the real-data mutation controls (7.6) are the sensitivity check (m10) |
| provenance hashes | `manifest.sha256` covers every decision file; module hashes are recorded and not gated; result-neutral edits go in `provenance-revisions.md` |
| seed audit | the record's module is a seed owner in `test_study_seed_roots.py` (roots 2026121001 to 2026121006); a `k_eff` redraw audit with no fit on kept and non-admitted draws |
| no post-hoc instrument | no `Margins`, truth rows, property families or framework SE band; a test refuses a record that defines one; `licenses` names only values `actions()` can return |
| red-cell owner | `red_cells.red_rows` gains a decision branch: a red gated or reference unit is a red row with an owner |
| comparator | none; a test refuses `pending_reference` |

### 7.6 Tests for (b)

A toy decision record in `tmp_path` (`tests/unit/test_decision_records.py`, `ONCE`), with
controls that must each fail: a decision edited to pass while a cell fails; `decision.json`
edited with cells intact; `verdicts.csv` edited; a missing cited unit and a stem ending inside a
name (`g1/glm_k2`); a cited descriptive or failing unit; a row without its action; `G2_MARGIN`
flipped (snapshot and recomputation); the `draw0` witness neutralized; 0.05 added to a truth; a
kept row's `draw` shifted; a record with margins or a comparator; an inconclusive record cited; a
red gated unit without an owner.

The real record (`tests/unit/test_snmm_few_folds_record.py`, `ONCE`): hashes, declaration,
constants, full recomputation streamed per arm (target under 1.5 GiB rise and about 30 s), the
sizing chain, the `k_eff` audit, and in-memory mutation controls:

- shift `ci_lower`/`ci_upper` of 5% of one gated cell's rows off the truth, or move that law's
  truth: the cell and the action change (the stored `covered` column is ignored, so it is not
  mutated) (m3);
- `G2_MARGIN` to 0: glm_k5 and spline_k5 fail G2 and `action/single_split` changes;
- the no-spread arm passing is recorded as `repair_credit = aggregation`, not as a control.

### 7.7 PRs and effort for (b)

The kind has no consumer until a row cites it, and `evidence_slugs()` feeds
`test_every_registered_study_is_row_evidence_or_exempt`. So either one PR carries the kind and the
rows, or the kind's PR adds a temporary `EXEMPT_STUDIES` entry for the record that the rows' PR
removes (m4). Recommended: one PR for the kind and the registration, one for the rows.

| part | days |
| --- | --- |
| framework kind, registry union and every `registered()` consumer, claims branch, manifest, unit grammar, citation and greenness tests, red-cell branch, constants, seed hook, toy controls | 2.5 to 3.0 |
| few-fold adapter, streamed recomputation, sizing chain, `k_eff` audit, registration; `draws.csv.gz` +0.5 | 1.0 to 1.5 |
| key options, rows, cases, label tests (section 3; shared with (d)) | 1.0 |
| docs: evidence page with a decision branch of the generator, decision grid derivation (`test_method_evidence.py` is 6,478 lines), matrix, SNMM page, user guide, release notes, `method-benchmarking` "Decision studies" section, invariants, descriptions | 1.5 to 2.0 |
| reviews and CI | 1.0 to 1.5 |
| **total, with Eric's exception** | **7.0 to 9.0** |
| per-estimand licensing on `SupportRow` and `support_for`, if no exception | +1.5 to 2.5 |

## 8. F10 (cell floor) as a decision record

Only if (b) lands for a TMLE consumer, as an optional follow-up. It should not gate any repeated
row. F10's floor is already checked by `test_registered_primary_sets_the_shipped_floor`
(`test_snmm_cell_floor_design.py:674`). As a decision record it would recompute from
`primary/kept.csv.gz` and its committed chunks (full layout, so admission is recomputable) and
bind `CELL_INFORMATION_FLOOR == 5` through `constants`. That is worth 1 to 1.5 days only once the
kind exists. It would join `EXEMPT_STUDIES` ("sets a refusal constant and licenses no label").

## 9. Comparison

Statistical merit first, then effort (project rule: choose on theoretical and statistical
merit, not on cost).

| | (a) standard record from the few-fold data | (b) decision record | (c) documentation only | (d) repeated supplement |
| --- | --- | --- | --- | --- |
| what the licensing cells measure | the node-2 weak-cell blip only | the node-2 weak-cell blip only | nothing licensed | every estimand label on both keys, plus a contrast ladder |
| meets the coverage rule | no | no, unless per-estimand licensing (a label few fits reach) or Eric's exception | yes (licenses nothing) | yes |
| instrument | post hoc: truth rows and the SE band were never declared, and turn the 10-fold references red; G2 and the must-fail witnesses have no analog | exactly as declared, recomputed every CI run | as declared, not recomputed by the label system | the base study's declared rules, the same instrument as the `G42` rows it extends |
| thin-cell evidence (k_eff 5 to 20) | yes | yes | cited on the page | no new measurement; the few-fold study is cited, as the base rows rely on F10 |
| statistical risk | high | the transfer to unmeasured estimands, k_eff, n and pooled laws | none | the SE band under the median rule's conservatism (2.4), settled by the pilot before the run |
| user-visible result | `supported`, on a partly post-hoc instrument | `supported` on the two keys (exception) or for one estimate kind (per-estimand) | `experimental`, with a reason that cites the study | `supported` on the two keys, `experimental` elsewhere with a precise reason |
| compute | none | none | none | about 8.5 CPU-hours (10 with the 5-fold arm) |
| effort | 4 to 7 days | 7 to 9 days, or 8.5 to 11.5 without the exception | 0.5 day, plus 1 day of key options shared with (b) and (d) | 4 to 5 days after (c) |
| reuse | none | F10, and the D7 audits if they are decision studies | none | the pattern of `repeated-cross-fitted-longitudinal` |
| fits the 2026-11-14 line | no | weakly: a new framework whose only consumer now is non-TMLE | yes | yes: it validates a shipped path on the row Eric asked for, with standard machinery |

**Recommendation: (c) now, then (d).** On statistical merit (d) is the only route whose licensing
cells measure every estimate the row covers, so it satisfies the coverage rule outright. It uses
the same declared instrument as the `G42` rows it extends, so the repeated and single-split rows
mean the same thing. (b) keeps the few-fold instrument exactly, but that instrument measured one
estimate per law. It can license the fit only by an exception that states four transfers, or
license one estimate kind through new library machinery. (a) is post hoc and strictly worse than
(b). (c) is honest but licenses nothing. The few-fold study's thin-cell paired result adds what
(d) lacks, and it is cited as information. On effort, (d) is also cheaper than (b) (4 to 5 days
and about 8.5 CPU-hours, against 7 to 11.5 days), so merit and cost agree. Build (b) only when a
TMLE row needs it.

## 10. Effort, PRs and risks

| PR | content | days |
| --- | --- | --- |
| PR-1 | (c) docs; key options of section 3 with their refusal fix (distinct splits), cases and label tests; no row | 1.5 |
| PR-2 | (d) declaration and design test, plans design review, pilot and sizing, run (about 8.5 to 10 CPU-hours), registration with support records, the two rows, docs (section 6.1) | 3.5 to 4.5 |
| **total** | | **5 to 6** (of which (d) proper is 4 to 5) |

Both stack on the few-fold results PR, which must merge first (it carries the D9 (b) library
change and the decision files the limits cite). PR-1's library diff is small (key options and the
distinct-count refusal). Hot files: `_support_rows.py`, `_support.py`, `validation-grid.md`,
generated `red-cells.md`, `tests/tiers.py`, `tests/docs_map.py`. Generated pages are regenerated
last, after a `main` merge.

Risks:

- **SE band (d).** The median variance adds the split spread, so an SE ratio above about 1.05
  on a label would fail the upper band at any affordable R. The pilot measures it before the
  design is declared (section 2.4). If a label is too close, the design review narrows the row
  or makes that label diagnostic before the run.
- **Transfer to thin cells (d).** (d) measures thick cells. The repeated rows then rest on the
  cell floor for thin cells, as the base rows do, and the few-fold study measured that regime at
  2 x 11 for the node-2 blip. The limits say so.
- **Library behaviour change (PR-1).** Counting distinct splits makes the refusal stricter for
  duplicate frozen splits or seeds. That is a fix, not a compatibility issue (no backward
  compatibility). It is a refusal of a composition the code computed wrongly as 11 splits.
- **Spline efficiency.** Not a validity risk. Users choosing 2 x 11 with flexible learners near
  n = 500 got intervals up to 13% wider than 10 folds in the few-fold study. The limits say so.
  10 folds stays the default.
- **Float drift.** None special: (d) reads through the standard framework's tolerances.

## 11. Decisions for Eric

- **E1. Should a repeated SNMM row cover only what its cells measured (no whole-fit exception)?**
  Recommended: yes, keep the rule, and license through (d).
- **E2. Should the covariate-feature key get a repeated row too (`G42.repeated_covariate_feature`,
  from the `l` setup)?** Recommended: yes. It costs about 1 CPU-hour of the (d) run (the `l` setup), with no
  other work.
- **E3. Should the split-count range cover odd counts of at least 11, with even counts left
  `experimental`?** Recommended: yes.
- **E4. Should repeated fits from user-supplied `frozen_folds` stay out of the repeated rows, with
  duplicate splits counted once?** Recommended: yes.
- **E5. Should (d) also measure 5-fold single splits, so the shipped `G42` rows' 5-fold floor rests
  on cited cells?** Recommended: yes, for about 1.3 CPU-hours more.
- **E6. Should the decision-record kind (b) wait for a TMLE consumer (the D7 audits), with F10's
  conversion only after it?** Recommended: yes.
