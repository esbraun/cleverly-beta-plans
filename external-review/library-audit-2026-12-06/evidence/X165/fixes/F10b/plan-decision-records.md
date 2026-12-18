# X165-F10b follow-up plan: a support row for repeated SNMM fits

Rev 3, 2026-12-17

Status: for implementation after plan review. Nothing implemented. Library code read on tmle
`claude/x165-few-folds` (worktree `.../scratchpad/x165ff`): f24838c2 for the study results, and
f095258506 (f24838c2 with `main` 7bd1f3b709 merged; its `src/` equals the later head 5ed9d1a3ec)
for the line numbers. **Every `structural.py` line number below is on that branch, not on
`main`**, where most of them differ (`classify_structural_fit` is called at 1598 on main,
`settings.repeats = len(folds)` is at 2106, the refusal at 2859, and `_replacement_split` does
not exist). PR-1 stacks on the branch, so the branch numbers are the ones the implementer meets.
Each citation also names its function.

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

**Recommendation: (c) now, then (d).** (d) is the only route whose licensing cells measure every
estimate the row would cover, so it is the only one that meets the coverage rule (section 1)
without an exception. Its n range and its count range are transfers by theory, under the same
convention as the base `G42` rows (E3). It needs no new evidence kind and has a direct
precedent. It costs about 8.5 CPU-hours in this container's units (about 10 with the optional
5-fold arm; section 2.7) and 3.5 to 4.5 agent days after PR-1 (5.5 to 6.5 in all; section 10). Do not do (a). Do not build (b) for this row.
Build (b) only when a TMLE row (the D7 two-fold audits) needs a decision study as row evidence.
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
- **(d) smoke and pilots** (scratch `.../scratchpad/f10b-d-smoke/`: `time_d.py`, `pilot_d.py`,
  `pilot500.py` and their outputs; tree exported from f24838c2; four cores, single-threaded BLAS;
  CPU seconds per fit by `time.process_time`). Each runs the base study's own fit
  (`canonical_structural_nested_mean.fit`) with the outer split patched in.

  Timing, 10 fits per cell (the 5-fold column from 100 fits per setup):

  | setup | n | 10 folds, s/fit | 5 folds, s/fit | 2 x 11, s/fit | ratio 2 x 11 / 10 folds |
  | --- | --- | --- | --- | --- | --- |
  | S2 | 2,000 | 0.141 | 0.094 | 0.288 | 2.04 |
  | H | 2,000 | 0.193 | 0.113 | 0.445 | 2.31 |
  | P | 2,000 | 0.169 | 0.098 | 0.388 | 2.29 |
  | M | 2,000 | 0.166 | 0.094 | 0.340 | 2.05 |
  | L | 2,000 | 0.141 | 0.091 | 0.328 | 2.33 |
  | S2 | 500 / 8,000 | 0.082 / 0.352 | | 0.161 / 0.644 | 1.96 / 1.83 |
  | H | 500 / 8,000 | 0.106 / 0.428 | | 0.218 / 0.939 | 2.05 / 2.19 |

  This container is 1.6 to 2.1 times slower than the base study's pilot machine, by setup (S2 at
  10 folds: 0.141 s here, 0.0872 s in `PILOT_COST`; H: 0.193 against 0.0905). Every cost below is
  in this container's units. The design test's CPU-hour pin must name its machine.

  **Paired pilot at n = 2,000**, 800 draws per setup, both arms on each draw. The paired shift is
  the 2 x 11 SE ratio minus the 10-fold SE ratio on the same draws, with its bootstrap SE.
  "Predicted" is the base study's committed 10-fold ratio at R = 8,000
  (`structural_nested_mean_study/properties.csv`) plus that shift:

  | setup (labels) | committed 10-fold ratio | paired shift (bootstrap SE) | predicted 2 x 11 ratio | pilot coverage, 2 x 11 |
  | --- | --- | --- | --- | --- |
  | s2 (6) | 0.991 to 1.003 | +0.0017 to +0.0107 (0.002 to 0.003) | 0.993 to 1.007 | 0.941 to 0.956 |
  | h (9) | 0.979 to 1.007 | +0.0038 to +0.0102 (0.002 to 0.003) | 0.986 to 1.014 | 0.944 to 0.959 |
  | p (6) | 0.989 to 0.998 | +0.0057 to +0.0119 (0.002 to 0.004) | 0.995 to 1.005 | 0.943 to 0.955 |
  | m (4) | 0.992 to 1.009 | +0.0033 to +0.0098 (0.002 to 0.004) | 0.997 to 1.013 | 0.952 to 0.966 |
  | l (4) | 0.980 to 1.012 | +0.0048 to +0.0092 (0.002 to 0.003) | 0.986 to 1.016 | 0.950 to 0.958 |

  The largest predicted ratio is 1.016 (`l_blip_a1_l1`). The unpaired pilot ratios themselves
  are noise at this size: at 800 draws a ratio has an SE of about 0.025, the pilot's 10-fold
  ratios differ from the committed ones by SD 0.02, and law M read 1.013 to 1.038 in the pilot
  against 0.992 to 1.009 committed. The labels of one setup share draws, so their pilot errors
  are correlated, and shrinking toward a setup mean does not remove them. Paired, the 2 x 11 and
  10-fold estimates correlate at 0.992 to 0.999 per draw, and the 2 x 11 mean SE is 0.3% to 1.7%
  above the 10-fold one: **on these thick laws the split noise that 2 x 11 must carry almost
  vanishes** (section 2.4). Every standardized bias stays within 0.12 SD. One fit of law M failed
  in each arm (a singular `GLM` matrix), as in the base study's run.

  **Pilot at n = 500**, s2 and h, 1,000 draws, both arms on each draw:

  | setup | arm | failures | learner redraws per split | fits with any redraw | fold redraws | coverage, all labels | SE/SD, all labels | paired SE-ratio shift |
  | --- | --- | --- | --- | --- | --- | --- | --- | --- |
  | s2 | 10 folds | 0 | 0 | 0 | 0 | 0.940 to 0.958 | 0.971 to 1.026 | |
  | s2 | 2 x 11 | 0 | 0.0005 | 0.005 | 0 | 0.938 to 0.965 | 0.988 to 1.040 | +0.006 to +0.028 (mean +0.017) |
  | h | 10 folds | 0 | 0 | 0 | 0 | 0.940 to 0.955 | 0.951 to 1.017 | |
  | h | 2 x 11 | 0 | 0.0001 | 0.001 | 0 | 0.947 to 0.966 | 0.978 to 1.051 | +0.013 to +0.044 (mean +0.026) |

  Every standardized bias stays within 0.05 SD. At 250 training rows per fold the order-2 `GLM`
  nuisances raised no recorded failure, and the D9 (b) learner redraw fired on 0.5% (s2) and
  0.1% (h) of fits, so split selection by redraw is negligible here. The split noise is larger
  than at 2,000 (paired correlation 0.984 to 0.995, shift up to +0.044), as theory says, and
  every reading stays well inside the ladder rule (coverage lower end 0.90, sanity band 0.80 to
  1.20).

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
| regimen contrasts | not measured | measured |
| covariate-feature key (blips, reference mean) | one law (additive), one blip | the `l` setup's four labels |
| n | 500 and 2,000, one estimate | every label of s2, h, p, m and l at 2,000 under the calibration rule; every label of s2 and h at 500, 2,000 and 8,000 under the ladder rule (section 2.2); p, m and l at 2,000 only |
| n outside the measured sizes | a transfer | a transfer: above 8,000, and below 2,000 for p, m and l |
| split counts | 11 | 11; odd counts above 11 are a transfer |
| k_eff | bands [5, 10) and [10, 20) | the thick cells of the base laws |

