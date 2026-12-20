# X234 Separate bias controls from passing DR-TMLE evidence

Priority audit row · S3 · [EFA-051, confirmed](https://github.com/esbraun/cleverly-beta-plans/blob/ceecd663b0d05f4bad9acdface4f7c8b97741fd0/external-review/external-follow-up-audit-findings.md#L2286) · fix

## Evidence

D08 lists two studies for randomized treatment with a missing outcome. The first passes on the ATE and both arm means. In the second, arm bias is a deliberate failure control and the ATE only a diagnostic. The registry lists both as licensing cases.

[Audited source](https://github.com/esbraun/cleverly-tmle/tree/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e) at `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`.

- [`reviews/D-missing-citations.md`](https://github.com/esbraun/cleverly-beta-plans/blob/ceecd663b0d05f4bad9acdface4f7c8b97741fd0/external-review/external-follow-up-audit/reviews/D-missing-citations.md)
- [`runs/D-scope/rows.md`](https://github.com/esbraun/cleverly-beta-plans/blob/ceecd663b0d05f4bad9acdface4f7c8b97741fd0/external-review/external-follow-up-audit/runs/D-scope/rows.md)
- [`runs/D-scope/checks.json`](https://github.com/esbraun/cleverly-beta-plans/blob/ceecd663b0d05f4bad9acdface4f7c8b97741fd0/external-review/external-follow-up-audit/runs/D-scope/checks.json)

## First step

Compare src/cleverly/_support_rows.py lines 2199–2206 and tests/studies/support_cases.py lines 1170–1193 with the declared roles in tests/studies/drtmle_one_wrong_properties.py lines 10–29.

## Acceptance criteria

- Retain the mar-drtmle pass for binary_mar_randomized. Treat the mar_q_wrong_pi_slow diagnostic and bias controls as contextual evidence with their roles explicit.
- Check the public citation and registry against the exact study, scenario, target and role. Preserve the control data and the support of correctly matched positive cases.
