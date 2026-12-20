# X246 Describe the initial propensity in the one-step IPTW adjustment report

Priority audit row · S3 · [EFA-063, confirmed](https://github.com/esbraun/cleverly-beta-plans/blob/28dfcd9a7eb32a1466691f08cae1c8ab4676587b/external-review/external-follow-up-audit-findings.md#L2755) · fix

## Evidence

In a seven-round example the targeted and one-step arm means differ. Each main result selects the correct pair, yet both full adjustment summaries attribute the estimate to the final treatment model. The one-step calculation uses the initial mechanism and reduced regression. Existing inference cautions remain important.

[Audited source](https://github.com/esbraun/cleverly-tmle/tree/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e) at `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`.

- [`reviews/auxiliary.md`](https://github.com/esbraun/cleverly-beta-plans/blob/28dfcd9a7eb32a1466691f08cae1c8ab4676587b/external-review/external-follow-up-audit/reviews/auxiliary.md)
- [`C-auxiliary-results.md`](https://github.com/esbraun/cleverly-beta-plans/blob/28dfcd9a7eb32a1466691f08cae1c8ab4676587b/external-review/external-follow-up-audit/C-auxiliary-results.md)
- [`briefs/C-auxiliary.md`](https://github.com/esbraun/cleverly-beta-plans/blob/28dfcd9a7eb32a1466691f08cae1c8ab4676587b/external-review/external-follow-up-audit/briefs/C-auxiliary.md)
- [`probes/C/auxiliary.py`](https://github.com/esbraun/cleverly-beta-plans/blob/28dfcd9a7eb32a1466691f08cae1c8ab4676587b/external-review/external-follow-up-audit/probes/C/auxiliary.py)
- [`runs/C/auxiliary.jsonl`](https://github.com/esbraun/cleverly-beta-plans/blob/28dfcd9a7eb32a1466691f08cae1c8ab4676587b/external-review/external-follow-up-audit/runs/C/auxiliary.jsonl)

## First step

Compare the Settings text in estimators/_method_summary.py lines 908–926 and 940–951 with the estimator branch and the adaptive IPTW reference steps 2 and 5.

## Acceptance criteria

- Make the explanation specific to the selected form. Distinguish the one-step correction using the initial mechanism from the targeted estimate using the last tilted model.
- On a case where the two forms differ, reconcile both arm means, the contrast, diagnostics, summaries and warnings. Preserve the interval restriction with an estimated treatment model.
