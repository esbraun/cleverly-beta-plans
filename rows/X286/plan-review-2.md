# X286 plan review 2

**Verdict: amend, then implement.** The amendments are to tests and wording. No repeat review is needed.

Read: plan rev 2 at plans commit `a0223776`, and its diff from `3fed3902`; cleverly-tmle `8777b6397e22`.
Reviewed 2026-12-23. Counts: 0 blockers, 1 major, 4 minors, 0 nits.

Commands ran from `/home/user/cleverly-tmle` as
`OMP_NUM_THREADS=1 PYTHONPATH=. .venv/bin/python <script>`. The scratch scripts were deleted, so each is
described where its output is quoted. No test suite ran, and the plan's code does not exist yet: the
rule checks below use a short prototype of the plan's text.

## The 10 earlier findings

| # | status | check |
| --- | --- | --- |
| 1 tipping span | answered, rule right | check 2; the test list has a gap (new finding 1) |
| 2 interpolation argument | answered | "worst cases" is gone, the interior is called unmeasured, and the probe's numbers are right (check 3) |
| 3 experimental zero row | answered | the cap covers the whole interior; labels confirmed (check 3) |
| 4 existing tests | answered | all three files named with edits that work; test 9 replaces "unedited" |
| 5 summary causes | answered | `studied` holds what the summary needs; one combination is hidden (new finding 3) |
| 6 figure | answered | `_warnings` (`plotting/_sensitivity.py:67-72`) copies every warning, and the plan names the change |
| 7 numbers | answered | test 8 compares with values recorded on main |
| 8 docs | answered | all three places are in section 7 |
| 9 overlap | answered | PRs were not checked again |
| 10 sibling row | answered | X321 is open and its claims hold (check 5) |

## Findings

### 1. Major: no declared test needs the "one unmeasured interior gamma"

The span rule reads both ends and one interior gamma. The interior reading matters only when both ends
are measured gammas (or zero) and the estimate is not supported. No declared case is of that kind, so
an implementation that reads the ends alone passes every one, and then calls the tipping row of an
`experimental` fit licensed although its interior is descriptive.

Evidence: a prototype of the section 3 rules, run on the ten declared cases (0.5, -0.9, 1.5, 1.5 over
(0, 8), -1.5, 3, none over (-1, 2), none over the default, zero, and 0.5 on an `experimental` fit), with
and without the interior reading, then on two further cases with an `experimental` label:

```
declared cases    [True, True, False, True, False, False, True, False, None, False]
no interior probe [True, True, False, True, False, False, True, False, None, False]
witness (1, (-8, 8), 0) rule False without interior True
witness (None, (-1, 2), 0) rule False without interior True
```

The second witness is reachable. On the study's in-sample fit (n = 1,000, seed 48937, label
`experimental`), `tipping_gamma(r, "ate", null_hypothesis=0.9, use_ci=True, search=(-1, 2))` returns `None`.

Remediation: add to section 4, on an `experimental` fit: no crossing over (-1, 2) is qualified, and a
crossing at exactly 1 is qualified. Name them as the control that fails if only the ends are read.

### 2. Minor: on an `experimental` fit the cap hides a wrong range

Tests 1 and 3 do not name their fit. The study's five-target fits are `experimental`, and there the cap
makes any unmeasured gamma descriptive, whatever the scope's range says. An absolute-value cutoff then
still gives -2 and -1.5 as descriptive, so the witness that test 3 says "fails an absolute-value
cutoff" does not fail. Same prototype, range replaced by `|gamma| <= 2`:

```
absolute-value cutoff, licensed at -2 / -1.5: experimental [False, False] supported [True, True]
```

Test 5 requires a failure under this mutation, so an implementer would probably notice. That is why this
is minor.

Remediation: run the out-of-range assertions of tests 1 and 3 (-2, -1.5, -1.001, 2.001, 5) and the range
mutations of test 5 on a `supported` fit (`natural_course`, or `in_sample` with `estimands=("ate",)`), or
on `resolve` before the cap. Also say what the cap does when a row's `tilts` is `None`, because the
"dropping `tilts`" mutation reaches it.

### 3. Minor: 80% at an unmeasured gamma hides the support cause

Causes 2 and 3 both print so that 80% at gamma 5 does not suggest that 95% would license it. Cause 4
"prints at the studied level only", so 80% at 0.5 on an `experimental` fit names the level alone and
gives exactly that suggestion. The case is real: the in-sample fit with `alpha_sig=0.2` has level 0.8 and
label `experimental` for all five targets. `studied` already holds the support flag.

Remediation: let cause 4 print beside cause 2, with a text that does not depend on the level. Add 80% at
0.5 on both labels to the summary tests. Causes 3 and 4 may print together too, for different gammas.

### 4. Minor: the tipping row's text is underspecified

- *Cause.* `_tipping_item` must "give the cause", but `tipping_interval_reading` returns only a
  `Resolution`, and nothing says where the cause comes from. This is the gap that `studied` closes for the
  summary.
- *Today's text.* "A fit outside every row keeps today's text" conflicts with two other statements. Today
  a zero is qualified and `None` is not; the plan makes a zero silent and passes `None` on.