(d)'s n transfer follows the convention of the base `G42` rows, whose cells are the same
calibration cells at 2,000 and a ladder, with no key axis on n. The repeated rows add a key floor,
`units >= 500`, at the lowest measured rung. Odd counts above 11 rest on theory: more splits only
shrink the split noise that the median rule repairs. Both are stated transfers, allowed by
"Theory and comparators" and put to Eric in E3, not implied.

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

(d)'s cells have a blind spot of their own, which the page states (section 2.4): on thick cells
they cannot separate 2 x 11 from a single 2-fold split. Why 11 splits are needed rests on the
few-fold study and on theory.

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
`structural-nested-mean-repeated`. Their module list comes from the import walk
(`_required_from`) at registration. They reuse, unchanged:

- the setups, laws, exact truths and samplers of `structural_nested_mean_laws.py` and
  `tests/discrete_law_structural.py`;
- `canonical_structural_nested_mean.fit`, `learners`, `result_rows` and the property readers.

`fit` gains a keyword `repeats: int = 1`, passed to `StructuralNestedMean`, with
`n_folds=2` given through its existing `folds`. That edit is result-neutral for the base study.
Declare it in `tests/canonical/provenance-revisions.md` and do not rewrite the base manifest's
recorded hash.

| part | content | declared R | n |
| --- | --- | --- | --- |
| primary | scenarios s2, h, p, m, l, every estimand (truth rows) | 1,600 | 2,000 |
| `interval_calibration` | every label of s2, h, p, m (25 cells) and l (4 cells), the two derived controls of each label, and the witness cells of section 2.4, all from the same fits | from the sizing rule of section 2.5; 6,000 to 8,000 expected, costed at 8,000 | 2,000 |
| `root_n_and_efficiency`, `root_n_rate` | **every label** of s2 and h (15 labels), not only `ate_r11`; the ladder fits already compute them, so this adds no fit | 1,000 per rung (`LADDER_REPLICATES`) | 500, 2,000, 8,000 |

The primary R = 1,600 was the base study's comparator size. (d) has no comparator. It keeps
1,600 only for symmetry with the base study, so that the grid's truth rows read alike. It costs
0.8 CPU-hours, and the calibration cells, not the truth rows, license the row.

Every fit is `GLM`, correct on these laws, at `n_folds=2, repeats=11`, with the base study's
learner settings, Gaussian outcome and Rademacher multiplier. It reads the shared rules: the
calibration rule (SE-ratio interval inside (0.93, 1.07), coverage interval inside (0.92, 0.98)),
`bias_equivalent` at 0.25 SD, and the shared ladder rule (coverage lower end at least 0.90, the
sanity SE band, bias). The ladder rule is weaker than the calibration rule, and the page says
which rule each n was read under. No negative control of the base study, model check, positivity
report or law N: no `G42.repeated` row would cite them. The repeated rows mirror only the two base
rows (section 4.2).

Each cell also reports, as descriptive columns, its fold-redraw and learner-redraw shares (the
D9 (b) redraw can select splits; the n = 500 pilot read at most 0.5% of fits with any redraw).

Comparator: none claimed. The EconML `DynamicDML` reference of the base study is still pending,
and it has no repeated-split mode to compare. A missing comparator blocks nothing.

**Seeds: paired with the base study.** (d)'s calibration and ladder fit sets draw their samples
from the base study's own seeds (`structural_nested_mean_properties.sample_seed` with the base
fit-set names `calibration_<setup>` and `ladder_<setup>_n_<n>`), declared as a **pairing** entry
in `SHARED_ROOTS` (`tests/unit/test_study_seed_roots.py`), which
`test_paired_studies_share_their_samples` checks. The primary phase takes new roots, distinct
from every owner, the few-fold 2026121001 to 2026121006 included. Pairing gives every (d) cell a
free paired reading against the committed 10-fold replicates
(`property-replicates.parquet`): the SE-ratio shift and the coverage difference, with paired
bootstrap intervals (about 0.003 wide on the shift at these R). They are descriptive columns,
not gates. They state "2 x 11 is no worse than 10 folds on thick cells" as a measurement.

