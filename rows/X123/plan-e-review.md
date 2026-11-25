# X123 part (e) plan review (plan-e.md rev 1)

**Verdict: amend then implement.** Blockers 0, majors 2, minors 4, nits 2.

Code read at cleverly-tmle `d30703e` (`git log --oneline -1` prints
`d30703e Merge pull request #750 ...`). No repository file was edited.

The theory is right: the curve, its fold below the null, the per-arm slice, the guard and the
"no study" call all check out. Two things need fixing first. The per-kind matrix test the plan
specifies fails on four kinds whose E-value is a `CandidateReports`, which the plan does not
answer. The figure's title and key also say "explains" where the bound only supports "could
explain".

## Verified plan claims

| plan claim | where checked | result |
| --- | --- | --- |
| `evalue_from_rr` L195-L210, folds `rr < 1` to `1/rr` (L207-L208) | `evalue.py:195-210` | holds |
| `_evalue_for_limit` L213-L234; limit E-value 1 when the limit crosses the null | `evalue.py:213-234` | holds |
| `EValue` L237-L372, `summary` L348-L364 | `evalue.py:237-372` (class at 238, `summary` 348, `__repr__` 366) | holds |
| side rule L1092-L1093, per-arm root L1094-L1105 | `evalue.py:1092-1105` | holds; the root is applied after the branch's conversion, to both the ratio and the limit |
| `_limit_reading` L1127-L1152 appends `_LINEAR_REMAINDER_NOTE` (L166-L170) at L1146-L1151 | `evalue.py:166-170, 1127-1152` | holds |
| summary scale wording L903, side L910 | `_summaries.py:903, 910` | holds |
| `confounding` dispatch L1308-L1394, docstring L1310-L1383, `__all__` L1397, constant-grid refusal L549-L555 (`INVALID_DECLARATION`) | `_confounding.py` | holds |
| `_header(ax, title, subtitle, share)` wraps the subtitle and calls `_core.header` | `_confounding.py:374-375` | holds |
| `_core.labelled` L145, `figure_for` L380, `header` L501, `add_notes`/`notes` L616/L638, `level_text` L1445 | `_core.py` | holds |
| `.plot()` convention, `SensitivityContour.plot` L353, `MissingnessTilt.plot` L526, `marginal.py` L302, `simulated_confounding.py` L750 | grep `def plot` | holds |
| `PLOTS` L77-L88, `OTHER_INPUTS` L91-L99, `NOT_FITS` L490-L503, per-kind no-crash test L1235, module-table test L1271 | `test_plotting_result_matrix.py` | holds |
| `NOT_FITS["SimulatedConfoundingResult"]` says "sensitivity() draws it", which is wrong | `_sensitivity.py:573-579` dispatches only `TruncationCurve`, `MarginalSensitivityBounds`, `MissingnessTilt` | holds: the wording is wrong |
| `Kind` L2495, `_BOUND` L2574, `KINDS` L2581, `sweep_arguments` L3002 | `_capability_sweep_support.py` | holds |
| "Every such kind reports an E-value above 1 today" | probe 1 below | **false for 4 of 35 kinds** (finding 1) |
| ATE probe: `EValue(ate, point=3.07, limit=2.67)`, notes `sensitivity_assumption`, `approximate_scale` | probe 2 | holds (rr 1.8346, ci (1.6406, 2.0513)); the negated twin gives rr 0.5451, the same E-values |
| CDE probe: `EValue(rr, point=2.32, limit=1.72, experimental)`, per-arm, descriptive, `sqrt(RR) = 1.4788` | probe 3 | holds at level `Z = 0.0`; `fit_cde` returns a `TMLEResultSet` keyed by level (finding 6) |
| guard is exact on shipped objects | probe 3 | `evalue_from_rr(sqrt(rr)) - point = 0.0` and the same for the limit |
| curve algebra: `B = t` gives `y = t(x-1)/(x-t)`, diagonal at `t + sqrt(t(t-1))`, `y = M` at `x = t(M-1)/(M-t)` | by hand | holds |
| `(3, 4)` on the RR-2 curve, E-value 3.414 (`validation-methods.md` L2444-L2445) | doc L2444; probe 3 prints `3.414213562373095 2.0` | holds |
| `SKEWED_LAW` at `test_evalue_part_g.py` L129, ratio 7.07, associations 5, 9, 9 | file L127; probe 3 | ratio 7.0690, `sqrt` 2.6588, `B(9,9) = 4.7647`; line is L127, not L129 |
| per-arm source: Ding and VanderWeele (2016), eAppendix Prop. A.2; `validation-methods.md` L2520-L2545 | doc L2520-L2560; `references.md` L2125-L2133 records the first-hand read of Result 1, Eq. (1) and Prop. A.2 | holds |
| `plots.ipynb` cells `setup` (imports `_core`), `evalue` (`partner_strength`, hand-drawn curve), `evalue-reading` ("The notebook draws this figure itself."); callback `_check_evalue` L89-L108 | notebook JSON; `tutorial_semantics/plots.py:89-108` | holds; `_core` is used only by the `evalue` cell's `_core.header` |
| docs anchors: `api/plotting.md` L61-L64, `results-assessment.md` L573-L582, `example-notebooks.md` L288-L291 | files | holds |

