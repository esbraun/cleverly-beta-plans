# X263 Explain when a different classifier can receive a placebo verdict

Priority audit row · S3 · [EFA-080, confirmed](https://github.com/esbraun/cleverly-beta-plans/blob/3e9ee49be14efca23d0c07f0091c4d9234b552f4/external-review/external-follow-up-audit-findings.md#L3529) · docs

## Evidence

The validation reference promises descriptive output after a learner change. The decision scope stopped checking nuisance learner identity in X129. The evidence page allows an extension under a rate condition.

[Audited source](https://github.com/esbraun/cleverly-tmle/tree/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e) at `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`.

- [`reviews/G-band-challenge.md`](https://github.com/esbraun/cleverly-beta-plans/blob/3e9ee49be14efca23d0c07f0091c4d9234b552f4/external-review/external-follow-up-audit/reviews/G-band-challenge.md)
- [`G-band-plan.md`](https://github.com/esbraun/cleverly-beta-plans/blob/3e9ee49be14efca23d0c07f0091c4d9234b552f4/external-review/external-follow-up-audit/G-band-plan.md)
- [`briefs/G-band-fixed.md`](https://github.com/esbraun/cleverly-beta-plans/blob/3e9ee49be14efca23d0c07f0091c4d9234b552f4/external-review/external-follow-up-audit/briefs/G-band-fixed.md)
- [`probes/G/band_fixed.py`](https://github.com/esbraun/cleverly-beta-plans/blob/3e9ee49be14efca23d0c07f0091c4d9234b552f4/external-review/external-follow-up-audit/probes/G/band_fixed.py)

## First step

Compare validation-methods.md lines 4035–4038 with refuter-calibration-band.md lines 149–153 and validation/_interpretation.py lines 1060–1124 and 1694–1736.

## Acceptance criteria

- Reconcile the learner condition across the validation reference, study page and user-facing decision. Explicitly identify which classifier was measured.
- Hold the ratio method and other scope fields fixed when checking changed classifiers at five folds. Preserve the ineligible refit-count control.
- Distinguish changing learners from switching to a conditional density. No conclusion about actual false alarm rates follows from the scope match.
