# X403: independent review of plan rev 1

**Verdict: amend, then implement.** 0 blockers, 2 majors, 3 minors. Rev 1 as it stands on plans main
(75cc4232). Library read at 65054849, and run at 810f4aeb (main after PR 1385, which adds no reader of a
split's record). Venv from `uv sync --locked`, one thread per process.

**The question put to the reviewer: is looking at one split diagnostic use? Yes, and no owner card is
needed.**

- The library already says so: the `RepeatFit` and `LongitudinalRepeat` docstrings call the record "an
  input of the combination and not a result to report", and the user guide says "Report the combined
  estimate, not a draw's".
- No ordinary report loses an interval or a label. Of the 60 intervals in the plan's grid, 36 belong to
  splits that the library refuses alone. The other 24 stay one call away: `repeats=1` with
  `random_state=draw.seed` gave the draw's point and interval in every digit shown for `LTMLE`, `SDR` and
  `IPSI` at five folds (draw 1). `TMLE` has `retarget`.
- An interval that a user asks for as a fit of one split gets that fit's own label and refusal. That is
  the right place for it.

## The rule, derived before reading the plan's argument

Draw r gives (t_r, v_r). The report is m = median(t_r) with variance median(v_r + (t_r - m)²). An interval
from (t_r, v_r) alone has no term for the movement between splits. No function of draw r alone can supply
one, so at two to four folds there is no right interval to show, only a point and a spread. At five folds
the interval is that of a valid fit of one split, but the label of the median was measured on another
estimator. Withholding both on the view, and keeping the raw draws for the combination, follows. It
changes no estimate. This agrees with plan sections 1 and 2.

## Findings

### 1. Major: structural fits have the same defect, in its worst form, and the plan leaves them out

Section 1 says "No change to structural nested mean records" and gives no reason.
`StructuralNestedMean` refuses one split of two folds, and allows two folds with 11 splits. Its
`result.repeats[r].estimates` then shows each split with an interval, a p-value and the label
`supported` on `G42.repeated`, a row that measured the median of 11.

`review-probes/snm_draws.py` (n = 2000, data seeds 0 to 2, fit seed 0):

| | one split alone | split estimates | with an interval | `supported` |
| --- | --- | --- | --- | --- |
| today | refused, 3 of 3 | 198 | 198 | 198 |
| with the fix | refused, 3 of 3 | 198 | 0 | 0 |

It prints `ParameterEstimate(blip[A1:1:intercept]=1.026, 95% CI [0.902, 1.150], n=2000)`, with no word
about one split. In the plan's own grid all 36 estimates below five folds read `experimental`, so this
case is worse than those the plan repairs. The scope file did not name it, but the row's subject is one
split of a repeated fit, and a defect found in a row is fixed in it.

**Fix, tried** (`review-probes/snm_fix.py`, on a copy of `src`): store `_repeats` on
`StructuralNestedMeanResult`, and return the same point view from `repeats` when two or more splits are
combined. Keep folds, seed, coefficients, curves, diagnostics, redraw counts and fitted learners. Leave
out `reference_design`, which only serves intervals. The points, intervals, p-values, labels, covariance,
`repeat_spread()` and summary of the report were identical (same digest, 3 of 3 seeds), also after save
and load.

Also amend:

- the readers at `longitudinal/structural.py` 4837 to 5359 and `validation/_structural_refute.py:157`;
- the tests that read a structural draw in full;
- the study readers of `reference_design` (`tests/studies/snmm_few_rows.py:556`,
  `snmm_clustered_thin.py:482`), which move to `_repeats`;
- the user guide at `longitudinal-estimators.md:326` and `structural-dynamic-effects.md:470`.

By source, `structural-nested-mean-repeated` reads only split and redraw counts from the draws, so the
study count stays at 0 reruns.

### 2. Major: a ratio's point and its spread are on two scales, and the view does not say so

`SplitPoint` holds `psi` on the reported scale and `plugin_spread` on the stored scale, which is the log
for a ratio. `ParameterEstimate` carries `scale`; the view drops it. The row exists because a value
printed alone misleads, and this one would. `review-probes/ratio_scale.py`, draw 0, two folds:

| input | estimate | psi | plugin_spread | own limits | psi ∓ 1.96 × spread |
| --- | --- | --- | --- | --- | --- |
| base | OR | 1.292 | 0.262 | 0.772, 2.160 | 0.777, 1.806 |
| 60 of 240 weights zero | OR | 1.181 | 0.319 | 0.632, 2.206 | 0.556, 1.806 |
| 12 clusters | OR | 1.384 | 0.274 | 0.751, 2.548 | 0.846, 1.921 |

The other three ratio estimates tried (RR) are off in the same way, by less. A difference has one scale, so it has no such gap.

**Fix:** add a field that names the scale of the spread, copied from the estimate (`scale`, and the
transform's name when there is one), and print it. Test A checks it on a ratio, so that a view without
it fails.

### 3. Minor: every library reader should use `_repeats`, also those that read only nuisances

Section 3 says that nuisance-only readers "need no estimates", which can be read as leaving them on
`repeats`. Each read of the property builds new records, so `item is repeat` is false for a record taken
from it. `sensitivity/omitted_variable.py:2009` and `:2500` then fall back to split 0 without an error, and
`longitudinal/estimator.py:16099` skips its shortcut. Say plainly: inside `src`, only
`plotting.repeats` reads the public property. Keep the test on draw 2 (D), and assert there that its
value differs from the one read at split 0, so that a missed reader fails.

### 4. Minor: three texts send a user to a draw for what it will no longer hold

`inference/results.py:1758`, `estimators/base.py:1188` and `longitudinal-tmle.md:3632` name
`result.repeats` as the way out of a refused contrast or covariance. Name instead a fit with `repeats=1`
and `random_state=result.repeats[r].seed` at five folds or more, and add that route to the pages of
section 7. They now name `retarget`, which `LTMLE`, `SDR` and `IPSI` do not have.

### 5. Minor: line anchors have moved

PR 1385 is on main and shifts `longitudinal/estimator.py` (16099 is now 16278, for example). Build from
the names, and take the anchors again from the build's base.

## Checked, no finding

| claim or question | result |
| --- | --- |
| 60 of 60 draws with an interval, solo refusals at 2 to 4 folds | draw 0 at two folds reproduces for `TMLE`, `LTMLE`, `SDR` and `IPSI`, with the plan's values for `TMLE`. The other fold counts were not rerun |
| other ways to a draw's interval | walked the public fields of a draw and of the result, apart from `estimates`, for `TMLE` (plain, fold-targeted), `CTMLE`, `LTMLE`, `SDR`, `IPSI`, `DRTMLE`: no other estimate object. `LearnedRuleSplit` holds points only |
| low-fold blip nodes lose their result methods | small loss. The node's `refute` is refused today, and the parent answers score equations, support, nuisance models and influence |
| own inputs | zero weights, 12 clusters, outcome times 1000, ratios, structural fits. A rare outcome and an arm with one outcome value stop in the GLM before any draw exists |
| cited lines | 91 anchors in 24 files opened at 65054849. All point at the named code or within a few lines of it |
| smallest right repair | yes. A label alone leaves `.ci` callable where the fit is refused, and text alone leaves the printed interval |
| studies | 0 reruns is right. The readers of a split's full record in `tests/studies` are in the plan's list, apart from the two in finding 1. No gate changes |
| X391, X384 | no conflict: both read the private draws |

Not checked: a repeated `AdaptiveIPTW` fit did not finish in the 75 to 170 seconds allowed, so its draws
were not walked. The plan's test A should include one. The plan's 17-cell study smoke was not run again.

## After the amendment

The amendment is read once, for findings 1 and 2. Neither changes the rule, so no second full round is
needed.

# Reading of the amendment (rev 2), 2027-01-01

**Verdict: clear, free to build.** 0 blockers, 0 majors, 0 minors. Rev 2 read at plans main 4120bba4,
library at ab7b9df6 (main that day). Only the amendment was read.

| finding of rev 1 | rev 2 |
| --- | --- |
| 1, structural fits | closed. `StructuralSplit` leaves out `reference_design`. Test A holds the 11-split fixture |
| 2, scale of a ratio's spread | closed. `scale` and `spread_scale` are both printed, and test B checks RR, OR and transforms. The raw spreads in `diagnostics` take the same scale. That is right: for all three estimates of a five-fold `TMLE` fit, `DrawInference.se` equals the plug-in standard error, which is the log scale for RR and OR |
| 3, internal readers | closed. A syntax-tree scan of my own over `src` (attributes, `getattr`, `hasattr`) finds the same 218 lines in 54 files. What it finds beside them is estimator, configuration or count fields, and `plotting.repeats`, which the plan leaves public on purpose. Test D fails on a fall-back to split 0 |
| 4, texts that send a user to a draw | closed, with the right limits for supplied folds and redraws |
| 5, anchors | closed, taken again at ab7b9df6 |

**A correction to my review.** Finding 1 said that the structural studies read only counts from the draws.
That was wrong: `structural_nested_mean_repeated_properties.py:273` and `snmm_few_folds.py:510` read the
first split's interval and the splits' variances. Rev 2 found both and moves them to the private records.
The count of 0 reruns stands, because those records do not change.

**The cautions rule** (guide/cautions.md) asks for an interval with a caution by default. The owner kept
this row under that rule (log of 2026-12-31), and the report's own interval is untouched.

Not rerun: the 20 report snapshots, and the recount of studies. The build's review checks the reports
against the parent commit, and the study readers by running them.
