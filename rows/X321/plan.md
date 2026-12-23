# X321 plan: license a sensitivity limit only where its study measured it

Rev 1, 2026-12-23

Code is cited at cleverly-tmle main `6a08da3d`. Short names: `interp` is `src/cleverly/validation/_interpretation.py`,
`ovb` is `src/cleverly/sensitivity/omitted_variable.py`, `summ` is `src/cleverly/sensitivity/_summaries.py`.

## 0. What was rechecked, and sources

[evidence/repro.py](evidence/repro.py) was run at `6a08da3d`. The scope's findings hold, and three more came up.

| # | finding | evidence |
| --- | --- | --- |
| 1 | No level reaches the registry. `msm_bound_limit`, `ovb_limit` and `evalue_limit` read licensed at every level tried | MSM (SH2) and `ovb_limit` (O1 `ate`, S1) at .80 to .999; E-value `rr[V=1]` at `alpha_sig` .2, .1, .05, .01 |
| 2 | An in-sample outcome model past the width limit keeps its license | missing outcomes, n = 4,000: 35 columns (.021 per row) and 135 (.080): `ate` is experimental, `ovb_limit` is licensed, and the short summary does not name the width. `rr[V=1]` at the same widths: `evalue_limit` is licensed |
| 3 | **Both** families of `ovb_limit` rows measured .975, not only the learned-rule rows. The SG cells (O1 to O5) read each end at plus or minus 1.96 SE (`tests/studies/ovb_limit_coverage.py:66`, `:389`), and the package default is one-sided .95 | reading |
| 4 | The SG rows bound no strength (`_sg_scope`, `interp:2716`), so a limit at cf_y = cf_d = .9 and a robustness value far past the measured strength read licensed. The learned-rule rows and the SH rows bound theirs | `ovb_limit` on O1, O2 (z = 0), O3, O4, O5 at cf .9 |
| 5 | `omitted_variable_bounds(level=0.5)` is documented as valid (`ovb:3498`, `[0.5, 1)`) and raises `alpha must lie in (0, 1); got 1.0` from the interval code | run on O1 and S1 |
| 6 | The combined report prints the confidence-limit robustness value and never says that it is descriptive (`_robustness_item`, `src/cleverly/assessment.py:5773`) | reading |

What each cited cell measured:

| rows | level measured | sides |
| --- | --- | --- |
| `msm_bound_limit` (SH1, SH2) | .95 | two-sided about each end (`tests/studies/marginal_bound_coverage.py:59`) |
| `evalue_limit` (E3, E4) | .95 | two-sided: the reported risk-ratio interval |
| `ovb_limit`, O1 to O5 | .975 | each one-sided limit is one end of a two-sided 95% interval. The gate reads the pair, not each side |
| `ovb_limit`, S1 to S7 | .975 | the same. One-sided coverage was published with no verdict |

Theory: pointwise limits of a bound at a fixed strength are Theorem 4 of Chernozhukov, Cinelli, Newey, Sharma and
Syrgkanis (2026), as `rows/X11/plan-n2.md` section 0 records it from a first-hand read. This row adds no theory.

## 1. Scope

- **A. Level.** Each row names the levels its cells measured. Another level reads descriptive.
- **B. Width.** An estimate whose support label states a width past the limit, or an unread one, licenses no
  `ovb_limit` or `evalue_limit`.
- **C. Strength of the SG rows** (finding 4). Same cap as the learned-rule rows, .274.
- **D. A registered study at the default level.** It decides whether `ovb_limit` rows also name .95.
- **E. Two small repairs:** findings 5 and 6.

Out of scope: any number the package prints; other levels (.90, .99), which stay descriptive; the longitudinal width,
which X237 Part B owns; `reassignment`, which has no level.

### Decision: the default level of the omitted-variable bound

Binding every `ovb_limit` row to .975 alone would make the default output descriptive. Three options:

| option | verdict |
| --- | --- |
| name .975 only | true, but the default output loses a license that a study can test in hours |
| recompute .95 coverage from the stored draws | rejected as the license. The stored rows hold a center and an SE, and the shipped limits follow MOVER or a range-logit rule, which moves a .95 limit by up to .085 SE (O1 `ey1`). The reading would also be chosen after the draws were seen |
| **a new registered study on fresh seeds, declared first, of the shipped limits at the default level** | **chosen.** One fit gives every limit, so it costs about 12 CPU-hours |

A row names .95 only when its cells pass (section 5). A row whose cells do not pass names .975 alone, and its default
output is then descriptive. The default level does not change. The stored draws serve as the pilot.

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
   `_OVB_LEVELS`, keyed by rule, so that one red cell changes one entry.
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
5. **Apply it.** In `ovb:_limit_reading`, before `cap_by_estimate`, with the bounded estimate's label. In
   `evalue.py:_limit_reading`, with the label the report carries (the combined one, so a baseline or a second
   risk past its limit counts). `msm_bound_limit` and the learned-rule rows cover cross-fitted fits only, and a
   cross-fitted fit's label never states a width, so nothing changes there. Do not widen `cap_by_estimate`: the O2, O4
   and O5 estimates read experimental for other reasons, and their rows measured the limits themselves
   (`test_the_estimate_cap_leaves_the_shipped_intermediate_row_licensed`).
