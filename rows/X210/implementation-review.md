Merge after fixes and green gates. No further implementation review required.

0 blockers, 0 majors, 1 minor, 1 nit.

Reviewed cleverly-tmle codex/x210-coverage e4fbbc29054e7804c4e8054e365b1de813516700...2167189dc89a6358aee33c1da752fd0b7414c59a against X210 rev 2 (7ee81a72d380), scope and draft PR at plans 8f37a1b7015c.

## Verified, no finding

- The eight-file diff changes four pages, two study docstrings and two test modules. The band still uses inclusive calibration endpoints and the pointwise control a strict upper bound. Equal and reversed passing intervals demonstrate overlap. Swapping the observed intervals fails band calibration. Scale, reference and diagnostic branches remain separate. No estimator, support, provenance, study or nuisance changes. No plots, sweeps, assessment, refusals or exemptions are implicated.
- Independently pivoted 19,200 survival records by replicate and role. The 9,600 pairs give 6,940 both, 1,996 band only, zero pointwise only and 664 neither. All indicators match their own maximum and cutoff. Exact binomial 99% intervals round to [0.92389, 0.93734] and [0.71099, 0.73462]. The reported rates, 0.20792 descriptive difference and 1.92 percentage point shortfall agree. The dedicated curve batch stays separate.
- The shared test changes are necessary. Independent pairing catches lost, duplicated and mislabeled keys, invalid indicators and mixed scales. Shuffling preserves the result. Copy and swap carry the complete triples and check zero and negative signed counts. Equal totals with opposite discordances rule out assumed nesting. Ran the isolated synthetic and prose tests including corruptions and all three wrapped or affirmative mutations. No floor, allow-list, verdict or red ownership changed.
- Rechecked the default and stacked summary artifacts. All 25 and four control upper limits respectively fall below 0.95. Only categorical_ltmle and cde_z0 miss calibration in the default study. All four stacked bands pass. The pages preserve oracle, multiplier history, reuse, design and independent quantile qualifications. Sibling searches across docs and Python found no remaining equivalent positive attribution. The targeted paragraph and table checks preserve the separate comparisons.
- The draft discloses the shared tests and unchanged study status. No docs waiver or map change. Relied on the reported docs-impact pass. No suite, regeneration or study run in this review.

## Findings

- Minor — tests/unit/test_method_evidence.py:3566. The synthetic pairing run emits Pandas4Warning for DataFrame.join with rsuffix. Join control["covered"].rename("covered_point") and keep one-to-one validation. This works across the supported pandas range. Other rsuffix uses predate this diff in tests/diagnostics/x8_drtmle_treatment_correct/run.py, tests/studies/canonical_adaptive_iptw_pairing.py, tests/studies/evidence/interval_audit.py and tests/canonical/parametric_gformula_study/fixtures.py.
- Nit — rows/X210/pr-body.md:7. The draft gives differing transformations and cutoffs as the reason the comparison is descriptive. Say that neither registered check tests a difference, and that differing transformations prevent attribution to the cutoff alone.

## Remediation

| Finding | Disposition | Reason |
| --- | --- | --- |
| Pandas join warning | Fixed in f83a8ad0519 | Explicitly named the control series and kept one-to-one validation. All three focused evidence tests passed without warnings. |
| PR wording | Fixed in 9ebb5d907d13 | Distinguished the lack of a difference test from the lack of isolation of a cutoff effect. |
