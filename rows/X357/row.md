---
priority: S2
title: Count a policy's followers by the part of the estimate they carry
status: stopped before plan, ordinary labels at risk
owner: local builds (plan)
next: owner decision on label losses in [the probes](probes/results.md). Statistical
---

## Log

- 2026-12-28: X357 opened.
- 2026-12-30: claimed for the plan.
- 2026-12-30: S1 provisionally by the [severity table](../../external-review/codex-deep-review.md). Supported nominal 95% intervals cover .874 and .906 in the subset without flagged cells of [the original probe](../X353/probes/results.md), a potential silent interval error. Verify shipped intervals and warnings before confirming.
- 2026-12-30: Corrected to S2. The [reproduction](probes/results.md) finds .885 on supported intervals, but the fit warns specifically about extrapolation and sparse influence. The label conflicts with those warnings. This is misleading output on a narrower path, short of the silent S1 case in the [follow-up table](../../external-review/external-follow-up-audit.md).
- 2026-12-30: Stopped before plan. The count and variance screens both remove supported labels on ordinary covering controls. [Measured costs and oracles](probes/results.md). Recommend keeping current behavior until the owner weighs the losses.