## Checks

1. Code claims: all hold except the "above 1 on every kind" claim (finding 1) and two line or
   fixture slips (finding 6).
2. Theory: no finding. No estimand, influence curve or remainder is new. The figure draws level
   sets of Ding and VanderWeele's bounding factor at the stored ratio and limit, so the
   linear-remainder audit does not apply. The audit lists E-values as consumers of DR-TMLE
   intervals (`guide/linear-remainder-audit.md`, verdict table). The plan copies
   `limit_reading.sentence` into the notes, which carries the linear-remainder sentence. Probe 4
   confirms that real fits carry it. The per-arm slice is exact under its stated restriction.
   Findings 2 and 4 are about labels.
3. Sources: no finding. Result 1, Eq. (1) and Prop. A.2 are what `references.md` records as read
   first-hand. The plan does not cite VanderWeele and Ding (2017) or Mathur et al. (2018) for the
   figure, which is right.
4. Scope: no finding beyond finding 1. The refusals are explicit, and no approximation is
   substituted.
5. Tests: every component that can vanish at the truth has a positive witness. The per-arm root
   has witness 3, the fold has witness 4, the side of the limit has the negated fit, and the
   omitted limit curve has the null-limit case. The mutation controls are mis-specified
   (finding 3).
6. Studies: no finding. No estimator, interval or coverage claim is added, and the limit curve
   inherits the existing `limit_reading`.
7. Plots and assessment: finding 1. The rest of the table matches the code: `confounding` is not
   in `PLOTS`, and no fit or `KINDS` entry changes.
8. Docs: no finding. Running `grep -rln "plotting.confounding|confounding()|\`confounding\`"`
   over `docs/` and `tests/` finds no other reader page that lists what `confounding` takes,
   beyond the plan's pages and old release notes. `api/sensitivity-validation.md` autosummarizes
   `EValue`, so `plot` documents itself. One test pins the `TypeError` prefix (nit 2).
9. Open questions: answered at the end.

## Findings

### 1. major: the per-kind test fails on the variable-importance kinds, and the plot has no answer for them

Evidence: probe 1. Of the 35 `KINDS` whose `must_run` holds `"evalue"`, 31 return an `EValue`
with a point above 1. The four `variable_importance*` kinds return a `CandidateReports`.
`result.sensitivity.evalue()` on them raises
`AttributeError 'CandidateReports' object has no attribute 'point'` when it is read as an
`EValue`. So `confounding(...)` on that return value hits the generic `TypeError`, and the planned
test, pinned "draws" with "a refusal or crash fails with the kind", fails on those four kinds. The
plan's section 6 table does not cover this result type. A precedent exists:
`_diagnostics.py:1010-1028` (`_refuse_unread`) refuses `VariableImportanceResult` and
`CandidateReports` with `RefusalReason.API_REDIRECTION` and the alternative
`result.fits[candidate]`.

Remediation: choose one route and pin it in section 6 and in the test.
(a) `confounding(CandidateReports)` whose reports are E-values raises `CapabilityError`
(`API_REDIRECTION`), with the alternative ``confounding(reports[candidate])`` or
``reports[candidate].plot()``. Then pin that refusal for the four kinds and draw each
candidate's `EValue` in the same test. (b) Make the test iterate the candidates. Option (a) is
recommended because it gives an explicit answer instead of a bare `TypeError`. Also correct the
"every such kind reports an E-value above 1" sentence.

### 2. major: the title and key say "explains" where the bound supports only "could explain"

