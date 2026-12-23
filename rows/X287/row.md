---
order: 270
priority: S1
title: [Check the target of percentile bootstrap support](scope.md)
status: S1 EFA-104 fix, implementation reviewed, docs reviewed, GCP green, cleverly-tmle #1286 merged, main verified
owner: Codex X287
next: Complete.
---

## Log

- 2026-12-22: Claim and plan #2158. Independent review at 15fdffc334ad found no issues.
- 2026-12-22: Plan review #2159. Implementation review clear, docs review requested a learner validation link.
- 2026-12-23: #2161 and #2167 recorded review and integration. Resolved the library #1276 reference conflict. GCP checks exposed a binary alias fixture mismatch, corrected at 9a8e882c81d.
- 2026-12-23: #2183 and #2185 recorded GCP validation and the validation grid correction. The 200-refit cases distinguish the ATE from each arm and RR, including joint requests, labels, reasons, exports and unchanged analytic and numerical results. GCP passed 549 checks, Ruff and mypy. Three focused page-count checks passed. VM and disk deletion verified.
- 2026-12-23: [Library #1286](https://github.com/esbraun/cleverly-tmle/pull/1286) merged de3bc7aa1c19 as cd05a8457baa after [PR CI](https://github.com/esbraun/cleverly-tmle/actions/runs/51317458679), docs impact and verification passed. T01.binary and T31 measured only the ATE. No study or evidence artifact changed.
- 2026-12-23: [Main CI](https://github.com/esbraun/cleverly-tmle/actions/runs/51332978325) passed on the merge. Closed-PR cleanup passed.
