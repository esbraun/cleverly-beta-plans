# X298 Budget for projection width

Priority audit row · S3 · [EFA-115, confirmed](https://github.com/esbraun/cleverly-beta-plans/blob/bc6193ff2b94b786393f312e3ec29c17be8f3dee/external-review/external-follow-up-audit-findings.md#L5124) · fix

## Evidence

A 466-term point TMLE fit passed at 37,735,200 bytes above prepared data. Its design and influences alone occupied 74,560,000 disjoint bytes before reporting. One byte less refused before learning. All 30 fits and all estimates matched the native case. No RSS ceiling or crash is inferred.

[Audited source](https://github.com/esbraun/cleverly-tmle/tree/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e) at `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`.

- [`reviews/R-projection-result.md`](https://github.com/esbraun/cleverly-beta-plans/blob/bc6193ff2b94b786393f312e3ec29c17be8f3dee/external-review/external-follow-up-audit/reviews/R-projection-result.md)
- [`briefs/R-projection-warm.md`](https://github.com/esbraun/cleverly-beta-plans/blob/bc6193ff2b94b786393f312e3ec29c17be8f3dee/external-review/external-follow-up-audit/briefs/R-projection-warm.md)
- [`probes/R/res_early.py`](https://github.com/esbraun/cleverly-beta-plans/blob/bc6193ff2b94b786393f312e3ec29c17be8f3dee/external-review/external-follow-up-audit/probes/R/res_early.py)
- [`runs/R-res-early/inter30n10warm.jsonl`](https://github.com/esbraun/cleverly-beta-plans/blob/bc6193ff2b94b786393f312e3ec29c17be8f3dee/external-review/external-follow-up-audit/runs/R-res-early/inter30n10warm.jsonl)
- [`runs/R-res-early/linear70n10warm.jsonl`](https://github.com/esbraun/cleverly-beta-plans/blob/bc6193ff2b94b786393f312e3ec29c17be8f3dee/external-review/external-follow-up-audit/runs/R-res-early/linear70n10warm.jsonl)
- [`R-res-early-projection.md`](https://github.com/esbraun/cleverly-beta-plans/blob/bc6193ff2b94b786393f312e3ec29c17be8f3dee/external-review/external-follow-up-audit/R-res-early-projection.md)

## First step

Trace the single target stem in estimators/tmle.py:5513–5527,7173–7194 and the per-estimate vectors in estimators/_memory.py:324–340 through the preview and actual guard. Map overlapping phases, including basis evaluation and coefficient influence storage.

## Acceptance criteria

- Use resolved widths in both preview and admission. Account for the peak live estimator arrays including intermediates and repeats. Distinguish prepared arrays, learner memory and views that share backing storage.
- Verify both old limits refuse before learning on this case. Check the new boundary and an ample budget, small Linear and wide interaction bases, single and repeated draws, totals and displayed notes. Preserve estimates and inference. Distinguish X159-F5’s actual allocations.
