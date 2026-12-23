---
order: 186
priority: S2
title: [Bound latent tie sampling in continuous survival sensitivity](scope.md)
status: S2 EFA-020 verification on `codex/x203-ties` @ c146f11ffe7
owner: Codex X203
next: Verify the sampler, budget and public surfaces on GCP.
fix: S2.6 | X203 | EFA-020 · Bound continuous survival tie replay | [acceptance checks](scope.md#acceptance-criteria) and merge | Codex X203
---

## Log

- 2026-12-23: Codex X203 claimed EFA-020. Confirmed the global subset table at library 6a08da3dad96, lines 491–508.
- 2026-12-23: Claim #2208 merged. Plan rev 1 @ 0b2515b8bba3 on codex/x203-plan.
- 2026-12-23: Plan #2210 merged at 41c087be9766. Adopted numerical test obligations and passed formal review.
- 2026-12-23: Implemented sampler and guard, strengthened threshold tests after review and passed fresh repeat review. Docs impact passed.
- 2026-12-23: Fixed all three documentation findings and passed independent repeat review and docs impact on c146f11ffe7. Waiting for shared GCP capacity.
- 2026-12-23: Started GCP verification of c146f11ffe7. No study or local queue item.
