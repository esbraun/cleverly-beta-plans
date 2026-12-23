# X286 plan review

**Verdict: amend, then implement.**

Read: plan rev 1 at plans commit `3fed3902`; cleverly-tmle `8777b6397e22`. Reviewed 2026-12-23.
Counts: 1 blocker, 4 majors, 5 minors, 0 nits.

The range [-1, 2], the 95% level and the per-gamma reading are the right correction. The tipping rule
is wrong, the summary design cannot do what it promises, the theory paragraph claims more than its
probe shows, and the claim about unedited tests is false.

Commands ran from `/home/user/cleverly-tmle` as `PYTHONPATH=. .venv/bin/python <script>`. The scratch
scripts were deleted, so each is described where its output is quoted.

## Verified plan claims

| claim | verdict |
| --- | --- |
| One reading per estimand, without gamma or level (`missingness.py:596-600`, `:637-700`) | true |
| `_tilt_rows` names both only in its sentence and cell ids (`_interpretation.py:2778`) | true |
| 1, 5, -2, the unsorted sweep and the default grid read licensed with no warning; `arm_gamma` reads descriptive | true: `probes/repro.py` prints `L2, True`, `()`, `[]`, `[]` for all five, and `('ate',)` for both directions |
| An 80% fit at gamma 1 reads licensed | true: `alpha_sig=0.2` gives level 0.8 and `descriptive == ()` |
| Study gammas -1, 1, 2 (`missingness_tilt_inference.py:126`), alpha 0.05 | true |
| Limits use `alpha_sig` (`_tilt_targeting.py:624`) | true |
| The curves in `drivers.py` are the influence curves | true: against a numerical Gateaux derivative on the quadrature law (7 targets, 2 weightings, 6 gammas, 3 random scores each) the largest gap is 3.2e-11 SD; the ATE SD equals `law.efficiency_sd` |
| Excess kurtosis stays at or below the anchors | true on a 0.01 grid, both weightings |
| Absolute skewness exceeds the anchors only for `att` and `par`, by under 5% | true: ratios 1.0448 (at 0.04) and 1.0196 (at 0.57), unweighted; none weighted |
| ATE excess kurtosis 8.9, 42 and 1,332 at 2, 3 and 5; `ey0` 12.6 at -1 and 13.3 at -2 | true |
| "The measured cells hold the worst cases of the range" | **false as written** (finding 2) |
| Learned-rule `ovb_limit` cells were read at 0.975 while the default is 0.95 | true: `_learned_rule_ovb_limits_law.py:126` and `:1107` pass `level=0.975`; the package default is 0.95 (`omitted_variable.py:3556`, `:4856`), one-sided |
| The sibling instruments resolve without the level | true: `marginal.py:1666`, `omitted_variable.py:1788`, `evalue.py:1391` |
| "A crossing inside [-1, 2] rests on licensed limits only" | **false** (finding 1) |
| The figure carries the notes "without a code change" | **false**, given the next sentence of the plan (finding 6) |
| "Every other registry test must pass unedited" | **false** (finding 4) |
| No open PR touches `missingness.py`, the tilt object or `_interpretation.py` | true for 1267, 1269, 1273, 1275, 1276, 1277, 1278 and 1279 |

## Findings

### 1. Blocker: a crossing between 1 and 2 depends on unlicensed limits below -1

`tipping_gamma` claims the detected crossing with the smallest `|gamma|`. `_first_crossing`
(`missingness.py:1618-1716`) searches outward on both sides, so a crossing at 1.85 also claims that no
limit crosses in [-1.85, -1), where every limit is descriptive. The plan's rule reads only the limit at
the crossing and would print that value with no qualification, which is this row's own defect.

Evidence: the in-sample study fit at n = 4,000, seed 48937, `tipping_gamma(r, "ate",
null_hypothesis=0.10, use_ci=True)`, recording the gammas passed to `_tilt_frame`. The result is 1.846,
and 3 evaluated gammas lie in [-1.846, -1).

Remediation: read the ends of the span the claim covers. For a crossing `g` the span is
`[max(lower, -|g|), min(upper, |g|)]`; for no crossing it is `[lower, upper]`. Say the limits outside
-1 to 2 are descriptive when either nonzero end is. Zero adds nothing, and a directed search stays
descriptive. Test with `search=(-8, 8)`: 0.5 and -0.9 licensed; 1.5 qualified; 1.5 with `search=(0, 8)`
licensed; -1.5 and 3 qualified; no crossing over (-1, 2) licensed and over the default qualified;
zero silent. The 1.5 pair is the control that fails if only `g` is read.

### 2. Major: the interpolation argument overstates its probe

