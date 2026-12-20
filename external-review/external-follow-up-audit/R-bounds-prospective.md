# External follow-up audit findings

- Auditor: Codex, R historical recovery
- Date: 2026-12-19
- cleverly-tmle commit: e42b72ba6b8aea7dde178f4c02ab8eb85654a62e
- PyPI version checked: none in this packet
- Machine: prospective declaration only, record the released GCP environment
- Time spent: design checkpoint, R

## Summary

**The first pilot failed its eligibility gate.** No supported issue occurred
on either automatic-bound configuration. The [paired controls](runs/R-bounds/control.jsonl)
isolated the two reasons for experimental support and reached the supported
route for each adjustment. They supplied no draws on the historical law.
This [prospective protocol](briefs/R-bounds-prospective.md) keeps all earlier
evidence, future draws and thresholds separate. It measures what intervals a
user actually receives under the p13 law, and how often a supported interval
is available. A check on supported interval coverage needs at least 500 such
issues in the individual cell. No additional pilot, smoke or production result
is reported here.

## Regression of earlier fixes

| earlier id | still reproduces? | close variant fails? | EFA id |
| --- | --- | --- | --- |
| X182-F5 | Historical p13 commands pending. On both checked allocation profiles the narrow bounds carry a truncation explanation. | No failure on the fixed controls. When both bounds leave all fitted propensities untouched, the automatic choice and (.05,.95) have the same count but different explanations. The historical population checks remain open. | — |

## Coverage

The [review](R-bounds-pilot-results.md) and
[original design](briefs/R-bounds-main.md) distinguish the historical smoke,
the 30 excluded p13 attempts and the 12 fixed controls. In the latter JSONL
the supported rows have seven named mutation checks. The experimental rows
have the six common checks. The seventh checks the ordinary support sentence
only where present. All applicable checks passed. No inferred coverage
comparison uses those records.

The former pilot tested whether the historical law itself demonstrates
supported issuance in both automatic settings. The answer for that pilot
was no. With no change to that law, the revised question separates the
availability of the label from the accuracy of the intervals that issue.
The primary pooled screen is relevant even when all intervals are
experimental. It then describes performance under an explicit qualification.
A sparse-arm support reason and an emitted Python warning are distinct.
Record both. An absent supported group is a result about availability and
leaves supported calibration unresolved.

## Open questions

The [new excluded pilot](probes/R/bounds_next.py) is the only proposed next
fit assignment. It checks the revised reader against live p13 output and
measures capacity for the indivisible 200-fit historical commands. Require
a fresh review of its results and the no-fit smoke before production. Keep
the failed gate visible even on any later release. An independently reviewed
prospective decision remains necessary. The old worker does not implement
these release conditions.
