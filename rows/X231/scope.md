# X231 Qualify SNMM intervals near the information floor

Priority audit row · S1 · [EFA-048, confirmed](https://github.com/esbraun/cleverly-beta-plans/blob/0e707371c473ebdd1a242780863a9cb5077ec8be/external-review/external-follow-up-audit-findings.md#L325) · fix

## Evidence

A separate five-fold experiment at n=2,000 put all nuisance means in the fitted GLM classes. Among 15,995 supported intervals per target the first treatment effect had 14,922 hits (93.29%, MCSE 0.20 percentage points) and the second treatment interaction had 14,908 (93.20%, MCSE 0.20 points). Both fell below the direct alarm boundary. Five attempts refused on training folds. No fit warned. Population issuance was about 0.0682%. A fresh review and independent recount verified both decisions. The dense comparison gave 94.7% and 95.1% on 2,000 draws. This establishes a finite-sample limitation and leaves the cause open.

On the original X165-F10 law the new floor refuses all 200 historical samples. Fresh conditional sampling shows that about seven of ten thousand ordinary attempts would issue intervals. Among 15,997 supported returns, nominal 95% intervals covered 93.58% and 93.75% with no fit warning specific to sparse information. The generic rate condition matters. This outcome learner misses nonlinear means. The published floor study allowed a wider tolerance. The remaining risk concerns the issued intervals in this workflow.

[Audited source](https://github.com/esbraun/cleverly-tmle/tree/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e) at `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`.

- [`R-long-X165-results.md`](https://github.com/esbraun/cleverly-beta-plans/blob/0e707371c473ebdd1a242780863a9cb5077ec8be/external-review/external-follow-up-audit/R-long-X165-results.md)
- [`reviews/X165-refute.md`](https://github.com/esbraun/cleverly-beta-plans/blob/0e707371c473ebdd1a242780863a9cb5077ec8be/external-review/external-follow-up-audit/reviews/X165-refute.md)
- [`runs/R-long-confirm165/recount.jsonl`](https://github.com/esbraun/cleverly-beta-plans/blob/0e707371c473ebdd1a242780863a9cb5077ec8be/external-review/external-follow-up-audit/runs/R-long-confirm165/recount.jsonl)
- [`R-sn-correct.md`](https://github.com/esbraun/cleverly-beta-plans/blob/0e707371c473ebdd1a242780863a9cb5077ec8be/external-review/external-follow-up-audit/R-sn-correct.md)
- [`R-sn-main-results.md`](https://github.com/esbraun/cleverly-beta-plans/blob/0e707371c473ebdd1a242780863a9cb5077ec8be/external-review/external-follow-up-audit/R-sn-main-results.md)
- [`reviews/SN-glm-refute.md`](https://github.com/esbraun/cleverly-beta-plans/blob/0e707371c473ebdd1a242780863a9cb5077ec8be/external-review/external-follow-up-audit/reviews/SN-glm-refute.md)
- [`runs/R-sn-main/recount.jsonl`](https://github.com/esbraun/cleverly-beta-plans/blob/0e707371c473ebdd1a242780863a9cb5077ec8be/external-review/external-follow-up-audit/runs/R-sn-main/recount.jsonl)

## First step

Trace G42.two_nodes and the warning at src/cleverly/longitudinal/structural.py lines 3444–3486. Compare the information in the limiting cell with the reported residual ratio and trace its effect on earlier coefficients. Coordinate with X199 on shared identification code. Its shifted-feature refusal is a distinct problem.

## Acceptance criteria

- Show the analyst which sparse decision limits inference and which coefficients depend on it. Make support or a specific warning reflect the evidence at the point of use. Keep the learner-rate condition visible.
- Assess both rare treatment directions with in-class nuisance means, the original workflow and a dense control. Use the separately reviewed audit evidence where applicable. Report refusal, withholding, warning and issuance rates separately from coverage among issued intervals, with MC uncertainty and prespecified calibration criteria. Check the earlier blip as well as the interaction.
- Preserve identification and training-fold refusals. Protect dense cases against needless downgrades. Justify any change to cutoffs or inference with independent evidence and document the distinction between the published tolerance and nominal coverage.