Licensing the values between the cells is defensible. Pointwise validity holds at each gamma, the
curves are smooth in gamma, and X176-F1 licensed values between two anchors. The plan's reason is not
sound as written:

- "The measured cells hold the worst cases" contradicts its own output for `att` and `par`.
- Skewness and kurtosis of the true curve say nothing about the nuisance remainder, the estimated
  standard error or the solver, which also set coverage at n = 1,000.
- Test 6 sets a 5% allowance after an excess of 4.48% was seen.

I ran a paired check: n = 1,000, `law.sample` seeds from 770000 (`in_sample`, 703 fits) and 1270000
(`natural_course`, 977 fits), gamma -1, -0.5, -0.05, 0, 0.05, 0.5, 1, 1.5 and 2. Coverage and SE ratio:

| target | -1 | 0.05 | 0.5 | 1 | 1.5 | 2 |
| --- | --- | --- | --- | --- | --- | --- |
| `ate` | .960, 1.027 | .960, 1.031 | .963, 1.030 | .959, 1.028 | .959, 1.025 | .963, 1.021 |
| `att` | .963, 1.050 | .966, 1.056 | .964, 1.056 | .960, 1.052 | .966, 1.047 | .957, 1.043 |
| `ey_obs` | .936, .968 | .936, .955 | .938, .948 | .939, .941 | .940, .936 | .939, .933 |
| `par` | .956, 1.034 | .957, 1.028 | .957, 1.024 | .961, 1.019 | .960, 1.014 | .955, 1.009 |

Every target moves smoothly. The interior passes the anchors' range by at most 0.006 in SE ratio
(`att`). This supports the range. It is not registered evidence, it is small, and it covers neither the
weighted nor the cross-fitted rules.

Remediation: drop "worst cases". Say that the interior rests on pointwise theory, that the shape
check on one law found no interior value materially worse than the cells, and that no interior
coverage was measured. Commit a paired probe like this one, with the weighted and one cross-fitted
scenario, and cite it as a probe. In test 6 assert the kurtosis bound, and assert the skewness excess as
the recorded values for `att` and `par` and zero elsewhere, not as a general 5% allowance.

### 3. Major: values next to zero can read licensed while the row at zero reads experimental

The plan justifies the values near zero because "the interval tends to the fit's own". That interval's
label can deny it. On the study's own fits, `r[name].support.label` is `experimental` for `ate`, `att`,
`ey1`, `ey0` and `rr` of `in_sample` and `cross_fit` ("No registered study covers this configuration"),
while the tilt at 0.05 reads licensed. A fit of `ate` alone reads `supported`.

At -1, 1 and 2 the tilt study measured the interval itself, so the licence there stands. At an unmeasured
0.05 the licence rests partly on an interval whose label withholds support. `cap_by_estimate`
(`_interpretation.py`, X11 (n2)) exists for this conflict at zero strength. scope.md asks for an
explicit justification of any extension.

Remediation: decide it in the plan. Recommended: license an unmeasured gamma only when the estimate's
support label is `supported`, and keep the measured gammas licensed as today. Add a summary cause and
a test on both fits above. If the plan keeps the licence instead, it must say why the tilt's cells at -1
and 1 are enough evidence beside an experimental zero row, and the row's sentence must say so.

### 4. Major: tests the plan calls unedited fail, and one becomes vacuous

I added the two axes to a scratch copy of `src` and called the tests' functions directly:

- `test_check_summaries.py:316` and `:330` raise `StopIteration`: `AXIS_WORDS` (`:240`) has no entry
  for the new axes. All four calls I made failed.
- `test_missingness_tilt_interval_registry.py:115` fails its positive control, because
  `fit_configuration` records no tilt or level. If only that line is repaired, the negatives at `:116`
  pass for the wrong reason, since a fit without a tilt is always outside.
- `tutorial_semantics/survey_nonresponse.py:360` asserts `curve.descriptive == ("ate",)`, which
  becomes pairs. The plan names neither this file nor the other two edits.

Remediation: name all three. Build the registry fit with `tilt=1.0, level=0.95` before the changes, and
add tilt and level changes to that list. Add both axes to `AXIS_WORDS` and a case that reaches them.
Replace "unedited" by an assertion that every row of another instrument has `tilt_range` and `levels`
equal to `None`.

### 5. Major: the summary cannot tell the level cause from the fit cause

`tilt_summary` receives only the `MissingnessTilt`. The plan's `studied_gammas` holds estimands "whose
fit and level a row covers", so it is empty both for an 80% covered fit and for a continuous outcome.
The plan then says to "resolve the rule once at a covered gamma and level", but the summary has no
result to resolve, the object has no field for the answer, and parsing sentences is ruled out. An 80%
fit would print either today's fit-wide text or the wrong cause.