Evidence: the plan's title is `Confounding that explains the estimate away`, and its key entries
are "Explains the estimate away" and "Moves the 95% limit to the null". Result 1 gives a
necessary condition: with `B < r*`, confounding cannot explain `r*` away. A pair on the curve is
the weakest that *could*. The plan's own note and Q4 say "may", and the package's own text says
"could explain the estimate away" (`vocabulary.py` `assumption_evalue`; the notebook reading says
"could explain it away"). A figure label that states the stronger claim is a false statistical
statement on every figure.

Remediation: use a title such as `Confounding that could explain the estimate away` (48
characters, within `SHORT_TITLE = 50`; check the length) or `How strong hidden confounding would
need to be`. Use key entries "Could explain the estimate away" and "Could move the 95% limit to
the null". Update the callback's title assertion to match.

### 3. minor: the mutation controls patch the function that holds the guard

Evidence: section 3 puts the guard inside `_thresholds`. Section 4 then monkeypatches
`_thresholds` to drop the root or the fold and expects the guard's `ValueError`. A replacement
`_thresholds` replaces the guard too, so the control either never refuses or checks the test's
copy of the guard. The positive witnesses 3 and 4 still cover the components, so no gate passes
for the wrong reason, but the controls as written test nothing in the code.

Remediation: split the fold (`_thresholds`) from the check (`_check_consistent(data, t,
t_limit)`), and monkeypatch only the fold. Alternatively, drop these controls and rely on the
witnesses plus the `replace(point=...)` guard tests.

### 4. minor: the per-arm axis words and note do not define "treatment association"

Evidence: a per-arm "treatment association" is the cell ratio `sup_u P(u | A=a, Z=z, W) /
P(u | W)`, or its reciprocal for the control arm, which mixes the association with A and with Z
(`evalue.py:118-124`; `validation-methods.md` L2527-L2532). The summary's `per_arm_conditions`
note omits this (`vocabulary.py:4192-4197`), and the plan's per-arm curve note omits it too. A
reader would take the x axis for the ordinary `RR_EU`.

Remediation: add one sentence to the per-arm curve note: "Each arm's treatment association is
the cell ratio sup_u P(u | A = a, Z = z, W) / P(u | W) (its reciprocal for the comparison arm),
which mixes the confounder's association with the treatment and with the intermediate."

### 5. minor: inputs the refusals do not catch

Evidence: the `max_strength` refusal tests "at or below the E-value". `nan` passes that
comparison and reaches `set_xlim(1, nan)`, and `inf` makes the first vertex `nan`. A finite
point with a `nan` limit (an edited object) gets the "interval already reaches the null" note,
which is false.

Remediation: refuse unless `math.isfinite(M) and M > point`, with the same message. Refuse a
`nan` limit with the mismatch `ValueError`, or give it its own note.

### 6. minor: test fixture details

Evidence and remediation:
- `fit_cde(...)` returns a `TMLEResultSet` keyed by level (`_direct_effect_support.py:37-45`;
  probe 3 prints `TMLEResultSet [0.0, 1.0]`). Write `fit_cde(...)[0.0]`, which is the level
  that gives 2.32 and 1.72.
- `SKEWED_LAW` is at L127, not L129.
- Real fits exist for the cases the plan builds with `replace`. Use them. The limit-at-null case
  occurs on the `constant_fold`, `cv_evaluation+constant_fold`, `drtmle+constant_pair`,
  `floor_mixed_tmle` and `few_clusters` kinds (limit 1; probe 1). The DR-TMLE
  linear-remainder sentence appears on `drtmle+constant_pair`, and on candidate `X1` of
  `variable_importance_drtmle`, which has a drawn limit of 1.653 (probe 4). The per-kind test
  should assert that no `GID_EVALUE_LIMIT` artist is drawn where `limit == 1`.
- Witness 2 ("passes through (3, 4)"): sampled vertices rarely hit `x = 3`. Interpolate between
  the drawn vertices with a stated tolerance, or evaluate the test's own partner formula at
  `x = 3` and check that the vertices bracket it.

### Nits

1. Keep the `sensitivity` import inside `_evalue.py`'s functions, and keep matplotlib out of
   module scope there, as `_confounding.py` does (`plotting/__init__.py` docstring: importing the
   module does not import matplotlib).
2. `tests/unit/test_projection_composition_operations.py:100` pins the prefix
   `"confounding() takes a SensitivityContour"`. The new text keeps that prefix, so nothing
   breaks, but list the file in section 4 so the implementer does not reword the start.

## Open questions

