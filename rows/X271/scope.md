# X271 Limit point contrast support to measured questions

Priority audit row · S1 · [EFA-088, confirmed](https://github.com/esbraun/cleverly-beta-plans/blob/a4034f5d74e3c76c79337ff6429478297f1b847e/external-review/external-follow-up-audit-findings.md#L3887) · fix

## Evidence

On T02.binary both a reciprocal risk difference and an excess fraction claim interval support. On T01.binary a difference in the chance of any event in two independent draws does too. These functions lack matching interval checks in the cited evidence. The leverage adjustment explains the independent standard error discrepancy.

[Audited source](https://github.com/esbraun/cleverly-tmle/tree/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e) at `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`.

- [`C-contrast-results.md`](https://github.com/esbraun/cleverly-beta-plans/blob/a4034f5d74e3c76c79337ff6429478297f1b847e/external-review/external-follow-up-audit/C-contrast-results.md)
- [`reviews/C-derived-review.md`](https://github.com/esbraun/cleverly-beta-plans/blob/a4034f5d74e3c76c79337ff6429478297f1b847e/external-review/external-follow-up-audit/reviews/C-derived-review.md)
- [`probes/C/contrast_review.py`](https://github.com/esbraun/cleverly-beta-plans/blob/a4034f5d74e3c76c79337ff6429478297f1b847e/external-review/external-follow-up-audit/probes/C/contrast_review.py)
- [`runs/C/contrast-review.jsonl`](https://github.com/esbraun/cleverly-beta-plans/blob/a4034f5d74e3c76c79337ff6429478297f1b847e/external-review/external-follow-up-audit/runs/C/contrast-review.jsonl)
- [`runs/C-derived-review/probe.jsonl`](https://github.com/esbraun/cleverly-beta-plans/blob/a4034f5d74e3c76c79337ff6429478297f1b847e/external-review/external-follow-up-audit/runs/C-derived-review/probe.jsonl)

## First step

Follow the derived kind from _support_rows.py lines 178–211 through estimators/base.py lines 1133–1152 and inference/results.py lines 795–899. Compare the requested function and interval construction with what the study scored.

## Acceptance criteria

- Require matching evidence before labelling a derived interval supported. Test all three unmeasured functions, custom names and scales, and capped inputs. Preserve the measured native controls and separate input provenance from evidence for the result.
- Check labels in the object, summary, frame and plot. Verify the estimates and effective-count correction against independent arithmetic. Explain eligibility for custom functions in the guide.
