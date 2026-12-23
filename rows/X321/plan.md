# X321 plan: license a sensitivity limit only where its study measured it

Rev 3, 2026-12-23

Code is cited at cleverly-tmle main `6a08da3d`. Short names: `interp` is `src/cleverly/validation/_interpretation.py`,
`ovb` is `src/cleverly/sensitivity/omitted_variable.py`, `summ` is `src/cleverly/sensitivity/_summaries.py`.

## 0. What was rechecked, and sources

[evidence/repro.py](evidence/repro.py) was run at `6a08da3d`. The scope's findings hold, and six more came up.

| # | finding | evidence |
| --- | --- | --- |
| 1 | No level reaches the registry. `msm_bound_limit`, `ovb_limit` and `evalue_limit` read licensed at every level tried | MSM (SH2) and `ovb_limit` (O1 `ate`, S1) at .80 to .999; E-value `rr[V=1]` at `alpha_sig` .2, .1, .05, .01 |
| 2 | An in-sample outcome model past the width limit keeps its license | missing outcomes, n = 4,000: 35 columns (.021 per row) and 135 (.080): `ate` is experimental, `ovb_limit` is licensed, and the short summary does not name the width. `rr[V=1]` at the same widths: `evalue_limit` is licensed |
| 3 | **Both** families of `ovb_limit` rows measured .975, not only the learned-rule rows. The SG cells (O1 to O5) read each end at plus or minus 1.96 SE (`tests/studies/ovb_limit_coverage.py:66`, `:389`), and the package default is one-sided .95 | reading |
| 4 | The SG rows bound no strength (`_sg_scope`, `interp:2716`), so a limit at cf_y = cf_d = .9 and a robustness value far past the measured strength read licensed. The learned-rule rows and the SH rows bound theirs | `ovb_limit` on O1, O2 (z = 0), O3, O4, O5 at cf .9 |
| 5 | `omitted_variable_bounds(level=0.5)` is documented as valid (`ovb:3498`, `[0.5, 1)`) and raises `alpha must lie in (0, 1); got 1.0` from the interval code | run on O1 and S1 |
| 6 | The combined report prints the confidence-limit robustness value and never says that it is descriptive (`_robustness_item`, `src/cleverly/assessment.py:5773`) | reading |
| 7 | Two cited cells measured fits that the package now refuses. O2 `cde_z1` reads `sparse_arm_plugin` on 199 of 200 draws, and E3 `rr[V=2]` on 99 of 100. The arm floor (X151-F5) came after both runs, and the committed `cells.csv` of O2 still says `influence_curve` | [plan-review.md](plan-review.md) finding 2; 100 draws of E3 |
| 8 | A bound with no feature, the ordinary complete-data ATE, asks the registry nothing (`ovb:1782`), and neither does its E-value. At 135 columns in sample it prints its limits and never mentions the width | plan-review.md finding 3 |

What each cited cell measured:

| rows | level measured | sides |
| --- | --- | --- |
| `msm_bound_limit` (SH1, SH2) | .95 | two-sided about each end (`tests/studies/marginal_bound_coverage.py:59`) |
| `evalue_limit` (E3, E4) | .95 | two-sided: the reported risk-ratio interval |
| `ovb_limit`, O1 to O5 | .975 | each end plus or minus 1.96 SE. The gate reads the pair, not each side, and a normal limit, which differs from the shipped one by up to .12 SE |
| `ovb_limit`, S1 to S7 | .975 | the same. One-sided coverage was published with no verdict |

Theory: pointwise limits of a bound at a fixed strength are Theorem 4 of Chernozhukov, Cinelli, Newey, Sharma and
Syrgkanis (2026), as `rows/X11/plan-n2.md` section 0 records it from a first-hand read. This row adds no theory.

## 1. Scope

- **A. Level.** Each row names the levels its cells measured. Another level reads descriptive.
- **B. Width.** An estimate whose support label states a width past the limit, or an unread one, licenses no
  `ovb_limit` or `evalue_limit`. This holds for the plain bound and the plain E-value too (finding 8).
- **C. Strength of the SG rows** (finding 4). Same cap as the learned-rule rows, .274.
- **D. A registered study at the default level.** It decides whether `ovb_limit` rows also name .95.
- **E. Repairs:** findings 5 and 6, and the cells of finding 7. The `intermediate` row stops citing `cde_z1`. The `stratum`
  row stops citing `rr[V=2]` and drops that name from its estimand kinds.

