Merge after fixes. Both fixes verified. No further remediation required.

0 blockers, 0 majors, 0 minors, 0 nits.

## Verified, no finding

Repeat implementation and statistical-claim review of audit/x216, 8c56abdf06c..b6f35780b30, against X216 scope and plan rev 2.

- The continuous-policy page has eight top-level limits at e016075d85e, seven at 8c56abdf06c and eight at b6f35780b30. The restored limit describes ordinary targeting without cross-fitting. The primary paragraph still specifies pointwise Wald intervals. The calibration and cap-control sentences moved intact. The validation grid still declares eight limits. The seven-item version fails the unchanged counting rule in tests/unit/test_method_evidence.py:4470.
- tests/studies/canonical_shift_policies.py and shift_policy_properties.py confirm in-sample targeting, 320 primary bins and 20 bins for both-correct calibration. The capped +0.5 versus natural contrast alone has separate interval calibration. The registered lmtp_shift properties show a passing positive and shrunken-SE control at 4,000 draws each. Removing the cap belongs to the separate cap-necessity pair at 1,200 draws.
- For +1 uncapped versus current practice, the registered point_shift_learned_density performance table gives SE ratio and coverage of 0.8025 and 0.8967 in sample, 1.0382 and 0.9583 with cross-fitting, and 0.9570 and 0.9442 for the in-sample oracle across 1,200 draws. The revised point-treatment page identifies 0.9570 as the ratio. The law module confirms the declared cross-fit range and the oracle density on the fit grid.
- Only two Markdown pages changed. No learner certification, gate, exemption, test, threshold, estimator or study changed. No new claim about other policies. I checked artifacts and declarations directly. The parent handles test execution.

## Findings

None.
