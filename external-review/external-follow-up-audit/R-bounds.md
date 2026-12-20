# External follow-up audit findings

- Auditor: Codex, R historical recovery
- Date: 2026-12-19
- cleverly-tmle commit: e42b72ba6b8aea7dde178f4c02ab8eb85654a62e
- PyPI version checked: none in this packet
- Machine: source review only. Record worker environment at dispatch.
- Time spent: preparation checkpoint, R

## Summary

This packet covers the p13 sampling evidence behind
[X182-F5](../library-audit-2026-12-06/findings/X182-F5.md).
[R-final-slice](R-final-slice.md) owns p12, including the fixed-frame boundary and
cross-fitting probes. The old smoke measured intervals before the label changed.
Its 200 draws and rounded Monte Carlo truth can reproduce the old comparison but
cannot settle calibration. The [excluded pilot](briefs/R-bounds-pilot.md) and
[fresh protocol](briefs/R-bounds-main.md) separate this question from the label
contract. No launch or finding is implied.

## Regression of earlier fixes

| earlier id | still reproduces? | close variant fails? | EFA id |
| --- | --- | --- | --- |
| X182-F5 | Pending p13. Look for an experimental label with a truncation explanation at (0.3, 0.7) even when both logistic models are correct. | Pending a milder bound and the auto comparison with the quadratic term omitted. Inspect supported intervals separately from all issued intervals. | — |

## Coverage

The [source](../library-audit-2026-12-06/evidence/X182/probes/p13_g_bounds_smoke.py)
has Git blob `80348dbc7579d442a16c58d0630cafefea75c810`. The
[manifest](probes/R/bounds_plan.py) pins it and all three archived stdout files.
The following are **old** smoke readings, never new results.

| p13 arguments | previous label | coverage (MCSE) | bias (MCSE) |
| --- | --- | --- | --- |
| 0.3 correct | supported | .885 (.023) | −.0008 (.0017) |
| 0.3 wrong | supported | .840 (.026) | .0083 (.0018) |
| auto correct | supported | .920 (.019) | −.0026 (.0022) |

The p13 normal covariate has unbounded support. Do not transfer p12's propensity
range or truncated fraction here. The historical command took a lower limit and
constructed a symmetric pair. Omitting W² changes the adjustment for *both*
learners. The treatment logit remains linear in W. Independent ATE truth needs
the untruncated population distribution in every cell.

At the pin, `src/cleverly/_support.py:3596-3661,3952-3998` checks a fixed
bound against both the studied limit and the default pair. For the mean family
`src/cleverly/utils/bounds.py:126-175` gives a lower default of about .01471
at n=2,000. The matched T01.binary threshold is .01. Both .05 and .3 are
narrower. Inspect the actual reason and any additional inference limits on
each returned estimate. A warned experimental interval missing nominal
coverage belongs in the scorecard. A numerical miss alone would not establish
that the original label defect returned. Investigate an auto supported miss
against the existing weak-overlap evidence before assigning a new ID.
