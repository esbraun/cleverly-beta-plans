# X286 Limit missingness tilt validation to measured shifts

Priority audit row · S1 · [EFA-103, confirmed](https://github.com/esbraun/cleverly-beta-plans/blob/2d6b6ff0f75a9ab272b2b5080f71f7362f269d7b/external-review/external-follow-up-audit-findings.md#L4492) · fix

## Evidence

The interval reading is licensed at the default endpoint −2 and custom 5, outside the registered 95% grid of −1, 1 and 2. The full explanation cites the grid. The short summary and figure notes omit the qualification. The 80% request at 1 exposes another unchecked dimension. No numerical coverage failure is inferred.

[Audited source](https://github.com/esbraun/cleverly-tmle/tree/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e) at `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`.

- [`G-tilt-scope-results.md`](https://github.com/esbraun/cleverly-beta-plans/blob/2d6b6ff0f75a9ab272b2b5080f71f7362f269d7b/external-review/external-follow-up-audit/G-tilt-scope-results.md)
- [`reviews/G-tilt-scope-challenge.md`](https://github.com/esbraun/cleverly-beta-plans/blob/2d6b6ff0f75a9ab272b2b5080f71f7362f269d7b/external-review/external-follow-up-audit/reviews/G-tilt-scope-challenge.md)
- [`DG-reproduction.md`](https://github.com/esbraun/cleverly-beta-plans/blob/2d6b6ff0f75a9ab272b2b5080f71f7362f269d7b/external-review/external-follow-up-audit/DG-reproduction.md)
- [`runs/G/tilt-scope.jsonl`](https://github.com/esbraun/cleverly-beta-plans/blob/2d6b6ff0f75a9ab272b2b5080f71f7362f269d7b/external-review/external-follow-up-audit/runs/G/tilt-scope.jsonl)
- [`runs/target-review/tilt.jsonl`](https://github.com/esbraun/cleverly-beta-plans/blob/2d6b6ff0f75a9ab272b2b5080f71f7362f269d7b/external-review/external-follow-up-audit/runs/target-review/tilt.jsonl)

## First step

Trace sensitivity/missingness.py:566–601,637–700 to the signed cells in validation/_interpretation.py. Compare X176-F1 without transferring its magnitude rule to signed tilts.

## Acceptance criteria

- Resolve interval evidence by estimand, direction, signed shift and confidence level. Retain the parent at zero and require explicit justification for any extension beyond the registered cells.
- Exercise singletons −2, 5 and 1, mixed and default sweeps, the 80% request and both explicit directions. Preserve measured positives and distinguish descriptive rows.
- Check short and full summaries, object readings, stored figure notes and exports. Coordinate the separate descriptive-status export correction in X282.
