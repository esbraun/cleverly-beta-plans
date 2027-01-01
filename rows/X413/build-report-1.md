# X413 build report 1

## Open questions

1. Should `limits_bind` fire at exactly 0.65 for a shown longitudinal coefficient? Section 2.2 says “over” in the table and “0.65 or more” for stored reach. The existing withholding rule leaves this example shown. I computed the size and left the caution decision open.

```python
from cleverly.inference.influence import bound_hides
r = 0.65
print(bound_hides(0.96, r), r > 0.65, r >= 0.65)
# False False True
```

2. X385 ratio wording stays open as requested. Check `inference/results.py:1440,2383`, `inference/influence.py:3002,3047,5196,8309`, `estimators/tmle.py:13540–13614` and `longitudinal/estimator.py:3119,7207–7247`. The sentence at `inference/influence.py:3110` specifically describes a difference.

## Stopping point and departures

**Steps 0 and 1 only. Resume at step 2.** I stopped at the tested boundary for this context. Neither new module is imported by an estimator. No existing code, test, label, warning, refusal, floor, numerical result or public output was edited. There was no commit or push.

- [Progress](build-progress.md) records the handoff. [Anchor inventory](evidence/build/anchors.txt) follows the line changes from `83bee4ba` to `ed1d27b3` and includes the mapping rows. This is a source check. Fit-by-fit verification remains.
- The order and degenerate tests exercise arrays and constructed estimates. Real fit and reversed capability exports require step 2. The timing uses cached retargeting so no learner runs in the timed part.
- Tests ran serially to stay within the process cap while two initial PowerShell reads remained pending. Commands subsequently ran through the command shell.
- The mapping's 28 statuses remain 20 withheld and 8 shown. Use `estimators/dose_response.py:1462` for the density subset and `_support.py:4846` and the target checks below 6639 for unmatched configurations. Line 4870 itself handles a learned rule.

## Reasons since the plan

| Row | Destination on BASE |
| --- | --- |
| X352 | Missing or incompatible policy records get a `few_events` check-unavailable note. Indistinguishable policies get `few_rows` 0 and retain the no-evidence sentence. Hidden variance in ratios and attributable measures gets `few_events`, distinguishing added and flagged variance. A withheld tilt stays withheld. See `inference/results.py:1187,2594` and `inference/influence.py:3142`. |
| X385 | A constant level withholds the affected mean. A shown difference using it gets `few_events` 0. Pending floor verification belongs with `few_clusters`, with no new theory mark. |
| X338 | Coefficients can take `truncated_cumulative_plugin`. Keep withholding. High reach on a shown coefficient belongs to `limits_bind`. |
| X408 | Every follower failed in a sum of incidences uses `constant_node_plugin`. Keep no interval. |
| X392 | Known assignment log-ratio projection changes add no separate caution. Retain applicable cluster floors. |

## Changes and checks

- `src/cleverly/inference/thin_data.py:14,55,78,109,132` implements fractional crossing blocks, half-weight followers, one-follower shift, staying probability and unseen error. Lines 158, 205, 225, 245, 266, 283 and 301 cover directional limits, fold counts, split, bias, rarer events, variance concentration and cumulative reach.
- `src/cleverly/_cautions.py:11,66,131,152,181` adds the internal code and advice table, frozen record, merge, overlap and fold-size readings. No X412 import.
- `tests/unit/test_thin_data.py` adds the following nine passing tests. [Mutation output](evidence/build/mutations.txt) records ten independent changes caught in memory.

