# X236 Reconcile DR-TMLE result tables with the registered values

Priority audit row · S3 · [EFA-053, confirmed](https://github.com/esbraun/cleverly-beta-plans/blob/ceecd663b0d05f4bad9acdface4f7c8b97741fd0/external-review/external-follow-up-audit-findings.md#L2342) · fix

## Evidence

The technical reference for one inconsistent nuisance prints different values in its overview and measured table. For the cross-fitted GLM example the overview gives a standard error ratio of 1.1908 and coverage .9820. The detailed values and registered file give 1.1822 and .9813 at the same precision. The interpretation survives the correction.

[Audited source](https://github.com/esbraun/cleverly-tmle/tree/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e) at `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`.

- [`reviews/D-missing-citations.md`](https://github.com/esbraun/cleverly-beta-plans/blob/ceecd663b0d05f4bad9acdface4f7c8b97741fd0/external-review/external-follow-up-audit/reviews/D-missing-citations.md)
- [`runs/D-scope/studies.jsonl`](https://github.com/esbraun/cleverly-beta-plans/blob/ceecd663b0d05f4bad9acdface4f7c8b97741fd0/external-review/external-follow-up-audit/runs/D-scope/studies.jsonl)

## First step

Compare docs/technical-reference/method-evidence/dr-tmle-one-inconsistent-nuisance.md lines 106–119 and 138–187 to tests/canonical/drtmle_one_wrong/properties.csv. Also check the arm control and the two sample-size ladders.

## Acceptance criteria

- Refresh every affected number from the correct keyed record, including limits. Keep positive, conservative, diagnostic and control roles distinct and preserve the decisions.
- Check both displays against a shared source at the printed precision. Allow rounding noise while catching changed counts or intervals. No new draws or dependency pins are needed.
