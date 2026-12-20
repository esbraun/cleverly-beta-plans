# X296 Avoid unused Riesz fold histories

Priority audit row · S2 · [EFA-113, confirmed](https://github.com/esbraun/cleverly-beta-plans/blob/f2c30ed327c0958cebc8db998ab8377a2c6362b8/external-review/external-follow-up-audit-findings.md#L4991) · fix

## Evidence

For a declared five-feature Linear basis with theorem tuning, ten folds keep 1,000 separate sorted arrays from 100 continuous variables on 1,000 rows. Their union is 7,200,000 bytes, 8.91 full designs. The unused features alone account for 8.47 designs. Removing knots on a copy preserved declared columns and representer values. No memory failure is claimed.

[Audited source](https://github.com/esbraun/cleverly-tmle/tree/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e) at `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`.

- [`reviews/R-riesz-result.md`](https://github.com/esbraun/cleverly-beta-plans/blob/f2c30ed327c0958cebc8db998ab8377a2c6362b8/external-review/external-follow-up-audit/reviews/R-riesz-result.md)
- [`probes/R/riesz_witness.py`](https://github.com/esbraun/cleverly-beta-plans/blob/f2c30ed327c0958cebc8db998ab8377a2c6362b8/external-review/external-follow-up-audit/probes/R/riesz_witness.py)
- [`runs/R-riesz-witness/replay.jsonl`](https://github.com/esbraun/cleverly-beta-plans/blob/f2c30ed327c0958cebc8db998ab8377a2c6362b8/external-review/external-follow-up-audit/runs/R-riesz-witness/replay.jsonl)
- [`runs/R-riesz-witness/replay.stderr`](https://github.com/esbraun/cleverly-beta-plans/blob/f2c30ed327c0958cebc8db998ab8377a2c6362b8/external-review/external-follow-up-audit/runs/R-riesz-witness/replay.stderr)
- [`R-res-early-light.md`](https://github.com/esbraun/cleverly-beta-plans/blob/f2c30ed327c0958cebc8db998ab8377a2c6362b8/external-review/external-follow-up-audit/R-res-early-light.md)

## First step

Trace riesz/dictionary.py:350–388,440–463 and riesz/direct.py:223–250,633–641. Identify all default, declared, appendix, replay and serialization consumers before changing allocation. Distinguish X155-F5’s historical joint levels.

## Acceptance criteria

- Avoid storing unused sorted training columns across folds. Preserve empirical transforms and appendix start columns where required, including after save/load. Include any necessary concurrent storage in the phase accounting.
- Measure simultaneous owned storage across folds with alias controls, changing fold count and selected dimensions. Cover default and declared bases, mixed columns, appendix tuning and post-fit evaluation. Preserve estimates, inference, replay and learner counts.
