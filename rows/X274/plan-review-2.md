# X274 plan review 2

**Verdict: amend then implement.** Plan rev 2 at plans commit `b45f962ae4bc`. Code read at `e47f8b36dd80` with the uncommitted
prototype in `/home/user/x274-proto`. X273 read at `origin/audit/x273` (`2c7ec2ea`).

Counts: 0 blockers, 1 major, 3 minors, 0 nits.

B2 is right, and no path was found that it misses or mislabels. B3 cannot be built as written, because the object it prints does not
know which report is the result. The rest is test and advice wording.

Scripts were scratch and are deleted. Each ran as `PYTHONPATH=/home/user/x274-proto/src /home/user/cleverly-tmle/.venv/bin/python -B <script>`
with `cleverly.__file__` asserted. "Sparse law" is `data(1000, treated, seed)` of [probe/sparse.py](probe/sparse.py), with two folds
and logistic learners. Each finding gives the fit.

## The eight fixes

| review 1 finding | verdict | note |
| --- | --- | --- |
| 1 (major) matching report supported where the result is not | resolved | the carry works on every fit tried. Its planned test needs finding 2 |
| 2 (major) label of B not printed | **not resolved** | the frame columns are enough. The summary note is not implementable from the object: finding 1 |
| 3 (major) two tests that cannot fail | resolved | the patched repeats row, `T38.split_mean` (result supported, pooled experimental) and the passing restamp can each fail |
| 4 (minor) false equality on T03 | resolved | on T04 at n = 999 the pooled point and the `cv_evaluation=False` result are both 0.0180001449 |
| 5 (minor) fold count | resolved | the limit states the rows of each update |
| 6 (minor) plot statement | resolved | |
| 7 (minor) refused ratio in the advice | partly | finding 4 |
| 8 (minor) probe and docs | resolved | the probe uses `ey[1]` and `ey[0]`, and both pages are listed |

## Findings

### 1. Major: `cv_summary` cannot tell which report is the result (B3)

Section 3.4 asks for a note that "names the report that is not the result", and for the notes to come from the pooled report "when the
result is pooled". `cv_summary(report, detail)` receives a `CVTargeting` only, and no field of it records which report is the result.
Section 3 names no way to learn it. The only trace is B1's reason, and B1 writes it only where a record was supported.

Same data (n = 999, seed 78021), `targeting_scheme="fold"`, two folds, `cv_evaluation` True against False:

```
repeats 1  result ATE 0.0180503998 / 0.0180001449   all fields equal but the support records
repeats 3  result ATE 0.0163621559 / 0.0163706753   every field equal, support records included; summary equal: True
```

So at `repeats=3` two fits with different results hold the same `CVTargeting` and print the same summary. The same loss occurs on any
fit that matches no row, and after a failed score check. The fixture that section 4 says "gains the note"
(`point_methods.py:220-231`) is such a fit: `repeats=2`, and `T38.split_mean` is the only fold-evaluated row with `repeated`. An
implementer who reads the labels gets no note there. One who assumes fold-evaluated names the wrong report on every
`cv_evaluation=False` fit, and those are the only fits with a pooled result.

The mirror case has no witness either. `registered_rows()` has no point row keyed `fold_targeted` without `evaluated`
(`[]`), so B1's reason for a pooled result never appears on a shipped fit, and no planned test covers it.

**Fix.** Store the result's construction on `CVTargeting`, for example `headline: Literal["fold_evaluated", "pooled"]`, set from
`self.cv_evaluation` at the one construction site (`tmle.py:9615`). Let `stamped` (B1), `cv_summary` and `to_frame` read it. This also
replaces the match on splitting names in 3.2 and works without a classification. Add three tests:
- the two `repeats=3` fits above name different reports in their summaries;
- a fit with a patched `fold_targeted` row and `cv_evaluation=False` gives the mirror reason to the fold-evaluated report;
- after a failed score check the note still names the right report.

The first test fails if the note is read from the labels or from a fixed name.

### 2. Minor: the sparse-arm test asserts two things that are false, and one named mutation changes nothing

- "So is every copy, with the same reason" fails on T03 and T04 for `cv_targeting.pooled`, which keeps B1's reason. On T03 (20
  treated, seed 3) the result starts "The inverse-propensity weights of an arm ..." and the pooled report "This is the pooled report
  of a fit ...". That is the behaviour 3.3 asks for.
- "The control arm's mean ... stays supported in the result and its copies on T03" fails for the same report: result `supported`,
  pooled `experimental`, by B1.
- "Carrying to every name" is not caught. With the condition on the result's label removed, the records of T03, T05 with 3 repeats and
  T01 are all unchanged, because a supported result and its copy hold equal records:

```
T03    no condition on the result -> records changed: []
T03    no condition on the copy   -> pooled ate and pooled ey[1] lose B1's reason, label unchanged
T03    neither                    -> pooled ey[0] experimental -> supported
T05x3  each of the three          -> records changed: []
T01    each of the three          -> records changed: []
```

**Fix.** Say "each draw, and the report that matches the result", and pin the pooled report separately: ATE, `ey[1]` and `ey[0]`
experimental with B1's reason. That fails under "no condition on the copy" and "neither". Replace the named mutation with those two,
plus one that gives every name the ATE's record, which the control arm's mean catches. For the T04 case, 20 treated at seed 1
passes the score check and is sparse. On that fit the copies of `ey[1]` keep the target reason only, while the result names the target and
the sparse arm. That is allowed by 3.3, but "with the result's reason" in section 1 should be limited to copies that were supported.

