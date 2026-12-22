Merge after fixes. Statistical claims only.

0 blockers, 0 majors, 1 minor, 0 nits.

Reviewed all eight files in `d13835f3229..1db9dfe4872` against X219 Rev 3 and scope. The label checks assume the planned production change. I read the corresponding T54 working tree and witnesses at `3f32e60f0cf` separately. No study or suite run.

## Verified, no finding

- **Theory.** For each arm, adding the expectation of its influence curve at the fitted law to the plug-in error gives the expectation of (1 − true propensity / fitted propensity) times the targeted outcome error. The treatment score is orthogonal to the arm gradient. A fixed valid subset permits both errors to shrink. An omitted predictor of treatment can leave first-order error. Neither a diagnostic nor declaring the subset establishes validity. Differences subtract gradients. Ratios and odds ratios instead rescale both gradients by mean-dependent derivatives, so their variance involves the joint covariance and interval scale. Smoothness in the interior supplies no finite-sample coverage result.
- **Evidence.** Checked `tests/studies/_option_adjustment_laws.py:68–74,295–355`, `canonical_option_treatment_adjustment.py:71–82,151–186`, and `option_treatment_adjustment_properties.py:87,255` against canonical summary, performance, equivalence and property tables. Both LDA modes request all three. Primary in-sample coverage for ATE, ey0 and ey1 rounds to 0.9496, 0.9588 and 0.9521 over 2,400 replications. Worst absolute standardized bias rounds to 0.0256. All three accuracy checks pass. The two ATE calibration positives have 6,800 replications each. Their four controls, two robustness cells and one slow-error control complete the nine gates. Zero external comparisons. No ratio or stacked mean calibration. The sibling per-arm property target is also ATE.
- **Labels.** Evidence overview, grid, technical reference, scope table, both guides, option page and canonical README agree on the claims they cover. For eligible binary fits the planned P1 rows cover ATE in both modes and Wald means only in sample. A P2 request breaks the whole match. Neither row licenses derived results, even a reconstructed ATE. ATT, ATC, continuous outcomes and other methods gain no T54 coverage. See `tests/unit/test_option_adjustment_witness.py:390–496` and `test_option_support.py:139–159`.
- **Learners.** The Newton logistic fits, omissions and offset agree with the study. The independent-observation Donsker qualifier applies to in-sample Wald inference, with point and stacked exceptions as described in `_support.py:1758–1774,3743–3753`. A flexible learner example tests routing alone. The learner guidance leaves choice and validation with users, points to diagnostics and claims no certification.

## Finding

- **Minor** at `docs/technical-reference/method-evidence/option-treatment-adjustment.md:25` (existing adjacent text). The trailing ladder appears to include the correct-outcome LDB fit. Only the two perturbed fits ran at 1,000, 4,000 and 16,000. Attach those sizes to the perturbed pair and give the unperturbed declared fit n = 2,000, matching `instrument_parametric/n2000`. Its 0.9258 coverage is diagnostic. The increasing magnitude of standardized bias belongs to the perturbed restricted ladder.

## Remediation

| Finding | Disposition | Reason |
| --- | --- | --- |
| Minor 1, LDB sample sizes | Fixed in `ba4338c0b8c` | The declaration and canonical `properties.csv` agree. Both perturbed fits used n = 1,000, 4,000 and 16,000. The unperturbed declared fit used only n = 2,000. The table now separates them. No change to theory, scope, study or inference. |

A Python assertion comparing the sample sizes in the LDB fits cell with the recorded groups failed before the edit and passed afterwards. `python -m tests.prose` and `python -m tests.prose --update` left the ledger unchanged with zero undecided findings. `python -m pytest -q tests/unit/test_documentation_prose.py` passed all 25 tests. `git diff --check` passed for the edited page.
