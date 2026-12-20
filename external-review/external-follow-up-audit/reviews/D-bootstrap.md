# Independent review of the T01.binary percentile bootstrap

Pin `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`. Preliminary verdict **retain as a new S1 validity finding, likely pending independent GCP reproduction**. The defect is the scope of the bootstrap interval's own label. The audit explicitly includes this case in §§3, 6 and 9. No claim about measured undercoverage, the original estimate or the analytic interval follows from this check.

## Evidence and attempts to refute

- `src/cleverly/_support.py:191–204` defines supported as “when a registered study covers the configuration.” `src/cleverly/_support_rows.py:346–355` names `boot_ate_point_tmle` and restricts bootstrap support to P1. The family restriction is tested at `tests/unit/test_support_review_fixes.py:252–283`. This probe asks for ATE alone.
- `tests/studies/canonical_full_refit_bootstrap.py:48–55,91` specifies `BOOTSTRAP_REPLICATES = 200`, 4,000 samples of 1,000 rows and one fold. The committed `tests/canonical/full_refit_bootstrap/manifest.json:38–39` confirms 200 and the two-sided percentile construction. The 10,000 in the margins at line 57 is a separate setting. `properties.csv:6` in the same directory records coverage 0.93775 for the measured cell. The probe matches its law and saturated learners (`tests/studies/full_refit_bootstrap_properties.py:268–298`) with fresh seeds. It changes only B between calls. This avoids attributing a learner, sample-size or cross-fitting effect to B.
- `src/cleverly/estimators/tmle.py:2260–2261,4837–4857` admits three draws. At `src/cleverly/inference/results.py:1993–2019`, the call `support_for(classification, estimate.inference, estimate.reference_df, kind=kind)` ignores the usable count. The requested B is absent from the support rule too. `src/cleverly/inference/influence.py:2781–2790` exports an independent `bootstrap_support` value. Failed resamples trigger a warning at `src/cleverly/inference/bootstrap.py:898–909`, a different condition.
- **Strongest objection.** The guide explicitly says “use a few hundred in an analysis” and explains its 20-draw example is for speed (`docs/user-guide/inference.md:57–69`, “Change the level or add a bootstrap”). It never recommends three. It also says the in-sample binary bootstrap reads supported. `docs/user-guide/reading-output.md:237–263` describes a similar setup rather than exact equivalence. Three draws are materially different here. With sorted draws x, y, z, the 95% limits at `src/cleverly/inference/bootstrap.py:336–375` are 0.95x + 0.05y and 0.05y + 0.95z. Even in an idealized continuous reference where a fourth independent draw has the same distribution, its rank among four is uniform by symmetry. Only the middle two ranks can lie inside those limits. This illustrates tail resolution only. It gives no empirical coverage number for this TMLE. The guide's advice reduces exposure, but an exported affirmative label still contradicts the audit's evidence standard.
- The registered evidence page (`docs/technical-reference/method-evidence/full-refit-bootstrap-and-derived-contrasts.md:24,108–114`) and the §4 scope, hard-stop, natural-extension, evidence and runtime pages supply no validation for three draws. Hard-stop F2 concerns adaptive or cross-fitted learners. The probe uses neither. Earlier X149-F4 concerns helper edge cases, X164-F1/F3 concern longitudinal refits, X181-F3 concerns plotting level, X182-F2 concerns cell citations and X182-F5 concerns truncation. None reports the draw-count issue. No matching earlier deep or scaling finding found.

## Independent reproduction

From the pinned library root with the sibling plans checkout, run

```bash
PYTHONPATH="$PWD" .venv/bin/python ../efa-plans/external-review/external-follow-up-audit/reviews/D-bootstrap.py
```

One sample with seed 18633, fit seed 18634. This is a label check with a measured reference configuration, so no Monte Carlo error estimate applies. Expect B=200 to retain support and B=3 to be refused, marked experimental, or presented as a diagnostic. Check warnings, support limits, exported fields and displayed names for any contrary qualification. Independent GCP output pending.

**Remedy.** Condition bootstrap support on sufficiently many usable draws for the requested tails, with a documented evidence basis. At very low counts, withhold the interval or publish a diagnostic range with the reason. Leave the analytic interval unchanged.