1. Dispatch through `confounding`: agree.
2. Draw the per-arm slice: agree, with the definition in finding 4.
3. No separate style for a descriptive limit: agree. `sensitivity()` and `forest` draw no
   descriptive style either (grep for `descriptive` finds no line style in `_sensitivity.py`),
   and the notes carry the warning and the sentence.
4. No shading: agree, for the plan's reason. The labels must follow it (finding 2).
5. Default range `max(3, ceil(2 * point))`: agree. The largest point across the sweep is 8.61
   (`continuous_survival+bootstrap`), which gives M = 18, still readable. The smallest is 1.14
   (`few_clusters`), which gives M = 3.
6. Do not cite the 2017 or 2018 papers for the figure: agree.

## Probes (commands and outputs)

Probe 1. The script `/tmp/claude-0/x123/scratch-e/kinds.py` was deleted after the run. It
builds every `KINDS` entry whose `must_run` holds `evalue`, calls
`r.sensitivity.evalue(**sweep_arguments(r, kind.arguments).get("evalue", {}))`, and prints the
fields. It was run as two processes, on even and odd indices, with
`PYTHONPATH=$PWD .venv/bin/python kinds.py {0,1}`. The first line counts the kinds,
`len(KINDS), len(evalue kinds)`. Output, abridged:

```text
148 35
ordinary EValue point=3.406 limit=3.05 rr=1.996 bf=single
per_arm+constant_fold EValue point=4.03 limit=2.613 rr=0.4347 bf=single
cv_evaluation+constant_fold EValue point=1.306 limit=1 rr=1.058 bf=single
floor_mixed_tmle EValue point=1.886 limit=1 rr=1.283 bf=single
constant_fold EValue point=1.306 limit=1 rr=1.058 bf=single
drtmle+constant_pair EValue point=1.846 limit=1 rr=1.266 bf=single
few_clusters EValue point=1.142 limit=1 rr=0.9845 bf=single
multi_arm EValue point=4.556 limit=3.969 rr=0.3908 bf=single args={'estimand': 'ate[low vs high]'}
continuous_survival+bootstrap EValue point=8.606 limit=3.449 rr=4.568 bf=single
variable_importance ERR AttributeError 'CandidateReports' object has no attribute 'point'
variable_importance_drtmle ERR AttributeError 'CandidateReports' object has no attribute 'point'
variable_importance_ctmle ERR AttributeError 'CandidateReports' object has no attribute 'point'
variable_importance_mixed ERR AttributeError 'CandidateReports' object has no attribute 'point'
```

The other 22 kinds print `EValue` with a point between 1.89 and 6.82. No kind has
`bias_factor="per_arm_product"`.

Probe 2. Ran `evalue(fit, "ate")` on the `make_linear_ate(n=300, seed=1)` fixture of
`test_plotting_confounding.py`, and on its negated twin:

```text
EValue(ate, point=3.07, limit=2.67) 1.8345809306057794 (1.6406331266516905, 2.0512592566517442) 3.0719597167244794 2.665837462194226 True mean difference ['sensitivity_assumption', 'approximate_scale']
EValue(ate, point=3.07, limit=2.67) 0.5450836119122854 (0.48750541734655856, 0.6095207903310256) ... (same)
```

Probe 3. Ran `evalue(fit_cde(binary_cde_frame(), ("ate","rr","or","ey1","ey0"))[lv], "rr")`:

```text
TMLEResultSet [0.0, 1.0]
0.0 EValue(rr, point=2.32, limit=1.72, experimental) 2.1868065060834465 (1.4665272726574716, 3.2608481166417587) per_arm_product True ...
  guard 0.0 0.0 1.4787854834570993
  notes [('warning', 'No validation study licenses the E-value of the li'), ('note', 'The estimate holds the intermediate fixed, ...'), ('note', 'It also assumes the confounder is a baseline varia'), ('note', 'No validation study covers this kind of fit. ...')]
skewed bias 7.06896551724138 2.658752624303619 4.764705882352941 4.758803312486588 13.61887452170139
rr2 3.414213562373095 2.0
```

Probe 4. Read `limit_reading.sentence` on real kinds:

```text
drtmle+constant_pair - EValue 1.846 1.0 True ... DR-TMLE with an estimated treatment mechanism has a remainder that is linear in the mechanism error, so its interval is descriptive here.
variable_importance_drtmle X1 EValue 2.59 1.653 True ... (same sentence)
variable_importance_drtmle X2 EValue 1.078 1.0 True ... (same sentence)
```
