# X240 statistical claims review

Reviewed docs from bdeda5662 through bb8be98348c289d66a988585bc5768d3e30c1630, including eb46a7647. Plans at 50315ab405232e1e4bdccb8124bb541e424fdc2d, X240 §7. **Revise and repeat.** Two blockers, zero majors, minors or nits.

1. **Blocker.** docs/roadmap-delivered.md line 14 and docs/technical-reference/index.md line 35 retain a false 500-case pass count. In tests/canonical/case_control_known_prevalence_small/performance-tests.csv the design_ii_j2 log RR has an SE-ratio upper endpoint of 1.2149 above 1.20. Only 11/12 pass. Correct the summaries and reconcile the linked case-control-known-prevalence-small.md reading at lines 48–50 with the CSV. Coverage spans 0.9475–0.9867 and SE ratios 0.9862–1.1523. The smaller record supplies no new support.
2. **Blocker.** The same X7 roadmap row calls the txshift comparison pending. tests/canonical/two_phase_tmle/equivalence.csv records two passing paired comparisons of 1,200 shift draws each, for declared and parametric sampling probabilities. Distinguish these recorded comparisons from the pending rerun. Neither comparator covers case-control.

## Verified claims

I matched all 40 keyed measurements at printed precision in case-control-known-prevalence.md to performance-tests.csv and properties.csv in tests/canonical/case_control_known_prevalence and recomputed extrema by group. Checked the manifest, declaration, support rows, rerun ledger and adjacent summary records. No tests, raw replicate reads or new runs.

- Primary 12/12. Coverage 0.9375–0.9642 and SE ratio 0.9860–1.0444 share the I J1 treated minimum. Matched RR and untreated mean give the respective maxima. Every primary has 1,200 draws. All 60 property rows have zero failed replicates.
- Positive calibration for I has eight passes, SE ratio 0.9935–1.0161 and coverage 0.9422–0.9525. The I J1 untreated mean minimizes both. J3 untreated and RR maximize SE ratio and coverage. Matched untreated minimizes both matched ranges, 1.0192–1.0481 and 0.9522–0.9642, with RR and treated maxima respectively.
- Full 99% coverage intervals fit 0.92–0.98. Three matched SE-ratio upper endpoints exceed the 0.93–1.07 band, ATE 1.0805, treated 1.0710 and log RR 1.0828. This is failure to establish calibration on the high side, consistent with X151-F5. No claim of demonstrated undercoverage. Nine positive passes plus 40 controls give 49/52. Role excludes eight diagnostics even where CSV flags are true.
- Twelve shrunken controls (factor 0.70) have ratios 0.6954–0.7337 and upper endpoints 0.7171–0.7579. Twelve noise controls have 0.7032–0.7473 and 0.7250–0.7709. Both clear 0.93 from below. The four I independent-row arm controls have minimum lower endpoint 1.0944 above 1.07. The study IID_SE_RATIO constants support the rounded predictions. I contrast ratios 1.0551/1.0763 and 1.0020/1.0159 and matched own-weight ratios 1.0304–1.1460 are descriptive only.
- Each of twelve bias intervals excludes its equivalence region. I risk-scale bias spans 0.0805–0.4440, log RR biases are −0.4825 and −0.2218. Matched absolute standardized bias spans 1.4479–1.5875.
- Binary in-sample arms, ATE and RR with exact prevalence match the recorded targets. OR remains experimental even alongside RR. Estimated prevalence and cross-fitting have no such evidence. Matched eligibility retains the 2,000-set floor and imbalance checks. The model description adds no learner restriction, tracking or general assurance. No new theory or comparator claim for case-control.
- Two-phase has 8/8 subject rows with coverage 0.934–0.959 and 28/28 gated properties after separating two reference rows and two diagnostics. Smaller two-phase has 8/8. Pending notices survive across the five edited pages. The ledger includes both case-control sizes and the main two-phase study.

An additional pre-existing inconsistency outside the docs diff is the all-pass statement in tests/canonical/case_control_known_prevalence/README.md lines 3–4. Preserve the recorded results when correcting prose.

## Remediation at 311c6a928

| Finding | Resolution |
| --- | --- |
| 1 | Adopted. Correct the 500-case record to 11/12, the ranges and the matched RR upper bound in the roadmap, index, small evidence page and relevant summaries. The smaller study confers no support. |
| 2 | Adopted. Distinguish both completed two-phase txshift comparisons from the pending rerun. |
| Linked documentation | Correct both case-control READMEs while preserving all recorded data and manifests. |
