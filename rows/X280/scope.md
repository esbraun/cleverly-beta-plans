# X280 Use the identified effect in the refusal guide

Priority audit row · S4 · [EFA-097, confirmed](https://github.com/esbraun/cleverly-beta-plans/blob/266c64519c860c6b2fe1a0be4ae4839e5bc7bd84/external-review/external-follow-up-audit-findings.md#L4268) · docs

## Evidence

The refusal reference and roadmap direct users to CausalStudy.available_methods(). The definition belongs to IdentifiedEffect. Both installations used the identified object.

[Audited source](https://github.com/esbraun/cleverly-tmle/tree/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e) at `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`.

- [`briefs/A-availability-results.md`](https://github.com/esbraun/cleverly-beta-plans/blob/266c64519c860c6b2fe1a0be4ae4839e5bc7bd84/external-review/external-follow-up-audit/briefs/A-availability-results.md)
- [`runs/A-availability-resume/map-source.jsonl`](https://github.com/esbraun/cleverly-beta-plans/blob/266c64519c860c6b2fe1a0be4ae4839e5bc7bd84/external-review/external-follow-up-audit/runs/A-availability-resume/map-source.jsonl)
- [`runs/A-availability-resume/map-wheel.jsonl`](https://github.com/esbraun/cleverly-beta-plans/blob/266c64519c860c6b2fe1a0be4ae4839e5bc7bd84/external-review/external-follow-up-audit/runs/A-availability-resume/map-wheel.jsonl)

## First step

Compare docs/technical-reference/scope-and-refusals.md:35–39 and docs/roadmap.md:1397 with study.py:7121,7402,7919.

## Acceptance criteria

- Show study.identify(target).available_methods() in both references and verify the example with the public classes.
- Check that descriptions distinguish method-specific reasons from the full prefixed exception text.