**Support declaration and records.** The base `SupportDeclaration` has no splitting or option
fields, and the base design test asserts `key["splitting"] == ["cross_fitted"]`
(`tests/unit/test_structural_nested_mean_design.py:585`). (d) declares its own type with
`splitting` and the four options of section 3. Run with `CLEVERLY_SUPPORT_RECORD` set, as for the
base study (`structural_nested_mean_study/README.md`). `units = data.n` makes every recorded key
n-specific (2,000 for calibration; 500, 2,000 and 8,000 on the ladder). So:

- (d)'s design test compares `units` as a range, not by equality;
- `support_measurement.py` matches record keys to case keys by exact text (`_key_text`,
  `case_keys`), so it gains a comparison through `options_covered` for the range options, or
  drops `units` before matching. Otherwise a 2 x 11 case at n = 500 reads "matches no case".

The key options (PR-1) must merge before the run.

### 2.3 Optional: a 5-fold single-split arm (m7)

The shipped `G42` rows cover single splits of 5 folds and more. Their cells are at 10 folds. The
only 5-fold measurement is the few-fold study's `action/single_split`, which no row may cite.
`n_folds` is in `OPTION_ALLOWLIST` with the reason "a study covers the target at every value"
(`_support_rows.py:9032-9046`), so the gap is real under the strict rule. Adding an
`interval_calibration` fit set at `n_folds=5` for s2, h, p, m and l, paired on the same base
seeds, closes it, and lets `G42.two_nodes` and `G42.covariate_feature` cite cells at both 5 and
10 folds. Its sizing input is the committed 10-fold ratio plus a paired 5-versus-10 shift.
Measured cost: 0.49 s per five-setup draw, so about 1.1 CPU-hours at R = 8,000 plus 0.1 for its
paired pilot (section 2.7). Recommended (E5).

### 2.4 Witnesses: what thick cells can and cannot see

On these laws the split noise that 2 x 11 must carry almost vanishes at n = 2,000: the paired
2 x 11 and 10-fold estimates correlate at 0.992 to 0.999 per draw, and the 2 x 11 SE is only
0.3% to 1.7% larger. The base study's derived controls (`shrunken_se_control`, SE x 0.70, and
`noise_control`) fail the band whatever the splitting, so they show only that the instrument sees
a gross calibration error. A dropped spread term in equation 3.14, a wrong central-curve choice
or a single unrepeated 2-fold split would probably all pass (d)'s calibration cells. That is the
case of the project rule "exact-law checks are blind to terms that vanish at the truth".