| Line and test | Witness or mutation |
| --- | --- |
| 16 limited prefix | 0.4375 followers and 7.3125 / √8 shift. Caught replacing h by cg, limited g in either count, omitted stay, whole or row-cut block and doubled observation weight. Review example gives 13. |
| 46 trial order | Eligible counts 27, 33, 33 give 11.30390625 and identical record and sentence in three orders. Raising to 12 removes the record. |
| 64 one follower alone | 25 followers and shift 2. Shift 1 removes the record. Four standard deviations fails. |
| 82 directional limits | Upper alone and opposing limits each give 1.6. No clipping gives zero. Net cancellation and discarded stored reach fail. |
| 98 folds and events | Zero weight versus ten units, clustered Kish count, 10/90 and 20/80 versus 40/60 splits, equal weights, 9 versus 10 events or non-events and concentrated versus even variance. |
| 118 degenerate counts | Empty arm, singleton, flat curve, zero and unit chances and missing divisors. |
| 138 merge | A shift of 3 outranks 6 followers in the same arm. Removing it restores the first count. |
| 147 inference | One unit retains the fold warning record at zero width, ten remove it. Export unchanged. A withheld point remains, and a coefficient at ratio 0.96 and reach 0.7 stays shown. |
| 168 near ties | Moving the gap from 5 × 10⁻¹⁰ to 2 × 10⁻⁹ separates the block. |

[Comparison](evidence/build/compare.txt) with `rev3/simple.py` used 500 synthetic panels with one to four visits, tied and varying chances, limits, observation weights and cluster sums. **Zero decision differences in 1,250 visits.** Floating results differed in 858 half counts and 493 shifts. Maximum absolute differences were 3.02 × 10⁻¹⁴ and 6.04 × 10⁻¹⁴. The implementation sums by block. Empty or zero-mass half counts and shifts without a positive standard error return no reading.

Initial overhead was 5.87%. Skipping equal-key sorts and unchanged limits brought the two-arm counts to 0.144 ms against 10.934 ms for a 10,000-row learner-free retarget, **1.32%**. This only measures common chances. Varying-score and integrated costs remain unchecked.

## Replay, study and shared functions

No replay or study ran. No registered key was chosen or drawn. The pending replay must compare all public text too and detect changes to one variance by `nextafter`, a refusal, a warning, a licence and a verdict. All capability cases, examples and random fits remain.

The planned study reads `poor_overlap` from shown means and differences, with 2,000 silent draws per estimate or 10,000 draws per law. Protection needs 1,766 covers or, when short, silent misses at most 4% of all draws. Quiet needs at most 10% firing on sound laws. Keep F16 outside gates, off/on controls per kind, a 15 CPU-hour cap and review before running. The module, development smoke run and runner brief remain.

No function edited so far overlaps X395, X396 or X412. For the remaining work watch these shared sites.

- X395 has `ratio_estimates`, `median_estimates`, `interval_reference`, `_carry_cell_status`, `_average_over_folds`, `_rebuilt` and `_ratio_contrasts`.
- X396 has `smooth_contrast`, `_difference_of_means`, `_input_reason`, `median_derived`, `median_estimates`, `apply_leverage`, `interval_reference` and `_critical_std_error`.
- X412 supplies `interval_check_refusal(result, name)` and `interval_check_call(result, name)`. Defer command selection until that branch is available.

## Resume and command results

Start with `ParameterEstimate` at `inference/influence.py:2442`, its signature at 4457, cache at 4001, median at 6355 and exact replay at `longitudinal/estimator.py:17370`. Preserve public output including `support`. Keep unavailable checks separate from clear readings. The later printer switch must distinguish X352's missing records and X385's zero-event differences, and preserve the diagnostic spread on mixed X408 tables. Do not reuse the difference sentence for ratios.

| Command | Last result |
| --- | --- |
| `python plans/rows/X413/evidence/build/anchors.py` | HEAD 28, eight shown |
| `python plans/rows/X413/evidence/build/compare.py` | percent 1.3163098322455014 |
| `python plans/rows/X413/evidence/build/mutations.py` | ignore stored reach directional_limits caught |
| `pytest -q -p no:cacheprovider --basetemp=../tmp/thin4 tests/unit/test_thin_data.py` | 9 passed in 0.93s |
| `ruff check --no-cache` on the three new files | All checks passed! |
| `mypy --cache-dir ../tmp/mypythin` on the same files | Success, no issues found in 3 source files |
| `python tools/plans_check.py` in plans | 0 errors, 5 archive commit warnings |

Steps 2–7 remain, including all route and second-path tests, replay, study preparation, module registration, static tier, memory guards and reviewed-function checks. No existing test failed in the focused run. No BASE test was needed.
