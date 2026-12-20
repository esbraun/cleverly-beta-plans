# X277 Exclude incompatible designs in available_methods

Priority audit row · S3 · [EFA-094, confirmed](https://github.com/esbraun/cleverly-beta-plans/blob/266c64519c860c6b2fe1a0be4ae4839e5bc7bd84/external-review/external-follow-up-audit-findings.md#L4217) · fix

## Evidence

Both installations offer six methods for a fixed continuous assignment. Five refuse with different_estimand. Only parametric g-formula plans. X147-F8 also records six sampling failures. Riesz extends those examples.

[Audited source](https://github.com/esbraun/cleverly-tmle/tree/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e) at `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`.

- [`briefs/A-availability-results.md`](https://github.com/esbraun/cleverly-beta-plans/blob/266c64519c860c6b2fe1a0be4ae4839e5bc7bd84/external-review/external-follow-up-audit/briefs/A-availability-results.md)
- [`runs/A-availability-resume/map-source.jsonl`](https://github.com/esbraun/cleverly-beta-plans/blob/266c64519c860c6b2fe1a0be4ae4839e5bc7bd84/external-review/external-follow-up-audit/runs/A-availability-resume/map-source.jsonl)
- [`runs/A-availability-resume/map-wheel.jsonl`](https://github.com/esbraun/cleverly-beta-plans/blob/266c64519c860c6b2fe1a0be4ae4839e5bc7bd84/external-review/external-follow-up-audit/runs/A-availability-resume/map-wheel.jsonl)

## First step

Compare study.py:8529–8608 with longitudinal/regimen.py:1964–2063. Trace the design guards on two-phase, case-control and BRR inputs separately.

## Acceptance criteria

- For the two-visit fixed doses retain the four-fit g-formula preview. Mark the five incompatible methods unavailable with their reasons. Preserve the binary regimen control.
- Cover the Riesz extensions and original X147-F8 sampling refusals, plus adaptive IPTW under BRR. Verify alternatives and keep valid designs available.
- Compare refusal codes, declared settings and reasons with public previews without fitting. Keep remedy hints on feasible methods in X278.
