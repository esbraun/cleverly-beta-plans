# X182-F5 p13 independent challenge

**Close the planned reads with no confirmation.** Preserve three all-issued coverage alarms and two bias signals in the scorecard. All five supported coverage comparisons remain unavailable. I found no decision error or new supported-interval defect.

I reviewed the [main interpretation](../R-bounds-next-main-results.md), [historical note](../R-bounds-next-history-results.md), [authorization](../briefs/R-bounds-next-release.json), [prospective rules](../briefs/R-bounds-prospective.md), [reader](../probes/R/bounds_stats.py) and [eligibility checks](../probes/R/bounds_next_data.py) at plans `504e960e311cea6dd8d48e194efad8ee2a59e465`. I used the verified summaries and source, relying on the coordinator for archive and checkpoint verification. I did no recomputation, fitting or raw-record analysis.

## Could any cell require a fresh look?

The [main summaries](../runs/R-bounds-next-main/logs/rmain-boundsnext-main-a) use production revision `079cee0bfbed8764e76a25c87eb3ca2b9b3052aa`. Each reports 4,000 issued intervals, all experimental, with no mechanical review flag. The pooled comparison therefore measures only experimental performance. The identical experimental group is descriptive. The five settings share indexed draws and must stay separate.

| Setting | Pooled hits | Upper 99% endpoint | Shortened hits | Coverage screen | Bias screen |
| --- | ---: | ---: | ---: | --- | --- |
| Tight, full | 3,477 | .882658 | 1,191 | Alarm | No signal |
| Tight, omitted | 3,356 | .853682 | 1,109 | Alarm | Positive |
| Auto, full | 3,866 | .973394 | 1,774 | No clear alarm | No signal |
| Auto, omitted | 3,785 | .955024 | 1,763 | No clear alarm | Negative |
| Mild, full | 3,743 | .945337 | 1,494 | Alarm | No signal |

All five shortening controls passed on their original denominators, including the required loss of at least five percentage points. Both signed bias mutations passed in every pooled comparison. Automatic bounds with omission are the strongest challenge to closure. Coverage .94625 is below .95, but the upper limit .955024 exceeds .952. Mild's upper limit falls below .948. Neither falls in the inclusive confirmation region. The main-only bias rule supplies no additional trigger. Every group records `request_4R=false`.

The failed original pilot gate remains recorded. In every main cell, supported issuance was 0/4,000 with exact 99% upper limit .001324. This is a limit on availability. Conditional supported coverage has denominator zero, below the required 500. The supported rows correctly retain `interpretation_held=true`. The absence of mechanical holds does not clear these comparisons.

## Labels, warnings and prior exposure

Both tight cells retained influence-curve inference with experimental support for truncation. Mild also carried the sparse-arm limitation. All three alarm settings recorded Python warnings on every draw. The automatic cells had sparse-arm status throughout, with warnings on only 374 and 315 fits. A quiet fit can still be experimental. For precision, describe the truncation reason as **recorded in support metadata**. These summaries verify emitted warnings and stored reasons, without testing how a particular interface rendered them.

The [history summaries](../runs/R-bounds-next-history/logs/rmain-boundsnext-history-a) agree with the historical note. All three old label sets changed from supported to experimental. Both fixed settings preserved the printed numerical fields. Automatic coverage moved from .920 to .960. The [archived script](../../library-audit-2026-12-06/evidence/X182/probes/p13_g_bounds_smoke.py) suppresses warnings and prints aggregates. The count-dependent variance and reference changes are consistent with the difference, but the output cannot identify individual switches, a paired uncertainty estimate or a causal contribution from each change. Keep the historical simulated truth separate from main quadrature. History, controls and excluded pilots add no eligible observations and cannot trigger another look.
