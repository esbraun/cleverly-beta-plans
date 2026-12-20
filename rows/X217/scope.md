# X217 Check relative effects with per-arm outcome models

Priority audit row · S1 · [EFA-034, confirmed](https://github.com/esbraun/cleverly-beta-plans/blob/71154cb5136c5cc3490418eddd764a5340020d56/external-review/external-follow-up-audit-findings.md#L406) · fix

## Evidence

Both in-sample and stacked per-arm regressions return supported risk and odds ratios. The positive calibration check measures the additive effect.

[Audited source](https://github.com/esbraun/cleverly-tmle/tree/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e) at `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`.

- [`D-verified.md`](https://github.com/esbraun/cleverly-beta-plans/blob/71154cb5136c5cc3490418eddd764a5340020d56/external-review/external-follow-up-audit/D-verified.md)
- [`reviews/D2.md`](https://github.com/esbraun/cleverly-beta-plans/blob/71154cb5136c5cc3490418eddd764a5340020d56/external-review/external-follow-up-audit/reviews/D2.md)
- [`runs/evidence/independent.jsonl`](https://github.com/esbraun/cleverly-beta-plans/blob/71154cb5136c5cc3490418eddd764a5340020d56/external-review/external-follow-up-audit/runs/evidence/independent.jsonl)
- [`runs/D-3/cases.md`](https://github.com/esbraun/cleverly-beta-plans/blob/71154cb5136c5cc3490418eddd764a5340020d56/external-review/external-follow-up-audit/runs/D-3/cases.md)

## First step

Inspect the P2 assignment at _support_rows.py lines 4479–4525 and option_outcome_by_arm. Compare direct and joint requests.

## Acceptance criteria

- Separate ATE from risk and odds ratio evidence for each fitting mode. Treat unmeasured intervals as experimental pending target-specific evidence.
- Test both ratios alone and with ATE. Verify the ATE positive control, experimental ATT and any downstream contrasts. Preserve the exact-law training checks. Correct the technical reference and the option evidence page to match the measured targets.
