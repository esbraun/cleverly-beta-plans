# X279 Qualify the clustered C-TMLE refusal

Priority audit row · S3 · [EFA-096, confirmed](https://github.com/esbraun/cleverly-beta-plans/blob/266c64519c860c6b2fe1a0be4ae4839e5bc7bd84/external-review/external-follow-up-audit-findings.md#L4252) · fix

## Evidence

The message rules out all clustered C-TMLE results. The derivative strategy keeps the cluster and plans ten fits. No interval was evaluated.

[Audited source](https://github.com/esbraun/cleverly-tmle/tree/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e) at `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`.

- [`briefs/A-availability-results.md`](https://github.com/esbraun/cleverly-beta-plans/blob/266c64519c860c6b2fe1a0be4ae4839e5bc7bd84/external-review/external-follow-up-audit/briefs/A-availability-results.md)
- [`runs/A-availability-resume/map-source.jsonl`](https://github.com/esbraun/cleverly-beta-plans/blob/266c64519c860c6b2fe1a0be4ae4839e5bc7bd84/external-review/external-follow-up-audit/runs/A-availability-resume/map-source.jsonl)
- [`runs/A-availability-resume/map-wheel.jsonl`](https://github.com/esbraun/cleverly-beta-plans/blob/266c64519c860c6b2fe1a0be4ae4839e5bc7bd84/external-review/external-follow-up-audit/runs/A-availability-resume/map-wheel.jsonl)

## First step

Read estimators/ctmle.py:4470–4493 and the catalog hint at study.py:8089–8096 together.

## Acceptance criteria

- Retain the refusal for unreviewed strategies, its code and its reason. Name the selected strategy and avoid suggesting that the cluster should be discarded.
- Point to derivative where eligible. Verify the ten-fit clustered plan and two-fit BRR control and retain the ordinary clustered alternative.
- Check the exposed exception and the methods list on eligible and ineligible designs.
