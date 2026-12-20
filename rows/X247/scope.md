# X247 State the outcome-bound requirement in cross-fitting advice

Priority audit row · S3 · [EFA-064, confirmed](https://github.com/esbraun/cleverly-beta-plans/blob/bd840998e6cc8094998c8c310df29826ff2b576a/external-review/external-follow-up-audit-findings.md#L2812) · fix

## Evidence

Both in-sample summaries suggest cross-fitting on a Gaussian outcome without known finite bounds. On identical inputs changing only cross_fit yields a correct q_bounds refusal that points the analyst back to the original fit. A bounded transformed control succeeds with the declaration and fails without it. X237 addresses interval performance and exports. X150-F7 concerned the pre-fit methods table.

[Audited source](https://github.com/esbraun/cleverly-tmle/tree/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e) at `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`.

- [`E-plus-guide-results.md`](https://github.com/esbraun/cleverly-beta-plans/blob/bd840998e6cc8094998c8c310df29826ff2b576a/external-review/external-follow-up-audit/E-plus-guide-results.md)
- [`reviews/E-plus-confirm-challenge.md`](https://github.com/esbraun/cleverly-beta-plans/blob/bd840998e6cc8094998c8c310df29826ff2b576a/external-review/external-follow-up-audit/reviews/E-plus-confirm-challenge.md)
- [`briefs/E-plus-guide.md`](https://github.com/esbraun/cleverly-beta-plans/blob/bd840998e6cc8094998c8c310df29826ff2b576a/external-review/external-follow-up-audit/briefs/E-plus-guide.md)
- [`runs/E-plus-guide/guide.jsonl`](https://github.com/esbraun/cleverly-beta-plans/blob/bd840998e6cc8094998c8c310df29826ff2b576a/external-review/external-follow-up-audit/runs/E-plus-guide/guide.jsonl)

## First step

Compare the in_sample_flexible message at _summary/vocabulary.py lines 648–652 and its use in estimators/_point_summary.py lines 773–783 with estimators/tmle.py lines 6051–6089.

## Acceptance criteria

- Keep the warning about potentially narrow intervals. Explain that this continuous-outcome route needs known finite bounds supplied in advance for cross-fitting. Avoid treating observed extremes as a declaration.
- Check the short and full messages against each of the five recorded cases. Preserve the working bounded cross-fit, the guard on undeclared scales and appropriate advice for binary outcomes.
- Distinguish the requested declaration from the resolved scaling information, including the identity scale. Check the relationship with X237 without using the bounded control to infer a coverage improvement.
