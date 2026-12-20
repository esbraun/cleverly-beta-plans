# X289 Identify the variance behind the historical clustered SE range

Priority audit row · S3 · [EFA-106, confirmed](https://github.com/esbraun/cleverly-beta-plans/blob/5c9ce2a4dc246d5686493922d33abfa9f6726c1d/external-review/external-follow-up-audit-findings.md#L4669) · docs

## Evidence

The effective-cluster-count section describes a 7% to 17% excess without identifying the earlier variance. At 40 clusters with 20 treated, the reconstructed historical ATT ratio is 1.14435 while the current public ratio is 1.27981 on the same 1,500 joint fits. Under conditional assignment the public ratio is 1.35613. The public comparisons are descriptive and the joint estimates experimental. This is a documentation finding. The separate supported EY0 check saw no alarm at 40 clusters.

[Audited source](https://github.com/esbraun/cleverly-tmle/tree/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e) at `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`.

- [`R-F6-results.md`](https://github.com/esbraun/cleverly-beta-plans/blob/5c9ce2a4dc246d5686493922d33abfa9f6726c1d/external-review/external-follow-up-audit/R-F6-results.md)
- [`briefs/R-F6-design.md`](https://github.com/esbraun/cleverly-beta-plans/blob/5c9ce2a4dc246d5686493922d33abfa9f6726c1d/external-review/external-follow-up-audit/briefs/R-F6-design.md)
- [`briefs/R-F6-worker.md`](https://github.com/esbraun/cleverly-beta-plans/blob/5c9ce2a4dc246d5686493922d33abfa9f6726c1d/external-review/external-follow-up-audit/briefs/R-F6-worker.md)
- [`runs/R-F6/main/logs/rmain-f6-main-a/fixed-summary.jsonl`](https://github.com/esbraun/cleverly-beta-plans/blob/5c9ce2a4dc246d5686493922d33abfa9f6726c1d/external-review/external-follow-up-audit/runs/R-F6/main/logs/rmain-f6-main-a/fixed-summary.jsonl)
- [`runs/R-F6/main/logs/rmain-f6-main-a/cond-summary.jsonl`](https://github.com/esbraun/cleverly-beta-plans/blob/5c9ce2a4dc246d5686493922d33abfa9f6726c1d/external-review/external-follow-up-audit/runs/R-F6/main/logs/rmain-f6-main-a/cond-summary.jsonl)

## First step

Read docs/technical-reference/inference.md:779–783 alongside lines 281–288 and 341–351. Trace the original variance and estimands in X151-F6 separately from the reconstructed equal-mass comparison and current treated-mass ATT calculation.

## Acceptance criteria

- Qualify the historical numbers where quoted by estimator, variance rule, design and evidence source. Explain the current centring and widening, separating median interval changes from ratios of root mean variance to empirical spread.
- Check each retained number against its source and link the relevant measurements. Keep experimental ATT separate from supported EY0. Avoid a universal bound, a new coverage verdict or a calibration claim from the descriptive ratios. Run targeted documentation checks.
