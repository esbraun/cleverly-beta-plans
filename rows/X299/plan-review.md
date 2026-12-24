implement

Reviewed X299 rev 1 at plans `2b450b1ff229864cc083c56fb2a3e25e46e90a6c`
against library `8eb4dc1501c890fbe451b5a0058a5f97610a2f55`.
Blocker 0, major 0, minor 0, nit 0.

| Claim | Verdict |
| --- | --- |
| Historical evidence and scope | Verified. EFA-116 at the scope pin, R-projection-result.md:114–134 and archived base.py:1753–1766 support the quoted clocks, equality and mechanism. The plan separates the Linear comparison from the same-fit intervention. |
| Single read and error order | Verified in estimators/base.py:2099–2139,1129–1143,2177–2226 and effect_modification.py:659–667. Marginal and stratum aliases follow terms. Withholding precedes selection. The getter is deterministic on a fixed fit, including a named term, nonempty allclose-to-one columns and multiple matches. Each old list iteration and the helper argument trigger separate reads. |
| Covariance and inference | Verified in base.py:1069–1101 and effect_curves.py:166–304. Preserve ordered selected aliases for the repeated matrix rule and leverage scaling, including selection of all terms before missing-intercept refusal. Empty selection skips repeated covariance. Ordinary covariance remains inside the helper. Finite, rank, reference, score margin and solve logic stay intact. |
| Theory and composition | No finding. Fixed-input reuse leaves projection target, identification, estimation, influence curves, remainder and interval availability unchanged. No regression on an estimated index or swap under the linear-remainder audit. Existing refusals and all plot and assessment inputs remain identical. No extra result type, option, support value, sweep or matrix entry. |
| Test sensitivity | Verified test_projection_compositions.py:805–809,865–940,1008–1024 and test_conditional_contrast.py:334–389,495–589. The existing repeated helper has one slope. Use the planned additional correlated slopes for order and off-diagonal checks. Independent matrix calculation, RP4 separation, forwarded aliases, perturbed and unnamed intercepts, repeated calls, positive learner controls and withheld draws distinguish incorrect shortcuts. Singular and nonfinite injections exercise distinct errors. |
| Replay and evidence | Verified R-projection-warm.md dispatch and R-124, res_early.sh:15–21,69–71, archived X159 builder and res_early.py:101–104,386–422,445–470,503–597. Native report timers precede restored getter controls. The candidate requires revised expected counts and timing direction. Same worker and matched revisions, separate cold and warm observations, learner accounting and full equality against native isolate the scan cost. Both pairs of caps fit the allocation. Performance evidence only, with no calibration gate or statistical power claim. Separate GCP preflight and release remain pending. |
| Nuisances | No finding under science.md. Existing LogisticRegression in both repeated fixture slots, OracleOutcome and OracleTreatment in the refusal control and archived L0 logistic classifiers for treatment and by-arm outcomes serve test or workload purposes only. No new learner, support tracking, certification or learner guidance. |
| Documentation and studies | No finding. Checked roadmap eligibility and completion, architecture performance, contributing and testing guidance, method-benchmarking.md:626 onward and guide/studies.md sizing. Result-neutral change. No study rerun or recorded-before entry. `rg -w X299 docs tests` found no row reference. Apply docs impact to the final diff. |
| Open questions | None. |

## Findings

No findings. Static review only. Historical measurements are from the cited review.