6. **Say why.** `Resolution` gains `causes: LimitCauses | None`: `levels`, the measured levels when the level is the
   fault, and `width`, a `WidthFault`. One function, `limit_causes(instrument, rule, fit, support)`, finds a row that
   covers the fit apart from its level (as `studied_tilts` does, `interp:3832`) and returns every cause that holds. With
   no such row, `causes` is `None` and the present generic text stands. Both causes print when both hold.
   `RobustnessValue` (a dict) gets the causes as an attribute, not a key.
7. **Every reader:**

| place | today | after |
| --- | --- | --- |
| `SensitivityBounds`, `EValue`, `MarginalSensitivityRow`, `robustness_value()` | licensed | `limit_licensed` false, and the sentence names the level or the width |
| short summary: `bounds_summary` (`summ:437`), robustness (`summ:576`), `evalue` (`summ:1018`), marginal (`summ:1200`) | generic note or none | `limits_descriptive_level`, and a new `limits_descriptive_width`, through one helper that all four call |
| full summary, "Evidence for ..." | the row's sentence | the sentence of the cap |
| figures: E-value notes (`plotting/_evalue.py:167`), marginal warnings (`plotting/_sensitivity.py:68`) | read the summary | no code change; tests added |
| omitted-confounding contour | draws no limit | unchanged |
| combined report: `_evalue_item` (`assessment.py:5955`) | "no coverage evidence covers this configuration" | the cause |
| combined report: `_robustness_item` (`:5773`) | nothing (finding 6) | the cause, or the generic clause |
| combined report: `_omitted_item`, `_marginal_item` | print no limit | unchanged |

   `limits_descriptive_level` (`_summary/vocabulary.py:4941`) says "measured 95% intervals only". Add a slot so that the
   omitted-variable bound says "one-sided 95% and 97.5% limits". On a marginal grid at an unmeasured level, print the
   level note once and not the gamma note, because no gamma is licensed.
8. **Row sentences.** The SG and learned-rule sentences say "The 95% limits". They name the one-sided levels in
   `_OVB_LEVELS` and the two measured strengths. The learned-rule sentence drops "at zero strength the limits are the
   estimate's own interval" once .0305 is measured.
9. **Citing study D.** `VerdictEvidence` gains `also: tuple[str, ...] = ()`, a second study's id and cells, checked by
   the same tests as `study`. The first study keeps its gates on the SE ratio, the components and the event floors.
10. **`level=0.5`** (finding 5): `_one_sided_quantile` accepts `(0.5, 1)` and says so in its error and in both
    docstrings. At .5 the one-sided limit is the bound itself, which the result already prints.

## 4. Tests

Every positive case has a control that fails without the rule. New cases join the registry test of each instrument.

| rule | witness | mutation control |
| --- | --- | --- |
| level, each instrument | licensed at each named level, and at `1 - 0.05`; descriptive at .90 and .99 (and .80 for `ovb_limit`), with the level in the sentence, both summaries, the figure notes and the combined report | drop `levels` from the rows; drop `level` from the configuration in each `_limit_reading` |
| each row's levels equal the levels its cells ran | read from the studies' constants, not typed again | add an unmeasured level to a row |
| width, `ovb_limit` and `evalue_limit` | the two fits of finding 2: past the limit, descriptive with the width named in every reader; degree 2, licensed | replace `cap_width` with the identity |
| unread width | a learner whose columns cannot be counted | treat `"unread"` as `None` |
| cross-fitted fit with the same wide learner | its reading does not mention a width | |
| both faults at once | both causes print | return after the first cause |
| strength of the SG rows | licensed at .0305 and .274; descriptive just above, and for a robustness value past the cap | drop `strength_max` |
| tilt text | byte-identical before and after the refactor | |
| `level=0.5` | `ValueError` that names `(0.5, 1)` | |
| no number changes | every estimate, limit and E-value of these fits equals main's | |

`test_the_estimate_cap_leaves_...` builds a label with no `reason`, which would read as an unread width. Give its stub an
empty reason; its claim does not change. The tests that assert a license at an unmeasured strength on an SG rule, and
the tutorials that print one, are updated and listed in the PR body.

## 5. Study D: `ovb-limit-default-level`

**Question.** Does each one-sided limit that `omitted_variable_bounds` reports, by the rule it ships, cover its bound at
the default level .95, at the default strengths and at the measured ones?

- **Laws and fits.** The declared fits of O1 to O5 (`ovb_limit_coverage.fit`) and S1 to S7
  (`_learned_rule_ovb_limits_law.fit`), imported and not copied, at n = 2,000. Learners are those studies' own.
- **Rows.** 46 ends: 20 from O1 to O5, 26 from S1 to S7. Each is read at two strengths, (.03, .03, 1) and (.3, .2, 1).
- **Statistic.** Whether the package's own `ci_lower` or `ci_upper` covers its end's target, at `level=0.95` and at
  `level=0.975`. Targets are those of the two studies: the closed-form end for O, and the fold-norm end for S.
  Coverage of the exact end is a diagnostic for S.
