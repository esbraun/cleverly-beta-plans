## What this changes

Start with `src/cleverly/_support_rows.py`. Both case-control designs shared a support family for risk and odds ratios, but only the risk ratio had interval measurements. Restrict each support record to the measured targets. A derived ratio uses the operation and ordered arms even when the caller renames it. A mixed result keeps the evidence for its measured siblings.

## Evidence

The registered `case-control-known-prevalence` and `case-control-known-prevalence-small` studies stand. The smaller record is reporting only. The fix changes support metadata without changing fitting, variance, intervals or study inputs. Other studies are unaffected. No artifact, seed, threshold or exemption changed.

The shared design test now checks the two control counts, matched and sparse cases, estimated prevalence, labelled arms, inherited bootstrap restrictions, summaries, exports and serialization. Six regression witnesses failed on the original source. The bootstrap check attaches deterministic draws because this design does not offer a bootstrap fit.

The shared outcome-tail grid keeps all 69 keys. For both case-control rows it requires RR support and checks that unnamed point and Wald requests preserve the binary qualification without claiming study evidence.

## Docs

Correct the main and smaller study summaries, their READMEs, the point-treatment reference, evidence guide, reference index and delivered roadmap. Preserve the pending notices and the three matched calibration exceptions owned by X151-F5.

Docs-waiver: docs/technical-reference/inference.md: The label and reason change for case-control targets. Variance, intervals, inference status and the historical calibration warning stay the same.
Docs-waiver: docs/user-guide/results-assessment.md: Readers retrieve support reasons through the same summary and export fields. The point-treatment reference explains which case-control targets qualify.

## Checks

- [x] Ruff and formatting on changed Python files
- [x] Mypy on 369 source files
- [x] GCP integration checks on 67cde0106, 1,457 passed and 32 skipped across support, evidence, the matrix, arm leverage, derived results and case-control fits
- [x] 25 prose checks passed, then six affected prose and rerun checks passed after linking both studies
- [x] Docs impact, prose checks and strict Sphinx HTML
- [ ] CI test shards, packaging and installation

The initial broad verification used a lean checkout missing replicate files. The targeted evidence checks used the complete data. The separate all-study check exceeded the available GCP window. CI verifies the full set of registered studies.
