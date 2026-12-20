# X207 Condition percentile bootstrap support on usable refits

Priority audit row · S1 · [EFA-024, confirmed](https://github.com/esbraun/cleverly-beta-plans/blob/a8d025648adba0c72ea8892f2dcd99a6e4dff08e/external-review/external-follow-up-audit-findings.md#L298) · fix

## Evidence

The default 95% percentile limits inherit an affirmative T01.binary label with just three successful full refits. The positive licensing cell used 200. The guide recommends a few hundred but readers of the summary and exported fields see no draw-count qualification. This is a scope defect. The small probe does not measure coverage.

[Audited source](https://github.com/esbraun/cleverly-tmle/tree/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e) at `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`.

- [`probes/D/scope_variants.py`](https://github.com/esbraun/cleverly-beta-plans/blob/a8d025648adba0c72ea8892f2dcd99a6e4dff08e/external-review/external-follow-up-audit/probes/D/scope_variants.py)
- [`runs/D/scope_variants.txt`](https://github.com/esbraun/cleverly-beta-plans/blob/a8d025648adba0c72ea8892f2dcd99a6e4dff08e/external-review/external-follow-up-audit/runs/D/scope_variants.txt)
- [`reviews/D-bootstrap.py`](https://github.com/esbraun/cleverly-beta-plans/blob/a8d025648adba0c72ea8892f2dcd99a6e4dff08e/external-review/external-follow-up-audit/reviews/D-bootstrap.py)
- [`reviews/D-bootstrap.md`](https://github.com/esbraun/cleverly-beta-plans/blob/a8d025648adba0c72ea8892f2dcd99a6e4dff08e/external-review/external-follow-up-audit/reviews/D-bootstrap.md)
- [`runs/evidence/bootstrap-review.jsonl`](https://github.com/esbraun/cleverly-beta-plans/blob/a8d025648adba0c72ea8892f2dcd99a6e4dff08e/external-review/external-follow-up-audit/runs/evidence/bootstrap-review.jsonl)

## First step

Trace bootstrap support assignment in inference/results.py and endpoint computation in inference/bootstrap.py. Compare the requested level and finite usable count for each target to its own measured setting. Inventory every full-refit percentile route that uses the same check.

## Acceptance criteria

- With the measured 200-refit configuration as positive control, reproduce three successful refits on the same binary law and check that any returned interval is clearly diagnostic or experimental with a reason. Preserve the separate influence-curve interval and its label.
- Test count boundaries and requested confidence levels. Include partially failed and nonfinite refits, different usable counts across targets and unrelated estimands that already lack bootstrap evidence. Verify direct, study, summary, export and saved-result surfaces.
- Explain how count and tail resolution affect interpretation, including the guide example with 20 draws. Tie any newly supported settings to applicable evidence and independently review new study designs before execution. Retain the original study and its verdict.