### 3. Minor: the plan gives no reason why an uncorrected copy keeps `supported`

Keeping it is right for this row. The step only repairs a label that contradicts the result, and near the studies' arm counts the
factor is negligible. The size is not zero, though. T04, ATE, three seeds per line, result's standard error over the copy's, both supported except at 20:

```
treated  20   1.0506  1.0519  1.0515   (both experimental)
treated  30   1.0371  1.0365  1.0382
treated  60   1.0206  1.0182  1.0212
treated 200   1.0046  1.0045  1.0045
```

T03 reads the same to within 0.002. At a factor of 1.038, a nominal 95% interval that is right with the factor covers 94.1% without it. X273 decides the
opposite on its rows: "An uncorrected interval from a draw or a direct retarget is experimental even for the measured difference."
After both merge, a supported result has an experimental draw on C10 and a supported draw on T04.

**Fix.** State the reason and the size in section 1, and name the difference from X273 in section 8. In the `cv-tmle.md` sentence of
section 7, say that the matching report lacks the arm factor, so its interval can be narrower than the result's. The existing
`cv_two_reports` note already says this in the summary. No code change.

### 4. Minor: the new advice text still offers a ratio where the row measured none

The text "or a ratio this fit reports" is static and is used by both callers, `qualify_derived` (`_support.py:5388`) and
`unchecked_derived` (`:5417`). Three declaring point rows measure no ratio: `T04`, `T53.stacked.binary` and `T53.stacked.bounded`. On
T04 the sentence still mentions a ratio, so the planned assertion ("names no refused ratio") has no definite string to check. On the
composite rows that do measure ratios, a user whose fit did not request one reads that only a reported ratio qualifies, which hides
available evidence.

**Fix.** Both callers hold `row`. Build the sentence from `row.targets`: "Request the average treatment effect by name" and add "or a
ratio" only when the row declares one. Assert that `ratio` is absent from the advice on T04 and present on a composite row. The shared test
`test_a_contrast_that_rebuilds_the_measured_difference_is_experimental` counts `CUSTOM_CONTRAST_REASON` and needs the matching edit.

## Checks with no finding

**B2, readers of the copies.**
- Ratio and contrast over draws: `_draws_of` calls `as_reported`, which takes the result's record only where the statuses differ.
  Where they are equal, the draw's own label was used, so the carry can only correct a derived label.
- The carry cannot make `median_estimates` refuse draws with different records. `median_estimates` already requires equal records,
  apart from draws restamped to a precedent status, and those get the same record the carry gives.
- `row_record` and `before_target_check`: the carried record has the sparse note in its `row_record` too (`_arm_leverage.py`, `noted`).
- No duplicate sentence on a fit the carry touches: T01, T03, T05 with 3 repeats, T12 and T10.fold_evaluated all read `dup: []` for
  `ratio()` and `contrast()`. Duplicates appear on a failed-score T04 fit and on an unmatched clustered `repeats=3` fit. Nothing was
  carried on either, so they predate this row.
- The band refuses `repeats` above 1 on these fits. It and the bootstrap run after the carry.

**B2, engines.** `_with_leverage` and `_leveraged` have no override. AdaptiveIPTW replaces the config and `extra` only. C-TMLE and
AdaptiveIPTW fits at 20 treated had nothing to carry and no contradiction left. DR-TMLE was not run: it needs a regressor for its reduced
outcome model, which the scratch fit did not give. It uses the same `_fit_single`. The learned-rule fit `T38.split_mean` reads
supported for the result and the matching report, and experimental for the pooled one.

**B2, later steps.** `TMLEResult(` is built once for these engines (`tmle.py:5111`). The replicate refit, the jackknife and the working-model
check run before the carry. `attach_bootstrap` labels the bootstrap summary only. The two-phase and case-control fits call
`score_verdict_support` again after the carry, but that call restamps the draws and both reports with the failed condition, so no
supported copy survives. `retarget` returns estimates and no copies.

**B1.** The restamp and the exact names are right.

**Tests.** The patched `repeats=3` row, the restamp, the refusal, the T03 control and the numeric tests can fail under their mutations.

**Section 8 on X273.** True. Its finalizer runs only for a row with `derivative_target`, inside `with_arm_leverage`, so before the carry.
`CTMLE` refuses `cv_evaluation=True` (`ctmle.py:2644`) and `targeting_scheme="fold"`, so it never builds `CVTargeting`. B2 leaves its experimental draws as they
are. Finding 3 covers the one difference in rule.

## Rev 3 remediation

All four findings are adopted.

| finding | decision | section changed | note |
| --- | --- | --- | --- |
| 1 (major) | adopted | 3.2, 3.4, 4 | `CVTargeting.headline` is set from `cv_evaluation` and read by B1, the summary and the tests |
| 2 (minor) | adopted | 1 (B2), 4 | the pooled report is pinned apart, and the mutations are the ones that change a record |
| 3 (minor) | adopted | 1, 7, 8 | the reason, the measured size and the difference from X273 |
| 4 (minor) | adopted | 1, 3.5, 4 | the advice is built from the row's targets |
