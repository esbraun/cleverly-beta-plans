# X288 Bind simultaneous support to the scored target set

Priority audit row · S1 · [EFA-105, confirmed](https://github.com/esbraun/cleverly-beta-plans/blob/2d6b6ff0f75a9ab272b2b5080f71f7362f269d7b/external-review/external-follow-up-audit-findings.md#L4607) · fix

## Evidence

At 10,000 draws T02.binary retains support when ey_obs, par and paf are added singly or together. Existing points and folds agree while the simultaneous bounds change. The study with ten members used an in-sample fit. A 9,999-draw control already withdrew support.

[Audited source](https://github.com/esbraun/cleverly-tmle/tree/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e) at `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`.

- [`D-targets-results.md`](https://github.com/esbraun/cleverly-beta-plans/blob/2d6b6ff0f75a9ab272b2b5080f71f7362f269d7b/external-review/external-follow-up-audit/D-targets-results.md)
- [`reviews/D-targets-challenge.md`](https://github.com/esbraun/cleverly-beta-plans/blob/2d6b6ff0f75a9ab272b2b5080f71f7362f269d7b/external-review/external-follow-up-audit/reviews/D-targets-challenge.md)
- [`DG-reproduction.md`](https://github.com/esbraun/cleverly-beta-plans/blob/2d6b6ff0f75a9ab272b2b5080f71f7362f269d7b/external-review/external-follow-up-audit/DG-reproduction.md)
- [`runs/evidence/band-targets.jsonl`](https://github.com/esbraun/cleverly-beta-plans/blob/2d6b6ff0f75a9ab272b2b5080f71f7362f269d7b/external-review/external-follow-up-audit/runs/evidence/band-targets.jsonl)
- [`runs/target-review/band.jsonl`](https://github.com/esbraun/cleverly-beta-plans/blob/2d6b6ff0f75a9ab272b2b5080f71f7362f269d7b/external-review/external-follow-up-audit/runs/target-review/band.jsonl)

## First step

Trace TMLE._with_simultaneous and the joint support check to the default_fit selector. Compare split, family membership, draw count, reference, scale and level.

## Acceptance criteria

- Keep the measured seven-member band eligible when otherwise valid. Exercise each single addition and all three together. Require matching evidence for the returned family.
- Retain the separate draw-floor control. Test member changes and reorderings with stable marginal results, distinguish the in-sample ten-member study, and check the reported joint claim throughout.
