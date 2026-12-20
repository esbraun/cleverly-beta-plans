# X243 Attach the six-level efficiency caveat to categorical policies

Priority audit row · S3 · [EFA-060, confirmed](https://github.com/esbraun/cleverly-beta-plans/blob/49c40ce3c8f58a09fe9390bacbab8b8cb47f9409/external-review/external-follow-up-audit-findings.md#L2623) · fix

## Evidence

The six-level minus-one property failed its efficiency check. Its coverage and SE calibration passed. All four pairs of numerical bounds reached two continuous fits and were absent on the categorical result. A separate sparse-influence warning covered the categorical contrast. The continuous primary warned about other estimates and the continuous property fit emitted no warning. The three calls check attribution only.

[Audited source](https://github.com/esbraun/cleverly-tmle/tree/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e) at `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`.

- [`reviews/D-supplement-challenge.md`](https://github.com/esbraun/cleverly-beta-plans/blob/49c40ce3c8f58a09fe9390bacbab8b8cb47f9409/external-review/external-follow-up-audit/reviews/D-supplement-challenge.md)
- [`reviews/D-g10-refute.md`](https://github.com/esbraun/cleverly-beta-plans/blob/49c40ce3c8f58a09fe9390bacbab8b8cb47f9409/external-review/external-follow-up-audit/reviews/D-g10-refute.md)
- [`probes/D/scope_g10.py`](https://github.com/esbraun/cleverly-beta-plans/blob/49c40ce3c8f58a09fe9390bacbab8b8cb47f9409/external-review/external-follow-up-audit/probes/D/scope_g10.py)
- [`runs/evidence/scope-g10.jsonl`](https://github.com/esbraun/cleverly-beta-plans/blob/49c40ce3c8f58a09fe9390bacbab8b8cb47f9409/external-review/external-follow-up-audit/runs/evidence/scope-g10.jsonl)

## First step

Trace tests/studies/evidence/support_dispositions.py lines 552–560 and src/cleverly/_support_rows.py lines 2973–2979 against canonical longitudinal_mtp properties lines 8 and 23 and both treatment keys.

## Acceptance criteria

- Keep the measured efficiency caveat with the six-level configuration. Update both the study disposition and the public limits. Preserve the separate continuous policy-variance caveat.
- Check the six-level result, both continuous controls and neighboring keys against the actual source cell. Keep sample-specific sparse-influence warnings distinct. Verify all numerical bounds and the recorded verdict.
