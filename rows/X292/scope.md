# X292 Describe trial penalty path lengths

Priority audit row · S3 · [EFA-109, confirmed](https://github.com/esbraun/cleverly-beta-plans/blob/5d344997e66a88218b47f7375f2ef42806e79dd6/external-review/external-follow-up-audit-findings.md#L4751) · fix

## Evidence

Both 600-row trial encodings plan 60 paths of 100 penalties each. Each observed 50 full inner paths plus ten prefixes through the selected penalty. The actual grids contain 5,031 and 5,014 points. Learner counts matched at 75. Neither optimizer iterations nor elapsed time follow from these totals.

[Audited source](https://github.com/esbraun/cleverly-tmle/tree/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e) at `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`.

- [`R-res-early-pilots.md`](https://github.com/esbraun/cleverly-beta-plans/blob/5d344997e66a88218b47f7375f2ef42806e79dd6/external-review/external-follow-up-audit/R-res-early-pilots.md)
- [`reviews/R-res-early-challenge.md`](https://github.com/esbraun/cleverly-beta-plans/blob/5d344997e66a88218b47f7375f2ef42806e79dd6/external-review/external-follow-up-audit/reviews/R-res-early-challenge.md)
- [`runs/R-res-early/midcodes.jsonl`](https://github.com/esbraun/cleverly-beta-plans/blob/5d344997e66a88218b47f7375f2ef42806e79dd6/external-review/external-follow-up-audit/runs/R-res-early/midcodes.jsonl)
- [`runs/R-res-early/midcat.jsonl`](https://github.com/esbraun/cleverly-beta-plans/blob/5d344997e66a88218b47f7375f2ef42806e79dd6/external-review/external-follow-up-audit/runs/R-res-early/midcat.jsonl)

## First step

Compare estimators/atmle_result.py:1087–1095 with atmle.py:2029–2046 and the singleton case. Trace both serial and parallel solvers.

## Acceptance criteria

- Describe the maximum grid size, selection folds and actual final fit rule. Account for degenerate grids. Keep learner-fit counts distinct from solver paths and iterations.
- Exercise a short selected prefix, a full prefix and the singleton case. Verify emitted notes against passed grids, including supported parallel settings. Preserve planned and actual learner counts and point results.
