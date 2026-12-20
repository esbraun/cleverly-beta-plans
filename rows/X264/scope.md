# X264 Withhold uncalibrated density placebo verdicts

Priority audit row · S1 · [EFA-081, confirmed](https://github.com/esbraun/cleverly-beta-plans/blob/51664f3963debd050db0bbb310294072b1a09cd4/external-review/external-follow-up-audit-findings.md#L968) · fix

## Evidence

Both point and panel tests pass on an excluded ratio method. The independent reproduction traced all 158 refits. All 78 density refits used conditional density. The 20-refit reports claim evidence for a decision while both 19-refit controls are descriptive. This concerns the placebo verdict only.

[Audited source](https://github.com/esbraun/cleverly-tmle/tree/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e) at `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`.

- [`G-band-fixed-results.md`](https://github.com/esbraun/cleverly-beta-plans/blob/51664f3963debd050db0bbb310294072b1a09cd4/external-review/external-follow-up-audit/G-band-fixed-results.md)
- [`reviews/G-density-refute.md`](https://github.com/esbraun/cleverly-beta-plans/blob/51664f3963debd050db0bbb310294072b1a09cd4/external-review/external-follow-up-audit/reviews/G-density-refute.md)
- [`probes/G/density_review.py`](https://github.com/esbraun/cleverly-beta-plans/blob/51664f3963debd050db0bbb310294072b1a09cd4/external-review/external-follow-up-audit/probes/G/density_review.py)
- [`runs/evidence/g-density-review.jsonl`](https://github.com/esbraun/cleverly-beta-plans/blob/51664f3963debd050db0bbb310294072b1a09cd4/external-review/external-follow-up-audit/runs/evidence/g-density-review.jsonl)
- [`briefs/G-density-review.md`](https://github.com/esbraun/cleverly-beta-plans/blob/51664f3963debd050db0bbb310294072b1a09cd4/external-review/external-follow-up-audit/briefs/G-density-review.md)

## First step

Trace the resolved ratio route into validation/_interpretation.py lines 1001–1026 and 1694–1736. Compare the fitted and refitted configurations with the classifier-only restriction on the band evidence page.

## Acceptance criteria

- For PJ1 and LJ1 require an actual classifier route for this evidence. Check explicit density and automatic selection if reachable. Unknown or ineligible routes must retain descriptive numbers and identify the unmet condition.
- Test both designs with 20 and 19 refits using the matched original estimates. An excluded single-test report returns passed=None, raises TypeError on Boolean conversion and never claims calibration in its table or either summary.
- Preserve the eligible classifier controls, existing warnings, other rules and parent effect status. Cover changed learners separately under X263. Do not infer operating characteristics from fixed traces.
