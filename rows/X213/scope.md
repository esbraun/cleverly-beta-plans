# X213 Correct the account of clustered ATT evidence

Priority audit row · S3 · [EFA-030, confirmed](https://github.com/esbraun/cleverly-beta-plans/blob/8f829393a2b411a56e8854304606dcec0bc6d42e/external-review/external-follow-up-audit-findings.md#L1373) · docs

## Evidence

The inference reference says no registered study measures clustered ATT with within-cluster treatment variation. The 3,000-replicate unequal-share example at ten clusters measured it, with an SE ratio of 1.77955 outside the accepted band. The sparse-arm study also reports an individual-treatment example. These measurements do not license a supported label.

[Audited source](https://github.com/esbraun/cleverly-tmle/tree/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e) at `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`.

- [`R-evidence.md`](https://github.com/esbraun/cleverly-beta-plans/blob/8f829393a2b411a56e8854304606dcec0bc6d42e/external-review/external-follow-up-audit/R-evidence.md)
- [`reviews/X151.md`](https://github.com/esbraun/cleverly-beta-plans/blob/8f829393a2b411a56e8854304606dcec0bc6d42e/external-review/external-follow-up-audit/reviews/X151.md)
- [`R-primary-results.md`](https://github.com/esbraun/cleverly-beta-plans/blob/8f829393a2b411a56e8854304606dcec0bc6d42e/external-review/external-follow-up-audit/R-primary-results.md)

## First step

Trace the primary ATT declaration through the row-level assignment in few_cluster_point_laws.py and the committed performance test. Separately check the sparse-arm ATT mask and the registered and amended verdicts.

## Acceptance criteria

- Correct technical-reference/inference.md lines 341–342 and reconcile the user guide and F44. Name the measured designs, the calibration failure, and the remaining evidence gap. Distinguish the original mutation failure from the amended pass.
- Verify statements against committed records, including a control that would fail if the individual assignment were silently relabelled cluster-wide. Preserve experimental status and the X151 ownership of the statistical limits. No estimator or threshold change.
