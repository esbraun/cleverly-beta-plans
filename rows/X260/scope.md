# X260 Align five method narratives with current tables

Priority audit row · S3 · [EFA-077, confirmed](https://github.com/esbraun/cleverly-beta-plans/blob/3d5a2fa0d6aae24840e94b0d85949c673f588178/external-review/external-follow-up-audit-findings.md#L3425) · docs

## Evidence

Canonical, multi-arm, stratified and randomized missing-outcome DR-TMLE pages and the selector C-TMLE page still describe earlier results. Some claim that passing cells failed.

[Audited source](https://github.com/esbraun/cleverly-tmle/tree/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e) at `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`.

- [`D-limits-results.md`](https://github.com/esbraun/cleverly-beta-plans/blob/3d5a2fa0d6aae24840e94b0d85949c673f588178/external-review/external-follow-up-audit/D-limits-results.md)
- [`D-residual-results.md`](https://github.com/esbraun/cleverly-beta-plans/blob/3d5a2fa0d6aae24840e94b0d85949c673f588178/external-review/external-follow-up-audit/D-residual-results.md)
- [`reviews/D-limits-challenge.md`](https://github.com/esbraun/cleverly-beta-plans/blob/3d5a2fa0d6aae24840e94b0d85949c673f588178/external-review/external-follow-up-audit/reviews/D-limits-challenge.md)

## First step

Follow the five linked page and heading pairs in EFA-077 back to the exact measured cells.

## Acceptance criteria

- Reconcile each narrative with the current implementation, property, reading and verdict. Check gap magnitudes as well as which criterion failed.
- Distinguish historical reruns and diagnostics, including the separate derivative history. Keep the underpowered paired leg explicit.
- Check prose after regeneration even when the table already matches. Preserve the separately scoped D10 and case-control corrections.
