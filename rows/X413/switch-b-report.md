# X413 switch B — reader pages

## Open before merge

This is a reconstruction from the conversation after the first workspace was lost. It incorporates text revision 2 at 814cc63517c8be4e660f3e944680db408e4e9262. It differs from the first patch. Check the joined rendering and runtime examples. No registered cells or thresholds changed. No study ran.

- A — `src/cleverly/__init__.py:60,212` remove `OutcomeTailWarning`. At `src/cleverly/inference/influence.py:4780` export `cautions`, `caution_counts` and `assumptions` and their prefixed forms. The API and quickstart checks need these changes.
- C — In `docs/examples/` use `[cautions](../user-guide/reading-output.md#cautions)` in `discharge-to-readmission.ipynb:576`, `separable-effects.ipynb:686`, `weekly-outcomes.ipynb:759` and `longitudinal-survival.ipynb:929`. At `discharge-to-readmission.ipynb:596` use `[conditions for the risk interval](../user-guide/survival-fitting.md#when-can-you-use-the-dr-tmle-interval)`.
- Outside B — `docs/index.md:116` use “Look up public objects, signatures, attributes, methods, and return types.” For the next upgrade notes following `docs/development/release-notes-template.md:40` use “Estimate exports replace support, support_reason, support_evidence, support_limits and their prefixed forms with cautions, caution_counts and assumptions. OutcomeTailWarning is removed. Check assumptions for unseen extremes.”
- The locked dev extra lacked MyST-NB in the original run. The lean checkout omits the continuous-time longitudinal ledger. Check rendering and the ledger in the joined environment.

## Stored output

Run the setup on each page and retain the matching excerpt. The first three summaries still contain the old labels. Lines refer to BASE. Guide paths are relative to `docs/user-guide/`.

| Page | Command |
| --- | --- |
| README.md:106 | `print(result.summary())` |
| reading-output.md:116 | `print(result.summary())` from the quickstart |
| inference.md:146 | `bootstrapped = result.identified_effect.estimate(result.method, alpha=0.1, n_bootstrap=20)` then `print(bootstrapped.summary())` |
| assessment.md:140,299 | `print(battery.summary())`, `print(full.summary())` |
| assessment.md:375,407 | `print(result.diagnostics.influence().summary())`, `print(balance.summary())` |
| assessment.md:470,525 | `python -c "from tests.unit.test_assessment_guide_findings import _printed; print(_printed())"` for calibration and inverse weights |
| refutation.md:114,203,288 | `print(report.summary())`, `print(generated.summary())`, `print(controlled.summary())` |
| refutation.md:344,371,522 | `print(measurement.summary())`, `print(plan.summary())`, `print(stability.summary())` |
| run-time-and-memory.md:26 | `print(plan.total_fits, plan.total_candidate_fits)` |
| sensitivity.md:86 | `print(f"effect {effect.psi:.3f}, 95% CI [{effect.ci[0]:.3f}, {effect.ci[1]:.3f}]")` |
| sensitivity.md:93,151,230 | `print(quick.summary())`, `print(bounds.summary())`, `print(as_strong_as_w1.summary())` |
| sensitivity.md:272,312,377 | `print(evalue.summary())`, `print(odds_bounds.summary())`, `print(surface.summary())` |

