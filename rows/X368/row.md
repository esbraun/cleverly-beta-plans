---
priority: S4
title: [Four refuter calibration studies cannot run on current main](scope.md)
status: claimed in [batch N](../../handoffs/batches/N.md)
owner: local builds
next: confirm the finding on main, then the batch's short plan
---

## Log

- 2026-12-28: X368 opened from X355's replay of the registered studies and ranked S4. The workers of the refuter calibration studies write a fit's configuration as JSON, and the configuration has held a `frozenset` since X341. Every trial raises. No shipped number is wrong, and the committed results stand.
- 2026-12-29: claimed in batch N.
