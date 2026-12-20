# X278 List required settings for feasible methods

Priority audit row · S3 · [EFA-095, confirmed](https://github.com/esbraun/cleverly-beta-plans/blob/266c64519c860c6b2fe1a0be4ae4839e5bc7bd84/external-review/external-follow-up-audit-findings.md#L4234) · fix

## Evidence

MethodAvailability.only is empty for a separable effect and a missing-outcome shift even though the defaults refuse. Hazard one-step and in-sample TMLE plan 90 and four fits respectively.

[Audited source](https://github.com/esbraun/cleverly-tmle/tree/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e) at `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`.

- [`briefs/A-availability-results.md`](https://github.com/esbraun/cleverly-beta-plans/blob/266c64519c860c6b2fe1a0be4ae4839e5bc7bd84/external-review/external-follow-up-audit/briefs/A-availability-results.md)
- [`runs/A-availability-resume/map-source.jsonl`](https://github.com/esbraun/cleverly-beta-plans/blob/266c64519c860c6b2fe1a0be4ae4839e5bc7bd84/external-review/external-follow-up-audit/runs/A-availability-resume/map-source.jsonl)
- [`runs/A-availability-resume/map-wheel.jsonl`](https://github.com/esbraun/cleverly-beta-plans/blob/266c64519c860c6b2fe1a0be4ae4839e5bc7bd84/external-review/external-follow-up-audit/runs/A-availability-resume/map-wheel.jsonl)

## First step

Compare methods.py:340–358 with study.py:8043–8116 and the method-specific gates. Keep the X150-F7 and X147-F8 fixes covered.

## Acceptance criteria

- Expose the applicable settings and verify both default refusals and usable advertised previews on the same declared designs.
- Check missing-outcome C-TMLE and DR, real-outcome Riesz and the two-PSU BRR limit individually. Only advertise alternatives that work. Preserve the splitting requirement on direct Riesz.
- Keep default-capable controls free of spurious restrictions and distinguish unavailable methods from missing settings throughout the table.
