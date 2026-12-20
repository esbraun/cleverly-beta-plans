# X266 Identify the learners in the cumulative-bound study

Priority audit row · S3 · [EFA-083, confirmed](https://github.com/esbraun/cleverly-beta-plans/blob/e5ab983fe24cbe8260faab8e4717cef0f5a6d5ab/external-review/external-follow-up-audit-findings.md#L3632) · docs

## Evidence

The study page attributes the automatic bound results to default learners. Both study paths pass logistic regressions for the outcome, treatment and censoring and a linear regression for pseudo-outcomes. Omitted public learner arguments select Super Learner. The local study shorthand is undefined on the user-facing page.

[Audited source](https://github.com/esbraun/cleverly-tmle/tree/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e) at `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`.

- [`R-long-X164-results.md`](https://github.com/esbraun/cleverly-beta-plans/blob/e5ab983fe24cbe8260faab8e4717cef0f5a6d5ab/external-review/external-follow-up-audit/R-long-X164-results.md)
- [X164-F5 historical finding](https://github.com/esbraun/cleverly-beta-plans/blob/e5ab983fe24cbe8260faab8e4717cef0f5a6d5ab/external-review/library-audit-2026-12-06/findings/X164-F5.md)
- [Evidence page](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/cumulative-bound-rate.md#L21)
- [Learner arguments](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/studies/cumulative_bound_rate.py#L485-L506)
- [Study manifest](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/canonical/cumulative_bound_rate/manifest.json#L89)

## First step

Read the page setup, accuracy row and limitations beside tests/studies/cumulative_bound_rate.py lines 485–506, the manifest and the public longitudinal learner resolution. Locate the generated text in tests/studies/evidence/descriptions.py.

## Acceptance criteria

- Name the learner choices on both estimator paths and the primary row. Use default only for the automatic cumulative bound or explicitly define any local shorthand.
- Match generated descriptions, study page and manifest. Check regeneration without changing thresholds, benchmark numbers or support status.
- Keep the evidence separate from any future run with an ensemble. The X164-F5 historical diagnostic and different study under X244 do not test the public default learners here.
