# X231 Qualify SNMM intervals near the information floor

Priority audit row · S1 · [EFA-048, confirmed](https://github.com/esbraun/cleverly-beta-plans/blob/b578c944de663590b3aa0c4e39979758e35871bf/external-review/external-follow-up-audit-findings.md#L323) · fix

## Evidence

On the original X165-F10 law the new floor refuses all 200 historical samples. Fresh conditional sampling shows about seven issues per ten thousand ordinary attempts. Among 15,997 supported returns, nominal 95% intervals covered 93.58% and 93.75% with no fit warning specific to sparse information. The generic rate condition matters. This outcome learner misses nonlinear means. The published floor study allowed a wider tolerance. The remaining risk concerns the issued intervals in this workflow. The cause remains unresolved.

[Audited source](https://github.com/esbraun/cleverly-tmle/tree/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e) at `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`.

- [`R-long-X165-results.md`](https://github.com/esbraun/cleverly-beta-plans/blob/b578c944de663590b3aa0c4e39979758e35871bf/external-review/external-follow-up-audit/R-long-X165-results.md)
- [`reviews/X165-refute.md`](https://github.com/esbraun/cleverly-beta-plans/blob/b578c944de663590b3aa0c4e39979758e35871bf/external-review/external-follow-up-audit/reviews/X165-refute.md)
- [`runs/R-long-confirm165/recount.jsonl`](https://github.com/esbraun/cleverly-beta-plans/blob/b578c944de663590b3aa0c4e39979758e35871bf/external-review/external-follow-up-audit/runs/R-long-confirm165/recount.jsonl)
- [`R-sn-correct.md`](https://github.com/esbraun/cleverly-beta-plans/blob/b578c944de663590b3aa0c4e39979758e35871bf/external-review/external-follow-up-audit/R-sn-correct.md)

## First step

Trace G42.two_nodes and the warning at src/cleverly/longitudinal/structural.py lines 3444–3486. Compare the information in the limiting cell with the reported residual ratio and trace its effect on earlier coefficients. Coordinate with X199 on shared identification code. Its shifted-feature refusal is a distinct problem.

## Acceptance criteria

- Show the analyst which sparse decision limits inference and which coefficients depend on it. Make support or a specific warning reflect the evidence at the point of use. Keep the learner-rate condition visible.
- Assess both rare treatment directions with in-class nuisance means, the original workflow and a dense control. Use the separately reviewed audit evidence where applicable. Report refusal, withholding, warning and issuance rates separately from coverage among issued intervals, with MC uncertainty and prespecified calibration criteria. Check the earlier blip as well as the interaction.
- Preserve identification and training-fold refusals. Protect dense cases against needless downgrades. Justify any change to cutoffs or inference with independent evidence and document the distinction between the published tolerance and nominal coverage.
