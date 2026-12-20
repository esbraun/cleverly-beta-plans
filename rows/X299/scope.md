# X299 Scan intercepts once per Wald test

Priority audit row · S2 · [EFA-116, confirmed](https://github.com/esbraun/cleverly-beta-plans/blob/bc6193ff2b94b786393f312e3ec29c17be8f3dee/external-review/external-follow-up-audit-findings.md#L5191) · fix

## Evidence

A 465-df heterogeneity test on a 466-term basis after a 10k-row conditional fit took 13.1018 s against 4.8669 s warm medians with no learner calls. A separate same-fit control forwarded 467 scans or reused one. The entire Wald result matched at 13.2432 versus 0.1244 s. The Linear control stayed below fitting time.

[Audited source](https://github.com/esbraun/cleverly-tmle/tree/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e) at `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`.

- [`reviews/R-projection-result.md`](https://github.com/esbraun/cleverly-beta-plans/blob/bc6193ff2b94b786393f312e3ec29c17be8f3dee/external-review/external-follow-up-audit/reviews/R-projection-result.md)
- [`briefs/R-projection-warm.md`](https://github.com/esbraun/cleverly-beta-plans/blob/bc6193ff2b94b786393f312e3ec29c17be8f3dee/external-review/external-follow-up-audit/briefs/R-projection-warm.md)
- [`probes/R/res_early.py`](https://github.com/esbraun/cleverly-beta-plans/blob/bc6193ff2b94b786393f312e3ec29c17be8f3dee/external-review/external-follow-up-audit/probes/R/res_early.py)
- [`runs/R-res-early/inter30n10warm.jsonl`](https://github.com/esbraun/cleverly-beta-plans/blob/bc6193ff2b94b786393f312e3ec29c17be8f3dee/external-review/external-follow-up-audit/runs/R-res-early/inter30n10warm.jsonl)
- [`runs/R-res-early/linear70n10warm.jsonl`](https://github.com/esbraun/cleverly-beta-plans/blob/bc6193ff2b94b786393f312e3ec29c17be8f3dee/external-review/external-follow-up-audit/runs/R-res-early/linear70n10warm.jsonl)
- [`R-res-early-projection.md`](https://github.com/esbraun/cleverly-beta-plans/blob/bc6193ff2b94b786393f312e3ec29c17be8f3dee/external-review/external-follow-up-audit/R-res-early-projection.md)

## First step

Trace estimators/base.py:1753–1766 and effect_modification.py:659–667. Separate intercept selection from unavoidable covariance, rank and solve costs. Include the branch that uses the tested names.

## Acceptance criteria

- Read the tuple once per operation and avoid unused name lists. Preserve named and numerically detected constants and all intercept-only and rank-deficient behavior.
- Count scans and learner calls with one and multiple draws. Compare selected terms, covariance, statistic, df and p-value. Repeat matched warm clocks and report the control, test and full fit separately without a hardware-specific test threshold.
