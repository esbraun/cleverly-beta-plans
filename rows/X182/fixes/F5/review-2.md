# X182-F5 plan review 2 (Opus medium, 2026-12-06), and remediation

Resolved from review 1: B1, M1, M2, M4, M5, m1, m3 to m7. No new blocker.

| id | finding | remediation in plan rev 3 |
| --- | --- | --- |
| M-a | The EP curve (`ep_status`) and the score assessment (`_score_support`) build their own labels and read truncated pseudo-outcomes | one helper `truncation_reason`; both call it; witnesses for each; the "if it classifies through `classify`" hedge replaced by the answer |
| M-b | A tag in `Refusal.roadmap` leaks into `support_evidence` and `message()`; no global roadmap rule exists to satisfy | `roadmap=None`; `is_truncation_condition` by text opening; `record_fit` records `roadmap or reason.value` |
| m-a | Pairs passed back resolved from `"auto"` compared by float equality | relative tolerance 1e-9; `"auto"`-fit witnesses for derived RR, band and the sweep row at the fitted pair; `mechanism=True` sweep belongs to F7 |
| m-b | Which pair a multi-group fit checks | each reported group's pair against its own `"auto"`; any uncovered pair triggers |
| m-c | Mediation reads the lower bound only, at `data.n`; doctest calls without the new keywords | lower bound only; keywords default to `"auto"` |
| m-d | `STUDIED_G_BOUNDS` must be per row, not per family | stated |
| m-e | `reads_bounded_probability` is a property; fixtures | fixed; policy fits classified before the fit drop the condition once the nuisance shows the property false |
