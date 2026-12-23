## What this changes

Start with `src/cleverly/_support_rows.py`. Both case-control designs shared a support family for risk and odds ratios, but only the risk ratio had interval measurements. Restrict each support record to the measured targets. An arm ratio qualifies in either direction when its interval matches the measured RR procedure or its reciprocal. Renaming the result does not change the operation. Custom contrasts and bootstrap intervals remain experimental. A mixed result keeps the evidence for its measured siblings.

## Evidence

The registered `case-control-known-prevalence` and `case-control-known-prevalence-small` studies stand. Both now use the reporting policy. The smaller study confers no support. Its exemption rationale now describes the larger record accurately. No exemption was added. The fix changes support metadata without changing fitting, variance, intervals or study inputs. Other studies are unaffected. No study data, seed, threshold or exemption membership changed.

The shared design test checks that each clustered derived ratio retains the binary and cluster conditions once. It pins the current warning to Design I, excludes the old warning from Design II and checks the two control counts, matched and sparse cases, estimated prevalence, labelled arms, inherited bootstrap restrictions, summaries, exports and serialization. Six regression witnesses failed on the original source. The bootstrap check attaches deterministic draws because this design does not offer a bootstrap fit.

The shared point-ratio route test passes the operation into the expected support calculation and independently pins the missing OR reason. The design test also verifies reciprocal log-scale inference and the limits retained for bootstrap intervals.

The shared outcome-tail grid keeps all 69 keys. For both case-control rows it requires RR support and checks that unnamed point and Wald requests preserve the binary qualification without claiming study evidence.

## Docs

Narrow the data-design guide to the measured targets. Correct the per-control weights in the larger study description, the main and smaller study summaries, their READMEs, the point-treatment and inference references, evidence guide, reference index and delivered roadmap. The 0.2.12 records merged in #1267 supersede the earlier case-control reports. All matched calibration checks now pass. The untreated mean at both Design I counts and the log risk ratio at one control have over-wide intervals under X315-calibrated-variance. The two-phase rerun is still pending.

Docs-waiver: docs/user-guide/results-assessment.md: Readers retrieve support reasons through the same summary and export fields. The point-treatment reference explains which case-control targets qualify.

## Checks before and after the 0.2.12 evidence sync

- [x] Ruff and formatting on changed Python files
- [x] Mypy on 369 source files
- [x] GCP integration checks on 67cde0106, 1,457 passed and 32 skipped across support, evidence, the matrix, arm leverage, derived results and case-control fits
- [x] 25 prose checks passed, then six affected prose and rerun checks passed after linking both studies
- [x] Docs impact, prose checks and strict Sphinx HTML
- [x] CI test shards, packaging and installation on 51cec43b2 before the sync with #1267
- [x] GCP after #1267 and #1278 on ed072c985, 1,511 passed and 32 skipped, including all seven declared case-control limitations and derivative support. Mypy passed on 369 files.
- [x] GCP on 35779d531 after #1269 and #1276, 1,693 passed and 32 skipped. Mypy passed on 369 files. Prose and strict Sphinx passed.
- [ ] Integrated CI after #1269 and #1276, covering cluster qualifications and reciprocal risk ratios

The initial broad verification used a lean checkout missing replicate files. The targeted evidence checks used the complete data. The separate all-study check exceeded the available GCP window. CI verifies the full set of registered studies.
