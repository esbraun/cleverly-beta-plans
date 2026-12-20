# X245 Preserve longitudinal estimator names in forest plots

Priority audit row · S3 · [EFA-062, confirmed](https://github.com/esbraun/cleverly-beta-plans/blob/28dfcd9a7eb32a1466691f08cae1c8ab4676587b/external-review/external-follow-up-audit-findings.md#L2700) · fix

## Evidence

A comparison of sequential g-computation, sequential IPW and the parametric g-formula labeled all nine rows TMLE. The individual summaries identify the methods correctly. The explicit-label control worked across both panels. This check establishes the plotted text only.

[Audited source](https://github.com/esbraun/cleverly-tmle/tree/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e) at `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`.

- [`reviews/auxiliary.md`](https://github.com/esbraun/cleverly-beta-plans/blob/28dfcd9a7eb32a1466691f08cae1c8ab4676587b/external-review/external-follow-up-audit/reviews/auxiliary.md)
- [`C-auxiliary-results.md`](https://github.com/esbraun/cleverly-beta-plans/blob/28dfcd9a7eb32a1466691f08cae1c8ab4676587b/external-review/external-follow-up-audit/C-auxiliary-results.md)
- [`briefs/C-auxiliary.md`](https://github.com/esbraun/cleverly-beta-plans/blob/28dfcd9a7eb32a1466691f08cae1c8ab4676587b/external-review/external-follow-up-audit/briefs/C-auxiliary.md)
- [`probes/C/auxiliary.py`](https://github.com/esbraun/cleverly-beta-plans/blob/28dfcd9a7eb32a1466691f08cae1c8ab4676587b/external-review/external-follow-up-audit/probes/C/auxiliary.py)
- [`runs/C/auxiliary.jsonl`](https://github.com/esbraun/cleverly-beta-plans/blob/28dfcd9a7eb32a1466691f08cae1c8ab4676587b/external-review/external-follow-up-audit/runs/C/auxiliary.jsonl)

## First step

Compare plotting/_forest.py lines 79–82, 110–115, 327–331 and 553 with the short-name vocabulary and the longitudinal summaries.

## Acceptance criteria

- Use method-specific names for automatic labels, preserving identity when a method has no short name. Check the contrast and both means for each reference method against its source result.
- Check repeated contrast names, mixed comparisons with TMLE and explicit labels on both panels. Preserve the association of each label with its estimate, interval and warning.
