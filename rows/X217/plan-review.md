implement

Reviewed X217 Rev 1 at plans `65c61344eafed5f722c7e15f327d60848b4caee2` against cleverly-tmle `e88577adc2a52c09f2b17ed45d9a70abb5c99283`. No prior decisions assumed.

Blocker 0 · Major 0 · Minor 1 · Nit 0

| Verified plan claim | Verdict |
| --- | --- |
| The audit separates joint requests from evidence for a target. | No finding. EFA-034, D2 lines 46–57 and D-3 cases 292–295 agree. The aliases resolve settings. The audit probes demonstrate the original label error. |
| Only in-sample binary means have direct interval evidence. | No finding on the decision. The canonical declaration at 57–63 and 169–190 and the accuracy table at 42–49 show coverage and SE ratios for both means and ATE. The property code at 76, 155–163, 229 and 253–263 reads only ATE despite the law requesting all three. The projection and replicate rows have distinct targets or sampling designs. See finding 1 on traceability. |
| The influence curves and theory permit the existing estimates. | No finding. Under the stated assumptions each residual is weighted by the inverse arm probability. Differencing gives the ATE curve. The log and logit derivatives give the stated log-ratio curves on the interior. Arm-specific regression uses W directly. The ordinary product remainder passes the linear-remainder audit. There is no estimated-index substitution. These facts establish no simulation coverage for ratios. |
| P1 alone excludes ratios and removes the automatic derived license. | No finding. Checked the builder, family map, subset matcher and T53 constructors. The mixed request loses the row for all outputs as in the T11 test at 974–980. The estimate-name check is necessary within P1. Keeping the cached classification separate from final Wald support preserves point-only decisions. |
| Downstream evidence follows final estimates. | No finding. Checked the cited stamping, sparse, retarget, CV and result paths and other support_for call sites. Both public transformations require derived support. The proposed two parent cases test distinct failure paths. Repeated splitting has a distinct key, so check the row actually matched before expecting a stacked restriction. |
| The test change preserves scientific controls. | No finding. The blanket expectation in test_option_outcome_by_arm_witness.py must change. Every study output remains checked. The planned key, kind, label and reason assertions distinguish a blanket downgrade from a lost restriction. Verified the training spy, pooled discrepancy, exact-law mutations, four training sites, mixed-family test and support cases. No exemption or threshold edit needed. Update the witness module description at lines 24–25 alongside the expectation. |
| Study classification and scope | No finding. The correction changes reported support alone. The declared fits, numerical results, controls and verdicts stand unchanged under the cited development rules. No run, power calculation, new control, red-cell decision or external theory source is needed. Existing refusals remain appropriate. |
| Plotting and assessment | No finding. No new result, method, estimand, engine, family, support-key value or option. No new sweep or matrix entry. Existing operations consume unchanged numerical inputs and must retain the corrected support when shown. |
| Documentation | No finding. Searched docs and tests for T53, outcome_by_arm and the study slug and checked the cited sections. The proposed pages cover the overclaims, including the validation grid and combined learner guidance. The index, settings, projection and replicate pages do not independently assert T53 ratio coverage. |
| Nuisance standard and decisions | No finding. The study uses Logistic for treatment and binary outcomes, FractionalLogit for bounded outcomes and LinearRegression for normal outcomes. Pooled and intercept controls and the hand-fitted LogisticRegression serve existing validation needs. No learner is added, tracked or certified. Keep user choice and validation responsibility explicit. No unresolved design question. |

## Findings

1. **Minor — identify the primary rows supporting the in-sample means.** Plan §3 step 1 lists only ATE property cells for the in-sample binary row. The registry describes `cells` as licensing cells or truth rows (`_support.py:3049–3053`). Both listed properties use `TARGET = "ate"`, while the means rely on the LB accuracy rows (`option-outcome-by-arm.md:45–47`). Include the LB primary truth references for ey1 and ey0 in the row and pin them in the exact-cell test. Keep the ATE calibration and robustness cells as planned. This makes the surviving evidence auditable without implying a dedicated calibration study for the means.

Static review of the cited code, documents and published tables. No studies or test suite run.

## Rev 2 remediation

| Finding | Decision | Sections changed | Reason for rejection |
| --- | --- | --- | --- |
| 1 (minor) | Adopted | §3 step 1 and §4 pin the LB primary estimands `ey1` and `ey0` alongside both ATE properties only on T53.in_sample.binary. | — |
