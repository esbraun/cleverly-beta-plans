# X235 Attach the failed high-arm limit to its three-arm fit

Priority audit row · S3 · [EFA-052, confirmed](https://github.com/esbraun/cleverly-beta-plans/blob/ceecd663b0d05f4bad9acdface4f7c8b97741fd0/external-review/external-follow-up-audit-findings.md#L2314) · fix

## Evidence

The failed ey[high] truth check belongs to D10.three_arm. The decision table and quantitative limit instead identify binary D10.outcome. They quote .9225. The archived coverage is 741/800 or .92625 and still fails the gate. The three-arm fit has a qualitative warning.

[Audited source](https://github.com/esbraun/cleverly-tmle/tree/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e) at `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`.

- [`reviews/D-missing-citations.md`](https://github.com/esbraun/cleverly-beta-plans/blob/ceecd663b0d05f4bad9acdface4f7c8b97741fd0/external-review/external-follow-up-audit/reviews/D-missing-citations.md)
- [`runs/D-scope/rows.md`](https://github.com/esbraun/cleverly-beta-plans/blob/ceecd663b0d05f4bad9acdface4f7c8b97741fd0/external-review/external-follow-up-audit/runs/D-scope/rows.md)
- [`runs/D-scope/checks.json`](https://github.com/esbraun/cleverly-beta-plans/blob/ceecd663b0d05f4bad9acdface4f7c8b97741fd0/external-review/external-follow-up-audit/runs/D-scope/checks.json)

## First step

Trace tests/studies/evidence/support_dispositions.py lines 501–509 through src/cleverly/_support_rows.py lines 2956–2958 and 3440–3464. Compare the high-arm record on line 15 of tests/canonical/drtmle_composite/performance-tests.csv.

## Acceptance criteria

- Remove the unrelated numerical caveat from the binary case. Align the quantitative statement and failed disposition with the affected three-arm DR-TMLE row, retaining the warning and the failed verdict.
- Check both public rows against the keyed record, including the scenario, implementation, arm, number of replications and displayed rounding. Preserve separate ordinary TMLE evidence.