"The first cause that applies" also hides one: 80% at gamma 5 would name the level only, which suggests
that 95% would license it.

Remediation: compute the cause when the tilt is built. Store, per estimand, the studied range and levels
of a row that covers the fit apart from tilt and level, and nothing where no row does. The summary then
derives fit, level and gamma without a registry call. Name both level and gamma when both apply. Test
80% at 1, 80% at 5, 95% at 5, and a continuous outcome at 80%.

### 6. Minor: the figure needs a code change

`_warnings(tilt)` (`plotting/_sensitivity.py:67-72`, used at `:500`) copies every summary warning, so a
warning about another estimand appears on the chosen one's figure. The plan requires that it does not,
and tests it, but says no code changes. Name the change: build the warnings for the chosen estimand.

### 7. Minor: test 7 cannot see a changed number

`_tilt_payload` never reads the registry, so comparing with an emptied registry passes even if an
estimate moved. It catches only a leaked status column. Also compare a few estimates, standard errors
and limits with values recorded on main, within a rounding tolerance.

### 8. Minor: the docs list has gaps

- `validation-methods.md:3791`, "Missingness tilt and tipping gamma", says `use_ci=True` answers for
  every row, with no word on the covered range. The plan lists only the next section.
- `missingness.py:520-530`: the docstring says every parameter reports `plugin_` columns off zero.
  That is already false for targeted intervals, and the row edits this docstring.
- `_tilt_reading` is named in `method-evidence/missingness-tilt.md:16`,
  `tests/studies/missingness_tilt_inference.py:16` and `test_missingness_tilt_inference_design.py:346`.
  Update them if the function is replaced.

### 9. Minor: the overlap table is incomplete

1269 and 1267 both edit `docs/technical-reference/validation-methods.md`, which this row edits; 1269's
hunk is near line 5774, far from the tilt. 1267, 1275, 1276 and 1278 are open and not listed. None
touches a source file this row edits. The four listed PRs are otherwise described correctly.

### 10. Minor: open the sibling row before this one merges

Deferral is right. TRACKER.md, "Fixes first", sends a defect a fix thread finds outside its own cells to
the fix table. guide/science.md, "Defects found along the way", says not to defer, so the plan should
cite the TRACKER rule. Its stated reason applies only to the `ovb_limit` rows; the
`msm_bound_limit` study was read at the 95% default (`marginal_bound_coverage.py:59`). Make the new row,
with its rank, a merge condition, and record both facts in its scope.

## Checks with no finding

- **Range outside the cells and 95% only:** right. Nothing bounds a gamma below -1 or above 2, and
  coverage at 95% does not give coverage at another level.
- **Sign:** a signed closed range is right, and the -2 witness fails an absolute-value cutoff.
- **Directions:** `+arm_direction` has no row, so equal, one-sided and reversed multipliers stay
  descriptive.
- **Nearest row:** each tilt rule has one row, so `resolve`'s tie rule is not affected.
- **`check_scope_containment`:** test 5 covers the new axes for these rows.
- **Save, load and cache:** `readings` is `compare=False`; no compatibility code is needed.
- **Studies:** no rerun is right. No fitted number changes.
- **Scope criteria:** each has a named change and test once findings 1, 3 and 5 are fixed. Exports stay
  with X282.

## Open questions

1. *License only the three measured gammas?* No. Keep the range, with findings 2 and 3 fixed.
2. *Measure -2 and -1.5 here?* No. Leave it to a later study.
3. *License other levels from the committed draws?* No, for the plan's reason.

## Remediation, plan rev 2

| finding | decision | plan section |
| --- | --- | --- |
| 1 | adopted: the reading covers the span the claim covers, and every test case listed is in the plan | 3, 4 |
| 2 | adopted: "worst cases" is gone, the interior is stated as unmeasured, `probes/paired.py` refits four scenarios (weighted and cross-fitted included), and the shape test pins the two known excesses | 2, 4 |
| 3 | adopted as recommended: an unmeasured gamma needs a `supported` estimate, for the whole interior | 1, 2, 3, 4 |
| 4 | adopted: the three files are named with their edits, and test 9 replaces "unedited" | 4 |
| 5 | adopted: `studied` is computed when the tilt is built, and level and gamma both print when both apply | 3, 4 |
| 6 | adopted: the figure builds its warnings for the drawn estimand | 3 |
| 7 | adopted: numbers are compared with values recorded on main | 4 |
| 8 | adopted | 7 |
| 9 | adopted | 8 |
| 10 | adopted: the TRACKER.md rule is cited and the sibling row is opened with this revision | 1, 8 |