So each calibration label gets three derived cells from the same fits, reusing the few-fold
variants (`variant_rows`, `snmm_few_folds.py:593`, on the per-split readings at 497-526; the fit
keeps each split's estimate and SE in `result.repeats`):

| derived cell | reading | role |
| --- | --- | --- |
| `<label>__indep` | the median point with variance `median(s_r^2) / S`: a collapsed split variance | **must-fail witness**: passes as a witness when the calibration rule fails on its SE ratio (expected near 1/sqrt(11), about 0.3, in every cell). It shows that the instrument sees a collapsed split variance, a target failure |
| `<label>__draw0` | the first split's own estimate and interval | descriptive |
| `<label>__nospread` | the median point with variance `median(s_r^2)`, no spread term | descriptive |

The ladder fits write the same three cells at 500, 2,000 and 8,000, where the split noise is
larger (the n = 500 pilot's paired shift reached +0.044).

`draw0` is expected to pass at n = 2,000. If it does, the page and the row limits say so: (d)'s
cells do not separate 2 x 11 from a single 2-fold split on these laws. Why 11 splits are needed
rests on the few-fold study (where the unfixed 2-fold split fails G2 on thin cells) and on
theory. That is the honest scope of (d). The combination rule itself is checked exactly by the
unit tests of `median_estimates`, the even-count path included
(`tests/unit/test_structural_repeats.py`), which the page cites.

### 2.5 Sizing

The base study sized its calibration R by a rule: the smallest multiple of 400 at which all
cells pass with chance at least 0.95, from each cell's SE ratio (`test_structural_nested_mean_design.py`).
(d) keeps the rule and declares a better input: **each cell's committed 10-fold ratio at
R = 8,000, plus the paired shift** (2 x 11 minus 10 folds on the same draws) from a declared
paired pilot of 800 draws per setup. An unpaired pilot is not used: at 2,000 draws per setup its
SE of about 0.016 per cell, correlated within a setup, would drive the rule to R = 12,000 to
16,000 against risks that do not exist.

Pass chance. At R = 8,000 the 99% SE-ratio interval has a half-width of about 0.0205. One cell
passes with chance 0.95 only if its true ratio is at most about 1.035. At 1.05 it passes about
half the time (0.43), not "still fits under 1.07". The predicted ratios are 0.986 to 1.016
(section 0). Treating each true ratio as uncertain with SD 0.0085, the joint pass chance over the
29 cells is 0.73 at R = 4,000 and 0.99 at R = 8,000 (plan review 2). So the rule is expected to
land between 6,000 and 8,000. The plan costs 8,000. Bias: the largest committed standardized
bias is 0.058 (`p_blip_a2_l1_a1`), and its paired shift is -0.034, so the predicted 99% end is
about -0.12 against the 0.25 margin. Coverage in the pilot: 0.941 to 0.966, inside (0.92, 0.98).

### 2.6 What (d) licenses

`G42.repeated` and `G42.repeated_covariate_feature` (section 4) cite (d)'s cells only:

- `structural-nested-mean-repeated:interval_calibration/<setup>_<label>__correctly_specified` for
  s2, h, p, m (and l for the covariate-feature row);
- the ladder and rate cells of every s2 and h label;
- the `__indep` witness cells (must fail).

The few-fold decision study is cited in limits and on the page. The rows then carry the same
evidence for repeated fits that `G42.two_nodes` and `G42.covariate_feature` carry for single
splits, a ladder over every two-node label included. They also carry the same open transfer as
the base rows, to thin cells and to other laws on the key, and the cell floor
(`CELL_INFORMATION_FLOOR`, F10) protects that transfer in the same way.

### 2.7 Cost

In this container's units (section 0; the base study's pilot machine is 1.6 to 2.1 times
faster). Calibration and ladder fits need no 10-fold arm: the pairing reads the committed base
replicates.

| part | fits | s per five-setup draw | CPU-hours |
| --- | --- | --- | --- |
| paired sizing pilot, n = 2,000, 800 draws, both arms | 4,000 x 2 | 1.789 + 0.810 | 0.58 |
| paired pilot, n = 500, s2 and h, 1,000 draws, both arms | 2,000 x 2 | 0.414 + 0.169 (two setups) | 0.16 |
| primary, 1,600 x 5 scenarios | 8,000 | 1.789 | 0.80 |
| calibration, 8,000 x 5 setups | 40,000 | 1.789 | 3.98 |
| ladders, 1,000 x 3 rungs x 2 setups | 6,000 | 1.093 (s2) + 1.602 (h) per rung triple | 0.75 |
| **subtotal** | | | **6.3** |
| optional 5-fold arm (2.3): calibration 8,000 x 5, paired pilot 800 x 5 | 44,000 | 0.490 | 1.2 |

Allow 1.3 times for drawing, writing and support records: **about 8.2 CPU-hours, call it 8.5,
or about 10 with the 5-fold arm** (2.5 to 3 hours on four cores). If the sizing rule lands at
6,000, the total falls to about 7. For scale: the base study's budget is 11.45 CPU-hours on its
faster machine, and the few-fold study used about 604 (22 pilot, 582 primary). The n = 500 and
n = 2,000 pilots of section 0 were already run in scratch. The declared pilots rerun them at the
declared seeds and are pinned in the design test.

## 3. Support-key changes and the distinct-split rule

These apply under (d) and under (b). They merge first, in PR-1, with no label change: repeated
SNMM fits read `experimental` today, and still do until a row exists. PR-1 branches from
`claude/x165-few-folds` (or waits for its merge): the docs it rewrites and `_replacement_split`
exist only there.

### 3.1 Distinct splits (library, PR-1)

`refit(frozen_folds=...)` sets `repeats = len(folds)` (`_refit_settings`, `structural.py:2205`)
and accepts any folds, so 11 identical 2-fold splits pass `_refuse_few_fold_split`
(`structural.py:2980`). `frozen_seeds` with repeated seeds does the same: `_draws` uses the given
seeds as they are and does not refuse duplicates. The median of 11 copies of one split is that
split's estimate and variance: the `draw0` witness that fails G2 on thin cells. On clustered data
the same happens without any frozen input. `random_partition` caps folds at the cluster count, and
a grouped split cuts the permuted cluster list into K parts (`src/cleverly/learners/crossfit.py`,
`random_partition`, from about line 1280). So:

- 2 clusters at 2 folds admit exactly one partition, and a capped split (10 requested over 3
  clusters) puts each cluster in its own fold, also one partition;
- balanced 2-fold partitions of G clusters number 3 (G = 4), 10 (G = 6), 35 (G = 7 and 8) and
  126 (G = 10). For G <= 6, 11 distinct splits are impossible. For G of about 7 to 12, duplicates
  among 11 seeds are likely (about 35% at G = 10).

The rule:

- **Compare splits as partitions.** Two splits are the same when their fold labels agree after
  relabelling the folds in order of first occurrence. A label-swapped copy is one split.
- **Redraw duplicates on a drawn fit.** In `_draws`, a split that duplicates an earlier one is
  treated like a split that fails the training-fold check: it draws the next seed from the
  existing replacement pool (`_replacement_seeds`, at most `_REDRAW_FACTOR` times `repeats`
  draws). A replacement in `_replacement_split` (after a learner failure) also rejects a
  duplicate partition. The redraw is counted in `fold_redraws`.
- **Refuse only when the pool is spent**, with a `MethodConfigurationError` that names the
  cluster count: "The data hold {G} clusters, which admit only {P} distinct {K}-fold splits; a
  repeated fit at 2 to 4 folds needs {_MIN_REPEATS}. Use n_folds >= 5 with at least five
  clusters, or n_folds=1." When P < `_MIN_REPEATS` is known up front (G <= 6 at 2 folds), refuse
  before drawing.
- **Frozen inputs, up front.** `_refit_settings` counts distinct partitions of user
  `frozen_folds` and refuses fewer than `_MIN_REPEATS` at 2 to 4 folds. Duplicate `frozen_seeds`
  are refused there too (a refit cannot redraw a seed the user froze). A refuter's `_FitSplits`
  slice stays exempt, as today.
- **All four call sites.** `_refuse_few_fold_split` is called in `_draws` (2031),
  `_replacement_split` (2082), `_refit_settings` (2203) and `_plan_prepared` (2358). The distinct
  check is centralized after the draws in `_draws` and in `_plan_prepared` (which previews
  `refit`, so a preview cannot plan a fit that `fit` refuses), and `_replacement_split` calls
  the same duplicate test. The per-split fold-count check stays where it is.
- **Timing of the count.** `classify_structural_fit` runs before the learner-redraw loop
  (`structural.py:1628`). Because a replacement split can no longer duplicate a kept one, the
  distinct count is fixed by `_draws`, and the key read at 1628 stays true after any
  replacement.

Consequences, all statistically right:

- A cluster-capped repeated fit cannot reach the repeated key: at 2 to 4 folds it is refused
  with the cluster-count message, and at 5 or more folds (one distinct partition when capped
  at G = 5) it keys as a single split, since 11 copies of one split are that split. So
  `outer_folds` equals the requested count on every fit that keys `repeated`. It stays as a guard.
- The test `test_two_clusters_cross_fitted_over_eleven_splits_withhold_the_interval`
  (`tests/unit/test_structural_support.py:338` on the branch) fits `repeats=11` over two clusters
  and expects a fit. Rewrite it to expect the cluster-count refusal.
- The few-fold study is untouched: its repeated arms draw unclustered splits at n >= 500, and its
  stratified arm sets one frozen split, which is a single split.

### 3.2 New options, on repeated SNMM keys only

`structural_key` (`_support.py`) gains, only when `splitting == ("cross_fitted", "repeated")`,
four options after `covariate_features`:

| option | value on the fit | value on the row | comparison |
| --- | --- | --- | --- |
| `split_source` | `"drawn"` for splits the fit drew from seeds (its own, or `frozen_seeds`); `"frozen"` for user-supplied `frozen_folds`; a refuter's `_FitSplits` slice inherits its parent fit's source, so a slice of a user-frozen fit keys `"frozen"` | `"drawn"` | equality |
| `outer_folds` | the realized fold count of the drawn splits (they share it; take the minimum). Equal to the request on every repeated key (3.1) | 2 | equality |
| `repeats` | the number of distinct partitions | 11 | at least the row's, **and** the number of draws the median combines (`len(draws)`) is odd |
| `units` | `data.n` | 500 | at least the row's |

**Odd counts only.** `median_estimates` combines influence curves differently for an even count:
the mean of the two central curves (`influence.py:3959-3961`). The F10b rev 3 plan chose 11 as
"odd so one central draw", and the df of a median estimate is the central curve's df (F10b D5).
On the branch every `repeats=` in `tests/studies` is 3, 5 or 11 (main has 1, 3 and 5), so no
registered repeated study uses an even count. The parity is read from `len(draws)`, the number
the median combines, not from the distinct count. Under 3.1 the two are equal on a drawn fit (a
duplicate is redrawn), and a frozen fit with duplicates is refused, so the clause and the reason
cannot disagree. An even count reads `experimental` with: "The fit combines {R} splits, an even
count; the nearest row's study measured odd counts (one central split) only." Odd counts above 11
are a transfer by theory (section 1, E3). The `2 x 13` `supported` test is a label test, not
evidence.

**Plumbing.** `classify_structural_fit` has one call site, `StructuralNestedMean.fit` at
`structural.py:1628`, after `_draws`. `refit` reaches it through `settings.fit(data)` (2180).
Pass `outer_folds`, the distinct count, `len(draws)` and the split source into
`classify_structural_fit` and `structural_key` from that call only. `structural_key` derives the
`repeated` flag from the distinct count (`> 1`) and the `repeats` option from the same value, so
the two cannot disagree. It no longer reads `getattr(estimator, "repeats", 1)` for the SNMM
(`_support.py:2745`; the same expression in the longitudinal key builder, `_support.py:2547`,
serves the other estimators and is unchanged).

**Allowlist (m1).** `n_folds` sits in `OPTION_ALLOWLIST` with the reason "a study covers the
target at every value" (`_support_rows.py:9032-9046`).
`test_no_allowlisted_option_is_a_key_option` (`test_support_rows.py:880`) passes only because the
new option is named `outer_folds`. Amend the allowlist comment, and
`docs/technical-reference/cv-tmle.md`, to say that repeated SNMM keys key the realized fold count.
Reword the comment "A structural key holds no fitting option (structural_key)" in
`test_every_longitudinal_row_keys_the_x76_options_at_the_defaults` (`test_support_rows.py:896`),
which becomes false: a repeated structural key holds the four options above.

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

**Interim reason (PR-1, before any repeated row).** The nearest row of a 2 x 11 fit is then
`G42.two_nodes`, and `_named_axis` would name every option that row lacks beside `splitting`
("options (outer_folds=2 and repeats and split_source='drawn' and units)"). When the splitting
differs, name only `splitting`: the options mean nothing against a single-split row. Pin the
interim reason text in a test.

Single-split and in-sample keys are unchanged, so no `G42` row and no other estimator's key moves.

### 3.3 Consistency note

Other repeated rows (`C05.repeated`, `C11.repeated`, the `G41` repeated rows, `AI.*.repeated`) key
only `repeated`. These options are scoped to the SNMM because only the SNMM refuses few folds and
has a measured few-fold defect. Do not retrofit them here. The D7 audit (F10b rev 3) owns the other
estimators, including the even-count and frozen-split questions for them.

## 4. Rows

### 4.1 Which fits get `supported`

In `_structural_rows`:

| row | key | cells |
| --- | --- | --- |
| `G42.repeated` | `G42.two_nodes`'s key, splitting `("cross_fitted", "repeated")`, options `covariate_features=False, split_source="drawn", outer_folds=2, repeats=11, units=500` | (d): s2, h, p, m calibration cells and `__indep` witnesses; every s2 and h ladder and rate cell |
| `G42.repeated_covariate_feature` (E2) | `G42.covariate_feature`'s key, the same way | (d): l calibration cells and `__indep` witnesses |

`evidence = ("structural-nested-mean-repeated",)`. `kinds = _LONG_WALD` (point and Wald), as for
`G42`: no band is fitted, so a band stays `experimental` through `band_support`. Limits are the
`G42` limits plus:

- "Measured at two folds with 11 splits on i.i.d. unweighted data with GLM nuisances: every
  estimate at n = 2,000, and every estimate of the two-node laws on a ladder at 500, 2,000 and
  8,000 (structural-nested-mean-repeated). Other n and odd split counts above 11 rest on theory."
- "An even number of splits, and repeated fits of three folds or more, were not measured."
- "On these laws a single two-fold split also calibrates: the study's cells do not separate 11
  splits from one. The need for 11 splits comes from the few-fold study
  (structural-nested-mean-few-folds, a decision study) and from theory. On its thin cells, one
  two-fold split under-covered, and two folds with 11 splits were no worse than ten folds at
  n = 500 (paired) and covered at n = 2,000. With a spline learner at n = 500 that interval was
  conservative: coverage 0.958 to 0.972 and intervals up to 13% wider than a ten-fold fit."
- "Each nuisance is trained on half the sample, so the rate condition is harder to meet than at
  ten folds. Two folds with 11 splits were measured with an adaptive (spline) learner only on the
  few-fold study's thin cells, and the boosted law N was not refitted at two folds."
- "Below n = 500 the two-fold defect is larger (few-fold study scope); fits below 500 units are
  not covered."

The measured numbers are quoted through the claims module (`tests/studies/evidence/claims.py`),
not typed by hand. The few-fold figures need a claims entry that reads the decision files. Since
`claims` is bound to `StudyRecord` (`claims.py:24`), that entry reads `decision.json` directly,
or the figures are hand-quoted with a test that compares them to `decision.json`.

**`units >= 500`** comes from the few-fold study's declared `CLAIM_SCOPE`, which places the
two-fold defect below 500, and from (d)'s lowest ladder rung. Above 8,000 the row is open, as
the base rows are (E3).

**Supported:** a cross-fitted SNMM fit on one of those two keys, with drawn splits of 2 realized
folds, an odd number of at least 11 distinct splits, and at least 500 units.

**Still experimental**, each with the generated reason:

- 3 or 4 folds with repeats >= 11: "... differing on options (outer_folds=3). The fit's splits
  have 3 folds; the nearest row's study measured repeated fits of 2 folds only."
- 5 or more folds with repeats > 1: the same, `outer_folds=5`. Theory holds, but nothing was
  measured (F10b rev 3).
- 2 x 12, or any even count: the even-count sentence.
- 2 x 11 from user `frozen_folds` (or a refuter's slice of such a fit): the frozen sentence.
- 2 x 11 at n < 500: "The fit has 300 units; the nearest row's study measured no fewer than 500."
- three_level and any other treatment key, dose, three nodes, categorical, weighted, clustered:
  "differing on treatment" (or on weighting or dependence).

**Refused:** 2 to 4 folds with fewer than 11 distinct splits after the redraws (section 3.1),
with the existing message, or the cluster-count message when the clusters cannot supply 11. The
`repeats` range is defence in depth: if `_MIN_REPEATS` ever drops, the label does not follow it
silently.

**Refusal text.** The library message (`structural.py:2983-2996`) holds no pilot figures; it
gains the cluster-count variant of 3.1. The refusals row of `structural-dynamic-effects.md`
(line 437) quotes the cell-floor pilot ("0.942 with `GLM` and 0.931 with a spline learner, against
0.951 and 0.948 at ten folds"). Replace those with the few-fold primary's unfixed 2-fold G2
offsets: -0.0064 (GLM) and -0.0142 (spline) at n = 500 against 10 folds. Add that duplicate splits
count once and are redrawn, and (with PR-2) that the repeated route at 2 folds is supported on
the `G42.repeated` keys.

### 4.2 Not covered by this plan

The repeated rows mirror two base rows. Repeated fits on the `three_nodes`, `categorical`, `dose`,
`weighted` and `clustered` keys stay `experimental`. Adding them means adding the s3, k, c, s2w
and s2c setups to (d), at about 1 to 3.5 CPU-hours each. That is not proposed: Eric's card names
the two-node row, and the 2026-11-14 line argues against widening non-TMLE work without a need.

## 5. Option (c): documentation now

PR-1 ships (c) together with the key options and the distinct-split rule of section 3 (no label
change). Under (d) the docs are rewritten again when the rows land, but (c) is not wasted: the
page section and the refusal text stay.

- `structural-dynamic-effects.md`:
  - "Repeated splits" (the section starts at line 229 on the branch; its few-fold subsection is
    lines 264-288): a repeated fit reads `experimental`; the few-fold study measured 2 x 11 on
    thin cells and found it no worse than 10 folds at n = 500 (paired); it is a decision study,
    so no support row cites it; a repeated-split study of the full estimand set is planned (row id
    once filed); duplicate splits count once and are redrawn, and too few clusters are refused;
  - "Support label": the new options and their reasons;
  - "Refusals" row (line 437): the primary figures and the cluster-count case of section 4.1;
  - "Validation": W12 rows for the new label and refusal tests.
- `docs/user-guide/longitudinal-estimators.md:291` currently reads "A repeated fit reads
  `experimental` until a support row covers it. A study measured two folds with 11 splits at n =
  500 and 2,000 on discrete-node laws: the intervals covered at or above nominal, conservatively
  with a spline learner". Add that the count must be odd, the splits drawn and distinct, and that
  a clustered fit needs enough clusters for 11 distinct splits. Leave the rest.
- `docs/technical-reference/cv-tmle.md` and the `OPTION_ALLOWLIST` comment (3.2).
- Release notes: v0.2.11 was tagged on 2026-12-14 (5535a74b62), and `main` has no 0.2.12 notes.
  Create the next version's notes from `release-notes-template.md` if they do not exist, and add:
  "A repeated `StructuralNestedMean` fit counts each distinct split once: a duplicate drawn split
  is redrawn, duplicate frozen splits or seeds are refused, and a clustered fit at two to four
  folds whose clusters cannot supply 11 distinct splits is refused with a message naming the
  cluster count (two clusters with `repeats=11` used to fit). A repeated fit that combines an even
  number of splits, or uses user-supplied frozen folds, reads `experimental` with a reason." Under
  (d), PR-2 adds: "A `StructuralNestedMean` fit of two folds and an odd number of at least 11
  splits at n >= 500 reads `supported` on the two-node binary and covariate-feature keys; other
  repeated fits read `experimental`, and the reason names the fold count, the split count, the
  split source or n."

Effort: about 0.5 day for the docs, plus 1.5 days for the key options and the distinct-split rule
(section 3).

## 6. Option (d): documentation and tests

### 6.1 Documentation (PR-2)

Run `python -m tests.docs_impact --worktree --body-file <draft>` and `nox -s docs` before
handoff.

- Evidence page `docs/technical-reference/method-evidence/structural-nested-mean-repeated.md`,
  generated through the standard path (`python -m tests.studies.evidence.document --slug
  structural-nested-mean-repeated`). Its hand-written sections state:
  - which rule read each n (calibration at 2,000, ladder at 500 and 8,000);
  - the pairing with the base study and the paired shift columns;
  - **what thick cells cannot see** (section 2.4): `draw0` and `nospread` calibrate here, so the
    cells do not separate 2 x 11 from one 2-fold split; the `indep` witness shows that the
    instrument sees a collapsed split variance; the need for 11 splits rests on the few-fold
    study and on theory, and the combination rule on `test_structural_repeats.py`;
  - the sizing input (section 2.5).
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
- `tests/studies/evidence/descriptions.py`: entries for the new fit sets and derived cells.
- `tests/docs_map.py`: the two new modules join the SNMM area.
- Generated pages (`red-cells.md`, navigation) are regenerated last, after a `main` merge.

### 6.2 Tests

Library and labels (PR-1):

- `test_structural_support.py` and `test_structural_repeats.py` (W12), each with its reason or
  message text:
  - supported-shaped keys at 2 x 11 and 2 x 13, n = 500 (read `experimental` with the pinned
    interim reason until PR-2, `supported` after);
  - experimental at 2 x 12 (even count), with the even-count sentence;
  - experimental at n = 499;
  - experimental at 3 x 11, 4 x 11, 5 x 11 and 10 x 11;
  - experimental at 2 x 11 on three_level, weighted and clustered (with enough clusters);
  - a capped fit (10 requested, 5 clusters, `repeats=11`) keys as a single split;
  - a clustered fit with G = 7 at 2 x 11 whose duplicate partitions are redrawn: it fits, its
    11 partitions are distinct, and `fold_redraws` counts the redraws;
  - G = 4 at 2 x 11 is refused with the cluster-count message;
  - the two-cluster test (`test_two_clusters_cross_fitted_over_eleven_splits_withhold_the_interval`)
    rewritten to expect the cluster-count refusal;
  - `frozen_seeds` of 11 equal seeds at 2 folds is refused; `frozen_folds` of 11 equal 2-fold
    splits is refused; a label-swapped frozen copy counts once;
  - 11 distinct user `frozen_folds` read `experimental` with the frozen sentence;
  - a refuter's `_FitSplits` slice of a drawn 2 x 11 fit keys `split_source="drawn"`, and of a
    user-frozen fit `"frozen"`;
  - `_plan_prepared` (the refit preview) refuses whatever `fit` refuses, on the duplicate cases;
  - a replacement split after a learner failure never duplicates a kept partition.
- Mutation controls. Each must fail when its condition is removed:
  - remove `units` from the `G42.repeated` key: the n = 300 fit reads `supported` (PR-2);
  - remove `outer_folds`: the 5-fold repeated fit reads `supported` (PR-2);
  - drop the parity clause: the 2 x 12 fit reads `supported` (PR-2);
  - make `repeats` an equality option: the 2 x 13 fit reads `experimental` (PR-2);
  - compare raw label vectors instead of partitions: the label-swapped frozen copy counts twice
    and is not refused;
  - skip the duplicate redraw: the G = 7 fit holds a duplicate partition;
  - drop `split_source`: the user-frozen fit reads `supported` (PR-2).
- `option_covered` and `range_reason` doctests and unit tests for `units`, `repeats` (parity
  included) and `split_source`. Boundary witnesses: 500 covered and 499 not; 11 covered, 12 not,
  13 covered.
- Existing gates that must keep passing: `test_no_two_longitudinal_rows_cover_the_same_fit`, the
  citation tests, the dispositions table, `test_no_allowlisted_option_is_a_key_option`, and the
  sweep and plotting matrices if they enumerate SNMM keys.

Study and rows (PR-2):

- `tests/unit/test_structural_nested_mean_repeated_design.py`: every declared number, the paired
  pilot pins at n = 500 and 2,000, the sizing rule's R from committed ratios plus paired shift,
  the CPU-hour budget with its machine named, the support declaration (with `units` compared as
  a range), and a smoke at two replicates. It joins the tier list in `tests/tiers.py` (it imports
  study code), and its group stays within `tests/ci-budget.json`.
- The `SHARED_ROOTS` pairing entry, checked by `test_paired_studies_share_their_samples`.
- The `__indep` witness cells must fail in every label; a registered run where one passes is a
  red row.
- The standard record checks (provenance, seed roots, verdict recomputation, citations) pick the
  record up through `registered()`. `test_study_provenance.py` checks that the module list is
  complete.
- `support_cases.py`: one case per new row, read through the real `classify_structural_fit`: s2
  at 2 x 11, n = 500, and l at 2 x 11. `support_measurement.py` matches them through the range
  options (section 2.2).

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
| key options, distinct-split rule, rows, cases, label tests (section 3; shared with (d)) | 1.5 |
| docs: evidence page with a decision branch of the generator, decision grid derivation (`test_method_evidence.py` is 6,478 lines), matrix, SNMM page, user guide, release notes, `method-benchmarking` "Decision studies" section, invariants, descriptions | 1.5 to 2.0 |
| reviews and CI | 1.0 to 1.5 |
| **total, with Eric's exception** | **7.5 to 9.5** |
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
| what the licensing cells measure | the node-2 weak-cell blip only | the node-2 weak-cell blip only | nothing licensed | every estimand label on both keys at 2,000; every two-node label on a ladder at 500 to 8,000 |
| meets the coverage rule | no | no, unless per-estimand licensing (a label few fits reach) or Eric's exception | yes (licenses nothing) | yes, with the n and count transfers of the base rows' convention, stated (E3) |
| instrument | post hoc: truth rows and the SE band were never declared, and turn the 10-fold references red; G2 and the must-fail witnesses have no analog | exactly as declared, recomputed every CI run | as declared, not recomputed by the label system | the base study's declared rules, the same instrument as the `G42` rows it extends, plus an `indep` must-fail witness and a paired reading against the committed 10-fold replicates |
| sees the split-noise failure | yes, on thin cells | yes, on thin cells | cited | no on thick cells (stated on the page); the few-fold study and theory carry it |
| statistical risk | high | the transfer to unmeasured estimands, k_eff, n and pooled laws | none | low: predicted SE ratios 0.986 to 1.016, joint pass chance 0.99 at R = 8,000 |
| user-visible result | `supported`, on a partly post-hoc instrument | `supported` on the two keys (exception) or for one estimate kind (per-estimand) | `experimental`, with a reason that cites the study | `supported` on the two keys, `experimental` elsewhere with a precise reason |
| compute | none | none | none | about 8.5 CPU-hours (10 with the 5-fold arm), this container's units |
| effort | 4 to 7 days | 7.5 to 9.5 days, or 9 to 12 without the exception | 0.5 day, plus 1.5 days of key options and the distinct-split rule shared with (b) and (d) | 3.5 to 4.5 days after (c) |
| reuse | none | F10, and the D7 audits if they are decision studies | none | the pattern of `repeated-cross-fitted-longitudinal` |
| fits the 2026-11-14 line | no | weakly: a new framework whose only consumer now is non-TMLE | yes | yes: it validates a shipped path on the row Eric asked for, with standard machinery |

**Recommendation: (c) now, then (d).** On statistical merit (d) is the only route whose licensing
cells measure every estimate the row covers. Its remaining transfers (n outside the measured
sizes, odd counts above 11) are the base rows' own convention and are stated. It uses the same
declared instrument as the `G42` rows it extends, so the repeated and single-split rows mean the
same thing. Its blind spot, that thick cells cannot separate 2 x 11 from one 2-fold split, is
stated on the page and covered by the few-fold study's thin-cell result, which is cited as
information. (b) keeps the few-fold instrument exactly, but that instrument measured one estimate
per law. It can license the fit only by an exception that states four transfers, or license one
estimate kind through new library machinery. (a) is post hoc and strictly worse than (b). (c) is
honest but licenses nothing. On effort, (d) is also cheaper than (b), so merit and cost agree.
Build (b) only when a TMLE row needs it.

## 10. Effort, PRs and risks

| PR | content | days |
| --- | --- | --- |
| PR-1 | (c) docs; the distinct-split rule (section 3.1) and the key options (3.2), with cases, label and refusal tests; no row | 2.0 |
| PR-2 | (d) declaration and design test, plans design review, paired pilots and sizing, run (about 8.5 CPU-hours, 10 with the 5-fold arm), registration with support records, the two rows, docs (section 6.1) | 3.5 to 4.5 |
| **total** | | **5.5 to 6.5** (of which (d) proper is 3.5 to 4.5) |

Both stack on the few-fold results PR, which must merge first (it carries the D9 (b) library
change, `_replacement_split`, and the decision files the limits cite). No PR for
`claude/x165-few-folds` was found at review time: if it is not open yet, open it first and
stack PR-1 on it as a draft. PR-1's library diff is the distinct-split rule and the key options.
Hot files: `_support_rows.py`, `_support.py`, `structural.py`, `validation-grid.md`, generated
`red-cells.md`, `tests/tiers.py`, `tests/docs_map.py`, `tests/unit/test_structural_support.py`
and `tests/unit/test_structural_repeats.py` (touched by the branch). PR-2 also edits
`canonical_structural_nested_mean.fit` (the `repeats` keyword), declared in
`provenance-revisions.md`. Generated pages are regenerated last, after a `main` merge.

Risks:

- **Sizing driven by noise (d).** On these laws the predicted 2 x 11 SE ratios sit at or below
  1.02, so the upper band is not a real risk. The real risk is a sizing rule fed by unpaired
  pilot noise, which would ask for 12,000 to 16,000 replicates. The declared input (committed
  ratio plus paired shift, section 2.5) removes it.
- **Blind spot on thick cells (d).** (d) cannot show the split-noise failure there (section 2.4).
  The `indep` witness shows that the instrument sees a collapsed split variance, the page states
  the blind spot, and the few-fold study covers the regime where the failure is visible.
- **Transfer to thin cells (d).** (d) measures thick cells. The repeated rows then rest on the
  cell floor for thin cells, as the base rows do, and the few-fold study measured that regime at
  2 x 11 for the node-2 blip. The limits say so.
- **Library behaviour change (PR-1).** Clustered fits at 2 to 4 folds with too few clusters for
  11 distinct splits are now refused (the two-cluster test changes), duplicate drawn splits are
  redrawn, so a fit can change with its seed pool, and duplicate frozen splits or seeds are
  refused. These are fixes of fits that reported 11 splits while combining fewer. There is no
  backward compatibility to keep.
- **Spline efficiency.** Not a validity risk. Users choosing 2 x 11 with flexible learners near
  n = 500 got intervals up to 13% wider than 10 folds in the few-fold study. The limits say so.
  10 folds stays the default.
- **Float drift.** None special: (d) reads through the standard framework's tolerances.

## 11. Decisions for Eric

- **E1. Should a repeated SNMM row cover only what its cells measured (no whole-fit exception)?**
  Recommended: yes, keep the rule, and license through (d).
- **E2. Should the covariate-feature key get a repeated row too (`G42.repeated_covariate_feature`,
  from the `l` setup)?** Recommended: yes. It costs about 1 CPU-hour of the (d) run, with no
  other work.
- **E3. Should the repeated rows cover odd split counts of at least 11, and n from 500 up with no
  upper bound, as stated transfers by theory (the base rows' convention: measured at 11 splits,
  n = 2,000 for every estimand and a 500 to 8,000 ladder for the two-node ones), with even counts
  left `experimental`?** Recommended: yes.
- **E4. Should duplicate splits count once (redrawn on a drawn fit, refused when frozen or when
  the clusters cannot supply 11), with user-supplied `frozen_folds` kept out of the repeated
  rows?** Recommended: yes.
- **E5. Should (d) also measure 5-fold single splits, so the shipped `G42` rows' 5-fold floor rests
  on cited cells?** Recommended: yes, for about 1.2 CPU-hours more.
- **E6. Should the decision-record kind (b) wait for a TMLE consumer (the D7 audits), with F10's
  conversion only after it?** Recommended: yes.
