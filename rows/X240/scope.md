# X240 Restrict case-control ratio support by reported target

Priority audit row · S1 · [EFA-057, confirmed](https://github.com/esbraun/cleverly-beta-plans/blob/2b621e23df028c3d7227ffcf80efda099ff1534b/external-review/external-follow-up-audit-findings.md#L896) · fix

## Evidence

Both Design I fits with exact prevalence and one or three controls per case returned a supported OR with a reason claiming coverage. Limits name the measured means, ATE and RR. The OR has no corresponding measurement. The estimated-prevalence control and observed Design II and two-phase fits stayed experimental.

[Audited source](https://github.com/esbraun/cleverly-tmle/tree/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e) at `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`.

- [D-new-targets-results.md](https://github.com/esbraun/cleverly-beta-plans/blob/2b621e23df028c3d7227ffcf80efda099ff1534b/external-review/external-follow-up-audit/D-new-targets-results.md)
- [reviews/D-new-targets-challenge.md](https://github.com/esbraun/cleverly-beta-plans/blob/2b621e23df028c3d7227ffcf80efda099ff1534b/external-review/external-follow-up-audit/reviews/D-new-targets-challenge.md)
- [probes/D/new_targets.py](https://github.com/esbraun/cleverly-beta-plans/blob/2b621e23df028c3d7227ffcf80efda099ff1534b/external-review/external-follow-up-audit/probes/D/new_targets.py)
- [runs/evidence/new-targets.jsonl](https://github.com/esbraun/cleverly-beta-plans/blob/2b621e23df028c3d7227ffcf80efda099ff1534b/external-review/external-follow-up-audit/runs/evidence/new-targets.jsonl)
- [runs/review-D-new-targets/targets.jsonl](https://github.com/esbraun/cleverly-beta-plans/blob/2b621e23df028c3d7227ffcf80efda099ff1534b/external-review/external-follow-up-audit/runs/review-D-new-targets/targets.jsonl)

## First step

Compare _support_rows.py lines 4880–4918, _support.py lines 1908–1909 and the study mapping in case_control_known_prevalence.py lines 265–292.

## Acceptance criteria

- Bind support to each measured target. Preserve Design I RR, means and ATE evidence. Require design-specific interval measurements before extending support to OR.
- Check direct RR and OR requests at both control counts and inspect mixed results, limits, reasons, summaries and exports. Retain estimated-prevalence and sparse-inference controls.
- Check the neighboring Design II mapping without inferring behavior above the effective-count floor from these samples. Preserve known limitations.