Out of scope: any number the package prints; other levels (.90, .99), which stay descriptive; the longitudinal width,
which X237 Part B owns; `reassignment`, which has no level.

**The plain bound's level** is not bound here. No row claims coverage for it, so there is no license to withdraw. Its two
studies (`omitted-variable-bound-se` and `omitted-variable-bound-plugin-se`) also read 1.96 SE. A registry row for it would
turn the limits of many ordinary fits descriptive, which is a design of its own: row [X326](../X326/scope.md). Until then the docs say that the
plain limits carry no reading of their level.

### Decision: the default level of the omitted-variable bound

Binding every `ovb_limit` row to .975 alone would make the default output descriptive. Three options:

| option | verdict |
| --- | --- |
| name .975 only | true, but the default output loses a license that a study can test in hours |
| recompute .95 coverage from the stored draws | rejected as the license. The stored rows hold a center and an SE, and the shipped limits follow MOVER or a range-logit rule, which moves a .95 limit by up to .085 SE (O1 `ey1`). The reading would also be chosen after the draws were seen |
| **a new registered study on fresh seeds, declared first, of the shipped limits at the default level** | **chosen.** One fit gives every limit, so it costs about 40 CPU-hours |

A row names .95 only when its cells pass (section 5). A row whose cells do not pass names .975 alone, and its default
output is then descriptive. A row with no level left is deleted. The default level does not change. The stored draws serve
as the pilot.

## 2. Theory

Nothing new is estimated. The remainder, the influence curves and the linear-remainder verdict of each bound are
unchanged, so no limit changes status for theory. Coverage at one level says nothing certain about another: a skewed or
biased estimate can be right at .975 and wrong at .95, which is why level is an axis and not a range.

**Meaning of the level.** The axis holds the number the user passed, and each instrument has one meaning: one-sided
for `ovb_limit`, two-sided for `msm_bound_limit` and `evalue_limit`. A row belongs to one instrument, so the two never
meet. The docstring of `CalibrationScope.levels` and each row's sentence say which it is.

**Strengths.** The cells measured .274. Study D also measures the default strengths (cf_y = cf_d = .03, multiplier
.0305), which nearly every user reads. Values between rest on the pointwise theory, as now. Coverage need not be
monotone in the strength, and the sentence keeps saying so.

## 3. Code

1. **Levels on the rows.** `levels=frozenset({0.95})` on `_sh_rows` (`interp:3077`) and both `evalue_limit` rows
   (`interp:2764`, `:2796`). On `_sg_rows` and `_lr_rows` (`interp:2727`, `:3015`) `levels=` comes from one table,
   `_OVB_LEVELS`, keyed by rule, so that one red cell changes one entry. `CalibrationScope` refuses an empty `levels`.
2. **`_sg_scope`** gains `strength_max` for the `ovb_limit` rows only, from the one constant the learned-rule rows use.
   Rename `_LR_STRENGTH` to `_OVB_STRENGTH`. A robustness value that no strength reaches passes `strength=None`, which
   then reads descriptive, as for the learned-rule rows.
3. **Pass the level.**
   - `ovb:_limit_reading` (`:1769`) takes `level`, from all three callers (`:3718`, `:3719`, `:5003`).
   - `marginal.py:_limit_readings` (`:1646`) takes `level` and puts it in the configuration, for the readings and for
     `studied_gamma`.
   - `evalue.py:_limit_reading` (`:1374`) takes the level that `EValue.level` stores. Compute it once, above both uses
     (`:1370`).