The interpreter on the module's `_fit(estimands=("ey1", "ey0", "ate"))`, with `use_ci=True`:

```
None -> no crossing of 0 in [-8, 8]
0.0 -> tipping gamma 0 (null 0); the confidence limit it follows is descriptive: no coverage evidence covers this configuration
1.5 -> tipping gamma 1.5 (null 0); the confidence limit it follows is descriptive: no coverage evidence covers this configuration
```

Remediation: derive the cause from the same helper as `studied`, for the span. State the three outcomes
for an uncovered fit: a zero is silent, a nonzero crossing keeps today's text, and no crossing gains the
same qualification. Test all three.

### 5. Minor: the tipping tests' module has no fit that can be licensed

The cases go "on a supported fit" in `test_missingness_tilt_targeted.py`, whose `_fit` draws n = 600
(`:210`). The row's `n_min` is 1,000, so every positive case would fail there:

```
test module fit: n 600 label experimental licensed at 1: False
```

Remediation: name the fits. `study.fit(..., "in_sample", estimands=("ate",))` at n = 1,000 reads
`supported` and is licensed; the five-target `in_sample` fit is the `experimental` one. Assert both
labels first, as test 4 does, because open PR 1273 moves labels.

## Checks with no finding

**2. Span rule and shortcut: correct.**
- `_first_crossing` visits intervals outward from zero on both sides and stops only where an interval's
  nearer end is at or beyond the best crossing, so the claim covers `[-|g|, |g|]` cut to the search.
- The prototype compared the shortcut with a sweep of about 4,000 gammas over 13 searches (one-sided,
  inside (-1, 2), ends at measured gammas, widths down to 1e-8), 17 results (`None`, zero, 1e-12, 1e-5,
  measured gammas, 0.99995, 2.00005 and others) and both labels: `span cases 264 disagreements 0`.
- The interior gamma must be neither measured nor zero. Every span with a nonzero end has one.
- `brentq` stops at 1e-4 and the rounding allowance is 1e-9, so a solved crossing near 1 or 2 is almost
  never "measured". On an `experimental` fit that only makes the answer more cautious.
- A returned zero comes from the baseline interval alone (`missingness.py`, `low <= null <= high`), so
  `None` is right.
- The ten declared outcomes follow from the rule (output in finding 1).

**3. Cap and probe: coherent, and stated correctly.**
- `reading.evidence.scope.tilts` is there on a licensed reading, and the cap acts only on licensed ones.
  The label has two values, `supported` and `experimental` (`_support.py:205`).
- `result[name].support.label` on study draws: `experimental` for every target of `in_sample`,
  `cross_fit`, `cv_evaluation` and `weighted` (n = 4,000); `supported` for `ey0`, `ey_obs` and `par` of
  `natural_course`, and for `ate` when it is the only estimand of `in_sample`. The plan's statements agree.
- `studied` can be built without `resolve`, as `marginal.py` does for `strength_max`. That matters:
  `test_missingness_tilt_inference_design.py:365` zips the captured `resolve` calls strictly.
- Recomputed from `paired.txt`, interior against the three cells of each pair: `pairs 18`; coverage at
  most 0.002 below (`natural_course` `ey_obs`) and 0.008 above (`weighted` `rr`); SE ratio at most 0.001
  below (`in_sample` `rr`) and none above. The plan's figures match, name the scenario not probed, and
  claim support on one law only.

**4. Edits to existing tests: sufficient, by reading.**
- Every current reader of `readings`, `descriptive`, `_tilt_reading` and `tipping_interval_reading` in
  `src` and `tests` (by grep) is named in the plan or is a test file it edits.
- `tilt=1.0, level=0.95` in the registry fit keeps the positive control and lets each negative fail on
  its own axis.
- The base fit in `test_check_summaries.py` has neither axis, so the new `AXIS_WORDS` entries are
  reached. A case with values set is still needed for the second phrase, and the plan adds one.
- `test_every_sensitivity_note_fires` does not fail when a code is missing from its list, so add the
  three new codes to `T4_CODES` there.

**5. X321: its claims are true.**
- None of the three calls passes a level (`marginal.py:1666`, `omitted_variable.py:1788`,
  `evalue.py:1391`), and the scope has no level axis.
- The SH study reads the default bounds with the two-sided 0.975 quantile
  (`marginal_bound_coverage.py:59`, `:176`), and `marginal_sensitivity_bounds` defaults to 0.95.
- The learned-rule study passes `level=0.975` (`_learned_rule_ovb_limits_law.py:126`, `:1107`) against a
  one-sided default of 0.95 (`omitted_variable.py:3556`).
- All three instruments have licensed rows. The row says that it read the fault and did not run it, and
  that the SG and E-value levels are unchecked.

## Remediation, plan rev 3

| finding | decision | plan section |
| --- | --- | --- |
| 1 | adopted: two experimental-fit tests that fail if only the ends are read | 4 |
| 2 | adopted: range witnesses and mutations run on a supported fit; `tilts=None` is stated | 3, 4 |
| 3 | adopted: cause 4 prints beside the level cause | 3, 4 |
| 4 | adopted: one helper gives the causes, and the three outcomes are stated and tested | 3, 4 |
| 5 | adopted: the study fits are named with their labels | 4 |