- **Refusals.** S5 at z = 0 refuses about 5% of its limits. Coverage reads the reported limits, and the refusal rate is
  published and gated at the existing bounds (.12 for S5, .015 elsewhere).

| family | role | what must hold |
| --- | --- | --- |
| `default_level_coverage`, 92 cells | positive | the exact 99% interval of one-sided coverage at .95 lies in [.92, .98], the registered band for a nominal .95 |
| `upper_level_coverage`, 92 cells | positive | one-sided miss rate at .975 with a 99% lower end at most .040, the registered one-sided rule |
| `level_control`, 46 cells at (.3, .2) | control | the limit read at `level=0.90`, held to the .95 band, must fall below it: 99% upper end under .92 |
| `wide_level_control`, 46 cells at (.3, .2) | control | the limit read at `level=0.995`, held to the .95 band, must rise above it: 99% lower end over .98 |

The controls target the fault of this row: a study that does not see which level it reads. The scale, mask and fold
controls stay with the two existing studies.

**Size.** 16,000 draws per cell on fresh seeds. From the 4,000 stored draws per cell as a pilot
([evidence/size.py](evidence/size.py), predictive under a uniform prior):

| draws | lowest cell at .95 | all 92 at .95 | all 92 at .975 |
| ---: | ---: | ---: | ---: |
| 10,000 | .957 | .914 | 1.000 |
| **16,000** | **.983** | **.967** | **1.000** |
| 20,000 | .990 | .979 | 1.000 |

The squared product assumes that the weaker strength behaves like the stronger one, which the pilot below checks. The
lowest cell is the upper end of S7 (.935 in the pilot, bias -.10 SD). At 16,000 the `level_control` fails its band
with probability over .999 at a true coverage of .905, and the .975 rule finds a true .950 with probability .9998 and a
true .955 with .71.

**Primary phase.** 4,000 draws per cell, S5 excluded as in its own study, at the default strengths: the pair of .975
limits as a two-sided 95% interval, under the shared performance tests. This strength has no such record now.

**Before the declaration.** A pilot of 400 draws per cell at (.03, .03, 1), on seeds outside both the declared streams
and the existing studies'. If it puts the joint pass probability under .90, raise the draws. Never widen a band.

**Red cells, declared now.** Diagnose first. A red `default_level_coverage` cell is a finite-sample red only when its
99% interval contains .95 and no defect is found. Any other red cell is a defect suspect. In both cases the row of that
rule names .975 only, for every estimand of the rule, until a fix and a fresh declaration pass. A red
`upper_level_coverage` cell removes the rule's .975 as well, because the registered study gated the pair and not the
side. A red control is a harness defect.

**Cost.** Measured here on one core: .28 s for one draw of all five O cells and 1.49 s for all seven S cells. With the
S targets' refits (assumed 30% more), 20,000 draws take about 12 CPU-hours, or 3 to 4 hours on one 4-core cloud
runner. The runner smokes the rate first. No comparator: no maintained implementation computes these bounds.

**Rows kept.** 2.2 million, about 45 MB of parquet at the size per row of the learned-rule study. The largest file in
the repository is 58 MB. If a smoke projects over 55 MB, store the control rows as one flag column on the positive rows.

## 6. Plots and assessment

No new estimator, engine, target, estimand, result class or support key. New values: `Resolution.causes`,
`LimitCauses`, `VerdictEvidence.also`, and one note code, `limits_descriptive_width` (a warning, so the figures print
it). Refutation, validation and the other sensitivity operations read none of these. The table in section 3 answers for
each reader. No new sweep kind and no new plot matrix entry.

## 7. Docs

- `docs/technical-reference/inference.md`, "Other intervals": delete the sentences that say the omitted-variable and
  E-value limits do not read the width, and state the rule. Leave the `LTMLE` sentence to X237 Part B.
- `docs/technical-reference/validation-methods.md`: the `ovb_limit`, `evalue_limit` and `msm_bound_limit` sections gain
  the level, its meaning and the SG strength cap.
- `docs/user-guide/sensitivity.md`: what a descriptive limit means at another level.
- `docs/technical-reference/method-evidence/`: a page for study D, its entry in the index and the validation grid, and a
  sentence on each of the two existing pages that says which level and side it measured.
- `docs/api/sensitivity-validation.md` and the docstrings of `level=`, `limit_reading` and `robustness_value`.
- Notebooks: re-run only those whose printed license changes. Find them by running the tutorial semantics tests.

The roadmap has no X321 section, so nothing leaves it.

## 8. Order and dependencies

1. A, B, C, E with their tests, with `_OVB_LEVELS` at .975 for every rule.
2. Implementation review. Study D module, design test, pilot, declaration, design review.
3. Run D in one cloud runner. Register it, and add .95 to `_OVB_LEVELS` for each rule that passed.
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
| Does an unread width withdraw a license, or only a width past the limit? | Both, as for the tilt: no study covers a design that nobody could count |
