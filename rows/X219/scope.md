# X219 Check relative effects with restricted treatment adjustment

Priority audit row · S1 · [EFA-036, confirmed](https://github.com/esbraun/cleverly-beta-plans/blob/71154cb5136c5cc3490418eddd764a5340020d56/external-review/external-follow-up-audit-findings.md#L488) · fix

## Evidence

Both in-sample and stacked fits with a valid treatment restriction return supported risk and odds ratios. The cited option study checks ATE.

[Audited source](https://github.com/esbraun/cleverly-tmle/tree/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e) at `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`.

- [`D-verified.md`](https://github.com/esbraun/cleverly-beta-plans/blob/71154cb5136c5cc3490418eddd764a5340020d56/external-review/external-follow-up-audit/D-verified.md)
- [`reviews/D2.md`](https://github.com/esbraun/cleverly-beta-plans/blob/71154cb5136c5cc3490418eddd764a5340020d56/external-review/external-follow-up-audit/reviews/D2.md)
- [`runs/evidence/independent.jsonl`](https://github.com/esbraun/cleverly-beta-plans/blob/71154cb5136c5cc3490418eddd764a5340020d56/external-review/external-follow-up-audit/runs/evidence/independent.jsonl)
- [`runs/D-3/cases.md`](https://github.com/esbraun/cleverly-beta-plans/blob/71154cb5136c5cc3490418eddd764a5340020d56/external-review/external-follow-up-audit/runs/D-3/cases.md)

## First step

Trace the P2 assignment at _support_rows.py lines 4558–4599 against option_treatment_adjustment with the restriction true.

## Acceptance criteria

- Condition support on the measured effect and fitting mode. Require target-specific evidence for any claimed ratio calibration.
- Test each ratio alone and with ATE. Preserve the ATE control and experimental ATT. Check downstream contrasts and keep invalid-restriction checks separate. Correct the technical reference and the option evidence page to match the measured targets.
