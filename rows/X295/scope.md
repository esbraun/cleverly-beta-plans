# X295 Include fixed fold-worker memory in both formulas

Priority audit row · S3 · [EFA-112, confirmed](https://github.com/esbraun/cleverly-beta-plans/blob/f9fe03124f045c51ec9b7972147deec3ec4eafbe/external-review/external-follow-up-audit-findings.md#L4951) · docs

## Evidence

For ten-fold IPSI at four jobs the forecast includes 453 MiB once before the margin. Omitting it gives 2,323,792,707 bytes against the recorded 2,965,049,359. All three four-job budgets admitted their calls. The arithmetic concerns the documented forecast only.

[Audited source](https://github.com/esbraun/cleverly-tmle/tree/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e) at `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`.

- [`reviews/R-ipsi-equation.md`](https://github.com/esbraun/cleverly-beta-plans/blob/f9fe03124f045c51ec9b7972147deec3ec4eafbe/external-review/external-follow-up-audit/reviews/R-ipsi-equation.md)
- [`R-res-early-parallel.md`](https://github.com/esbraun/cleverly-beta-plans/blob/f9fe03124f045c51ec9b7972147deec3ec4eafbe/external-review/external-follow-up-audit/R-res-early-parallel.md)
- [`runs/R-res-early/g15j4small.jsonl`](https://github.com/esbraun/cleverly-beta-plans/blob/f9fe03124f045c51ec9b7972147deec3ec4eafbe/external-review/external-follow-up-audit/runs/R-res-early/g15j4small.jsonl)
- [`runs/R-res-early/g30j4small.jsonl`](https://github.com/esbraun/cleverly-beta-plans/blob/f9fe03124f045c51ec9b7972147deec3ec4eafbe/external-review/external-follow-up-audit/runs/R-res-early/g30j4small.jsonl)

## First step

Compare the technical reference’s longitudinal worker row with longitudinal/_memory_guard.py:16–25 and predict at line 2085. Trace the fixed c(F) value from share through the maximum and margin.

## Acceptance criteria

- State the fixed component once in the parallel fold term in both formulas. Explain units and interpolation, leaving the replicate branch intact.
- Recompute the ten-fold IPSI example and a zero-intercept case from the printed rule with unrounded inputs. Check serial and single-fold behavior and when replicate work dominates. Keep the guard and fitted results unchanged.