4. **Share the width half of `cap_tilt`** (`interp:3675`). New `cap_width(reading, support, what)` holds it.
   `cap_tilt` calls it, then applies its own "between the cells" rule. `TiltWidth` and `_tilt_width` become
   `WidthFault` and `width_fault`. `TILT_WIDTH_CLAUSES` becomes `WIDTH_CLAUSES` with a slot for the subject ("a tilted
   interval ... at every gamma", "these limits"). The tilt's printed text stays byte-identical.
5. **Apply it.** In `ovb:_limit_reading`, before `cap_by_estimate`, with the bounded estimate's label. With no feature,
   both `_limit_reading` functions still return `None`, except when the label states a wide or unread width: then they return
   a descriptive reading that names it. In `evalue.py:_limit_reading`, with the label the report carries (the combined one, so a baseline or a second
   risk past its limit counts). `msm_bound_limit` and the learned-rule rows cover cross-fitted fits only, and a
   cross-fitted fit's label never states a width, so nothing changes there. Do not widen `cap_by_estimate`: the O2, O4
   and O5 estimates read experimental for other reasons, and their rows measured the limits themselves
   (`test_the_estimate_cap_leaves_the_shipped_intermediate_row_licensed`).
6. **Say why.** `Resolution` gains `causes: LimitCauses | None` with four fields: `levels`, the measured levels when the
   level is a fault; `strength`, the largest measured one when the strength is a fault; `width`, a `WidthFault`; and
   `estimate`, set when `cap_by_estimate` applies and no `width` stands beside it. One function,
   `limit_causes(instrument, rule, fit, support)`, finds the row that covers the fit apart from its level **and** its
   strength, and returns every cause that holds. Each rule of these instruments has one row; a test holds that. With no such
   row, only a `width` is returned, and the generic text covers the rest.
   - When `causes` is not empty, `sentence` and `plain` are built from all of them, whichever check withdrew the license.
     So `limit_sentence`, `to_dict()` and the "Evidence for" lines name the width also at an unmeasured level.
   - The strength cap moves nearly every robustness value of O1 `ey1`, O3 `coin` and both O5 parameters to descriptive,
     so the strength cause is the common one, and the PR body says so.
   - `RobustnessValue` (a dict) gets the causes as an attribute, not a key, and `__reduce__` (`sensitivity/_objects.py`)
     carries it. The docstrings of `limit_licensed` say that an absent value means "not assessed".
7. **Every reader:**

| place | today | after |
| --- | --- | --- |
| `SensitivityBounds`, `EValue`, `MarginalSensitivityRow`, `robustness_value()` | licensed | `limit_licensed` false, and the sentence names the level or the width |
| short summary: `bounds_summary` (`summ:437`), robustness (`summ:576`), `evalue` (`summ:1018`), marginal (`summ:1200`) | generic note or none | `limits_descriptive_level`, and new `limits_descriptive_width` and `limits_descriptive_strength`, through one helper that all four call. In `bounds_summary` the robustness value's note prints beside the limit's, not instead of it |
| full summary, "Evidence for ..." | the row's sentence | the sentence of the cap |
| figures: E-value notes (`plotting/_evalue.py:167`), marginal warnings (`plotting/_sensitivity.py:68`) | read the summary | the E-value figure drops the reading's sentence when a note already gives the cause; tests added |
| omitted-confounding contour | draws no limit | unchanged |
| combined report: `_evalue_item` (`assessment.py:5955`) | "no coverage evidence covers this configuration" | the cause |
| combined report: `_robustness_item` (`:5773`) | nothing (finding 6) | the cause, or the generic clause |
| combined report: `_omitted_item`, `_marginal_item` | print no limit | unchanged |

   `limits_descriptive_level` (`_summary/vocabulary.py:4941`) says "measured 95% intervals only". Add a slot so that the
   omitted-variable bound says "one-sided 95% and 97.5% limits". The marginal helper prints
   the level note once, and its own `limits_descriptive_gamma` note for the gammas above the measured one, at any level. It never
   prints the strength note.
8. **Row sentences.** The SG and learned-rule sentences say "The 95% limits". In step 1 of section 8 they say one-sided
   97.5%, the strength .274, and for the SG rows that the study read normal limits. When study D is registered they name the
   levels and both strengths, and the normal-limit caveat and the learned-rule sentence's zero-strength anchor go. The
   `intermediate` sentence says "at level z = 0 of a binary intermediate", and that the other level was not measured above
   the arm floor. The `stratum` sentence says two strata, not three.
9. **Citing study D.** `VerdictEvidence.study` becomes `studies`, a tuple of (study id, cells) records, so every present
   reader loops over all of them: `resolve` (`interp:3523`, `pending_limits`), `_band_design`, `check_scope_containment`
   (`interp:4243`), `__post_init__` and the registry tests. No reader can then skip the second study. The first study keeps
   its gates on the SE ratio, the components and the event floors.
10. **`level=0.5`** (finding 5): `_one_sided_quantile` and the one-sided branch of `interval_reference`
    (`inference/influence.py:3783`, `:3820`) accept `(0.5, 1)` and say so in the error and the docstrings. At .5 the
    one-sided limit is the bound itself, which the result already prints.

## 4. Tests

Every positive case has a control that fails without the rule. New cases join the registry test of each instrument.

| rule | witness | mutation control |
| --- | --- | --- |
| level, each instrument | licensed at each named level, and at `1 - 0.05`; descriptive at .90 and .99 (and .80 for `ovb_limit`), with the level in the sentence, both summaries, the figure notes and the combined report | drop `levels` from the rows; drop `level` from the configuration in each `_limit_reading`, and from `rva_reading` alone |
| each row's levels equal the levels its cells ran | read from the studies' constants, not typed again | add an unmeasured level to a row |
| width, `ovb_limit` and `evalue_limit` | the two fits of finding 2: past the limit, descriptive with the width named in every reader; degree 2, licensed | replace `cap_width` with the identity |
| width, plain bound and plain E-value | a 135-column in-sample ATE: descriptive, the width named; a 5-column one: no reading, output unchanged | return `None` whenever there is no feature |
| the E-value's label | a wide source estimate inside a combined label is caught | read an empty reason |
| unread width | a learner whose columns cannot be counted | treat `"unread"` as `None` |
| cross-fitted fit with the same wide learner | its reading does not mention a width | |
| each pair of faults, and all three | every cause prints, on the bound, the robustness value and the report | drop one cause at a time; read the sentence from the first cause only |
| causes of a saved robustness value | a pickle round trip keeps them | leave them out of `__reduce__` |
| an experimental estimate on a learned rule | named, alone and with a level fault; left out beside a width | drop `estimate` |
| cited cells | every cell of every cited study exists and passed; a rule names .95 exactly when all its `default_level_coverage` cells are cited and passed; a rule that keeps only .975 may still cite its `upper_level_coverage` cells; a pending study adds its limit | a red, a missing and a misspelt cell in the second study |
| cited cells lie inside their row | the committed configurations, and a fresh draw per cell at the shipped code | put `cde_z1` back |
| `rr[V=2]` | a sparse-arm stratum stays descriptive (`test_a_fresh_study_fit_reads_its_own_evalue_row[E3]`, whose branch changes) | put it back |
| strength of the SG rows | licensed at .0305 and .274; descriptive just above, and for a robustness value past the cap | drop `strength_max` |
| tilt text | byte-identical before and after the refactor | |
| `level=0.5` | `ValueError` that names `(0.5, 1)` | |
| no number changes | every estimate, limit and E-value of these fits equals main's | |

Twenty test modules read `row.study` by position (`grep -lE "row\.study|item\.study" tests/unit/*.py`); each moves to the
record it means. `test_omitted_variable_part_g.py`, `test_a_registered_row_licenses_exactly_its_configuration`, uses a small fit
that is wide. It gets a narrower fit, not a weaker assertion. `test_the_estimate_cap_leaves_...` builds a label with no `reason`, which would read as an unread width. Give its stub an
empty reason; its claim does not change. The tests that assert a license at an unmeasured strength on an SG rule, and
the tutorials that print one, are updated and listed in the PR body.

## 5. Study D: `ovb-limit-default-level`

**Question.** Does each one-sided limit that `omitted_variable_bounds` reports, by the rule it ships, cover its bound at
the default level .95, at the default strengths and at the measured ones?

- **Laws and fits.** The declared fits of O1 to O5 (`ovb_limit_coverage.fit`) and S1 to S7
  (`_learned_rule_ovb_limits_law.fit`), imported and not copied, at n = 2,000. Learners are those studies' own.
- **Rows.** 44 gated ends: 18 from O1 to O5 and 26 from S1 to S7. Each is read at two strengths, (.03, .03, 1) and
  (.3, .2, 1). The two ends of O2 `cde_z1` are read as diagnostics with no verdict, because the package refuses that estimate's
  interval on almost every draw.
- **Statistic.** Whether the package's own `ci_lower` or `ci_upper` covers its end's target. Targets are those of the two
  studies: the closed-form end for O, and the fold-norm end for S. Coverage of the exact end is a diagnostic for S.
- **In scope.** Every draw records its estimate's inference status and whether the row covers it, apart from the level and the
  strength, since step 3 of section 8 is what adds them. Each gated cell needs a share of at least .90 inside its row, by the
  99% lower end. The share is over the draws whose limit was reported, because a refused limit licenses nothing and has its own
  gate. At main the shares of the O cells are .965 to 1.0 over 200 draws, and those of the S cells .96 to 1.0 in the review's smaller samples. The gates read all reported limits, and the
  coverage of the draws inside the row is published beside them.
- **Refusals.** S5 at z = 0 refuses about 5% of its limits. Coverage reads the reported limits, and the refusal rate is
  published and gated at the existing bounds (.12 for S5, .015 elsewhere).

| family | role | what must hold (99% exact intervals of one-sided coverage) |
| --- | --- | --- |
| `default_level_coverage`, 88 cells | positive | the limit at .95: interval inside [.92, .98], the registered band for a nominal .95 |
| `upper_level_coverage`, 88 cells | positive | the limit at .975: lower end at least .955 |
| `level_control`, 44 cells at (.3, .2) | control | the limit read at `level=0.85`: upper end under .92, so it fails both gates above |
| `wide_level_control`, 44 cells at (.3, .2) | control | the limit read at `level=0.995`: lower end over .98, so it fails the first gate |

The controls target the fault of this row: a study that does not see which level it reads. Neither has the level that was
confused, and a .975 limit read as .95 would pass the first gate in most single cells. Two checks close that, with no
added draws. In each of the 88 cells, the share covered at .975 minus the share covered at .95, paired by draw, has a 99% lower
end above zero (.019 to .033 in the stored draws). And a harness test holds the limit stored under each level equal to
the package's call at that level, with a mutation that passes .975 for .95. The scale, mask and fold
controls stay with the two existing studies. The .975 gate gets easier with more draws, as the other margins do. At 16,000 it
rejects a true coverage of .95 with probability 1.000 and of .955 with .995. These rules need their own `PROPERTY_RULES`
entries: the shared coverage rule has no band for a one-sided limit and no control above a ceiling.

**Size.** 20,000 draws per cell on fresh seeds. Pass probabilities use the 4,000 stored draws per cell as a pilot
([evidence/size.py](evidence/size.py), predictive under a uniform prior):

| draws | lowest cell at .95 | 88 at .95 | 88 at .975 | each control family | all four |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 16,000 | .983 | .967 | .993 | 1.000 | .960 |
| **20,000** | **.990** | **.979** | **.997** | **1.000** | **.976** |

The lowest cell is the upper end of S7 (.935 in the pilot, bias -.10 SD). The squares assume that the weaker strength
behaves like the stronger one. The design test computes the joint probability over these families, the primary phase, the
refusal gate, the paired check and the in-scope share, and holds it to at least .90. The added gates have wide margins: stored SE ratios are
.96 to 1.02 against a .80 to 1.20 screen, and S5 refuses 5.2% against 12%.

**Amended after the pilot (2026-12-23), size unchanged.** The table above assumes normal limits. The shipped limits follow the
interval rule of their estimate, and the logit rule of a value brings its upper limit closer where the estimate is low. With the real rules
and the 400-draw pilot, the joint probability at 20,000 draws was about .7, because 4,000 stored draws leave the coverage
of S7's upper end (.929 at .95 and .961 at .975, measured strength) too uncertain. So the pilot was extended to 8,000 draws of S7 and 4,000 of
S5, on seeds of its own. S7's upper end covered .935 and .965 there. Pooled, the joint probability is **.978** (design test) and .981
([design review](design-review.md), keeping the dependence between cells). No gate, draw count or law moved. S7 `optimal` upper
(.933) and S5 `z0` upper (.938) are expected to pass below .95, and the declaration says how such a pass is reported.

**Primary phase.** 4,000 draws per gated end outside S5, at the default strengths, under the shared performance tests. A row
holds both .975 limits about **one end's center**, as `EndReading.interval` does. The far side is not a package output, and
the page says so. The default strength has no such record now.

**Before the declaration.** A pilot of 400 draws per cell reads both strengths on the same draws, on seeds outside the declared
streams and the existing studies'. Read the paired change in standardized bias and in SE ratio, not coverage, whose error is
.011 there. The reviewer's 480 draws of S7 put the change near -.02 SD. Shift each cell's stored coverage by it, recompute the
joint probability, and raise the draws if it is under .90. Never widen a band.

**Red cells, declared now.** Diagnose every red cell first. The guide's finite-sample reading needs an interval that reaches
.95, and no red `default_level_coverage` cell can have one at this size, so every red cell is a defect suspect. The page
reports its standardized bias and SE ratio, and says whether they explain the coverage. The rule names .975 only, for every
estimand of the rule, until a fix and a fresh declaration pass. No reading of a red restores the license. A red
`upper_level_coverage` cell removes the rule's .975 as well, because the registered study gated the pair and not the
side; a row with no level is deleted. A red control or paired check is a harness defect. A cell under its in-scope share is a design defect,
and its rule gains nothing from the study.

**Cost.** About 40 CPU-hours, measured in the second review on a few draws per cell: 31 for the S cells (fit, truth refits
and six bound calls: .95 and .975 at two strengths, .85 and .995 at one), 5 for the O cells and 4 for the primary phase. Two
4-core cloud runners, one for S3 and S5 and one for the rest, need 5 to 6 hours. Each smokes its rate first and rebalances the
cells. Do not cut draws. No comparator: no maintained implementation computes these bounds.

**Rows kept.** One row per draw, end and strength, with one coverage flag per level: 46 ends x 2 x 20,000 = 1.84 million
rows. The summary expands them into the four families. At the 21 bytes a row of the learned-rule study this is about 39 MB,
under the 77 MB of the largest replicate file. A smoke checks it.
## 6. Plots and assessment

No new estimator, engine, target, estimand, result class or support key. New values: `Resolution.causes`,
`LimitCauses`, `VerdictEvidence.studies`, and two note codes, `limits_descriptive_width` and
`limits_descriptive_strength` (warnings, so the figures print them). Refutation, validation and the other sensitivity
operations read none of these. The table in section 3 answers for each reader. No new sweep kind and no new plot matrix entry.

## 7. Docs

- `docs/technical-reference/inference.md`, "Other intervals": delete the sentences that say the omitted-variable and
  E-value limits do not read the width, and state the rule, which now covers the plain bound. Leave the `LTMLE` sentence to X237 Part B.
- `docs/technical-reference/validation-methods.md`: the `ovb_limit`, `evalue_limit` and `msm_bound_limit` sections gain
  the level, its meaning and the SG strength cap. The sentence "The shipped bound asks the registry nothing" becomes: its
  limits read only the width, and carry no reading of their level. The rows' tables lose `cde_z1` and `rr[V=2]`.
- `docs/user-guide/sensitivity.md`: what a descriptive limit means at another level.
- `docs/technical-reference/method-evidence/`: a page for study D, its entry in the index and the validation grid, and a
  sentence on each existing limit page that says which level and side it measured, and which cell its row no longer cites.
- `docs/api/sensitivity-validation.md` and the docstrings of `level=`, `limit_reading` and `robustness_value`.
- `docs/technical-reference/evidence.md`, `tests/tiers.py`, `tests/docs_map.py` and `tests/ci-budget.json` for new modules.
- Notebooks: check the prose of `msm-projections.ipynb` against the new reasons. Re-run only those whose printed license changes. Find them by running the tutorial semantics tests.

The roadmap has no X321 section, so nothing leaves it.

## 8. Order and dependencies

1. A, B, C, E with their tests, with `_OVB_LEVELS` at .975 for every rule.
2. Implementation review. Study D module, design test, pilot, declaration, design review.
3. Run D on two cloud runners. Register it, and add .95 to `_OVB_LEVELS` for each rule that passed.
4. Docs review, then one PR.

If the study is held up for more than two days, step 1 merges alone, because a wrong license is worse than a missing one.
Nothing blocks the start. **Overlap with X237 Part B** (`claude/project-thread-2p7gdd`): it edits the same width clause
and adds events to it. Whichever lands second merges main and keeps both. When Part B lands, in-sample `LTMLE` labels
state their width, and `cap_width` then covers the `time_to_event` row with no further code.

## 9. Open questions

| question | recommended answer |
| --- | --- |
| Should .90 or .99 be measured too? | No. Neither is a default. They read descriptive, and the text says which levels are covered |
| Should the marginal and E-value studies get a one-sided reading? | No. Both report two-sided intervals at .95, and that is what their cells gated |
| Does the width rule reach the plain bound? | Yes. The fault is the same, and the docs' warning goes only if the code replaces it |
| Does an unread width withdraw a license, or only a width past the limit? | Both, as for the tilt: no study covers a design that nobody could count |
