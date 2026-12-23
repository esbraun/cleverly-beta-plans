# X286 plan review 3

**Verdict: amend, then implement.** One sentence and three assertions are missing. No repeat review is needed.

Read: plan rev 3 at plans commit `3e84dc8a`, and its diff from `a0223776`; cleverly-tmle `8777b6397e22`.
Reviewed 2026-12-23. Counts: 0 blockers, 0 majors, 1 minor, 2 nits.

Scope: the five findings of [plan-review-2.md](plan-review-2.md), the consistency of their fixes, and the
new declared tests. Unchanged text was not reviewed again. The plan's code does not exist yet, so its
rules were checked by reading and by hand. One scratch script fitted the study's scenarios on main; it is
deleted. No test suite ran.

## The 5 findings

| # | status | check |
| --- | --- | --- |
| 1 interior gamma | answered | with a crossing at 1 over (-8, 8) the span is [-1, 1], and with no crossing over (-1, 2) it is [-1, 2]. Both ends are measured, so only the interior reading, capped on an `experimental` fit, qualifies them. Both tests fail if the ends alone are read |
| 2 cap hides the range | answered | the out-of-range witnesses and range mutations run on `natural_course`; the cap with `tilts=None` is stated |
| 3 80% hides the support cause | answered | cause 4 prints beside cause 2; 80% at 0.5 is tested on both labels |
| 4 tipping row's text | answered in part | the three outcomes agree with the code and are tested; the causes of a span are still not defined (finding 1 below) |
| 5 fits that can be licensed | answered | the fits are named and the labels confirmed below |

Labels and today's readings, `draw_scenario(..., 1000, 0)`, at `alpha_sig` 0.05 and again at 0.2:

```
in_sample, five targets   experimental for all five      descriptive at gamma 1: ()
natural_course            supported for ey0, ey_obs, par descriptive at gamma 1: ()
in_sample, ate alone      supported                      descriptive at gamma 1: ()
```

## Findings

### 1. Minor: the causes of a tipping span are not defined

`_tipping_item` "names the causes from the helper above", and the helper derives them "from `studied`" for
an estimand and its gammas. The tipping row has neither. It holds the result and a number
(`assessment.py:6024-6052`), `studied` is a field of the `MissingnessTilt`, and
`tipping_interval_reading` returns only the first unlicensed `Resolution`. An implementer must choose
which gammas to pass, and the choice changes the text.

Example: on an `experimental` fit a crossing at 3 has the span [-3, 3]. Causes 3 and 4 both hold. The plan
asks for "one unmeasured interior gamma" and does not say where: a probe at 2.5 gives cause 3 alone, and
one at 0.5 gives both. Cause 3 alone suggests that a search inside (-1, 2) would be licensed, which it is
not on that fit. This is the wrong suggestion that finding 3 of review 2 removed from the summary. The
licence itself is right for either probe. Causes 3 and 4 also "list the gammas", so the row could name a
probe that the user never requested.

The declared tests do not settle it. "The text of each outcome in section 3" is satisfied by one cause,
no test asserts two causes on this row, and no tipping case uses a level other than 95%.

Remediation, in section 3: say that `studied` for one estimand is computed from the result by one
function, which the tilt and the tipping row both call. Define the causes of a span: level, if it was not
measured; range, if the span leaves [-1, 2]; between the cells, if the estimate is not supported and the
span holds an unmeasured nonzero gamma inside (-1, 2). The row names the span or the search, not a probe.
In section 4, add for the report row: `experimental` with a crossing at 3 names causes 3 and 4;
`supported` with the same crossing names cause 3 alone; an 80% fit with a crossing at 0.5 names the level,
and cause 4 as well when `experimental`.

### 2. Nit: today's words do not fit "no crossing"

Outcome three keeps today's words on an uncovered fit. They are "the confidence limit it follows is
descriptive", where "it" is the tipping gamma. With `None` there is no tipping gamma.

Remediation: for no crossing, write "the confidence limits the search read are descriptive", with the same
reason. Keep today's words for a crossing.

### 3. Nit: `studied` does not say what an axis of `None` gives

The cap now handles `tilts=None`; `studied` does not. It sets the fit's tilt and level "to covered values",
and a row without the axis lists none. The mutations of test 5 that drop `tilts` or `levels` reach this
when they build a tilt, so they could fail with an exception and not by the named assertion.

Remediation: say that an unrestricted axis is left as the fit has it, or run those two mutations on
`resolve` and the cap directly.

## Checks with no finding

**Consistency.**
- Request table and cap: they agree on every row. The cap acts only on a licensed reading, so another
  level or a gamma outside the range is already descriptive when it runs.
- Causes: 1 is alone, because its estimand is absent from `studied`. 2 prints with 3, 4 or both. 3 and 4
  concern different gammas, so they print together only for a grid that has both. Section 3 and the
  summary test list agree.
- `arm_gamma`, `n` below 1,000 and a continuous outcome all lie outside every row, so each has cause 1
  alone, also at 80%.
- Tipping outcomes: a zero comes from the baseline interval (`tipping_gamma`,
  `low <= null_hypothesis <= high`), so silence is right on any fit. The search must contain zero, so the
  span always does. No existing test or notebook pins the text for `None` or for a zero.

**New declared tests.**
- Supported tipping cases: each outcome follows from the span rule. 1.5 has the span [-1.5, 1.5] over
  (-8, 8) and [0, 1.5] over (0, 8), so it separates the span rule from reading the crossing alone.
- Test 5: with the range replaced by its absolute value, -2 and -1.5 become licensed on a supported fit,
  so the named assertion fails for the stated reason. Removing the cap licenses 0.05, 0.5 and 1.5 on
  `in_sample`.
- `T4_CODES`: the plan adds three codes and names three. The list's test asserts that every listed code
  fires, so each new code also needs a fixture there; a missing one fails visibly.

## Remediation, plan rev 4

| finding | decision | plan section |
| --- | --- | --- |
| 1 (minor) | adopted: one function computes `studied`, the span's causes are defined, and three report-row assertions are added | 3, 4 |
| 2 (nit) | adopted | 3 |
| 3 (nit) | adopted: an unrestricted axis keeps the fit's own value | 3 |

No blocker or major was left, so the review loop ends here.
