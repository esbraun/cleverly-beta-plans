# X273 Match derivative C-TMLE support to each target
Rev 1, 2026-12-22

## 0. Sources read and confirmation

EFA-090 still applies at cleverly-tmle `bdeda5662418857d758475b5b8d540aefb53ce54`. All library locators below use that revision. This is a static confirmation. [Scope](scope.md) links the audit. [Independent review](../../external-review/external-follow-up-audit/reviews/D-derivative-review.md), lines 18–55, 110–186, identifies the committed cells and distinguishes the independent draw from the exact replay.

- `tests/studies/canonical_ctmle_derivative.py:109–113,278–296` requests only ATE, with reference zero for three arms. `tests/studies/ctmle_derivative_properties.py:179–210,346–356,390–412` selects one truth and one estimate even when the fit computes two differences. `tests/studies/evidence/properties.py:522–560` and `evidence/schema.py:54–78` score the estimate's own interval. Computing another truth or jointly targeting all arms supplies no coverage observation for it.
- `src/cleverly/_support_rows.py:188–223,2571–2620` still grants P1 across the five designs, with P2 and automatic derived eligibility on three arms. `_support.py:2093–2102,3896–3900` loses within-family distinctions and applies an optional name gate only to Wald. None of these five rows sets it.
- `docs/technical-reference/collaborative-tmle.md:492–510,534–545` gives the shipped expansion, conditions and evidence limits. `tests/canonical/recorded-before.md:112` records that the measurements predate changes to the standard error and limits. Do not claim fresh coverage for current code. No new literature claim.
- Apply `docs/roadmap.md:225–232,364–370`, `docs/architecture-invariants.md:10–19`, development guides on contributing, selective testing and method benchmarking (§ When a study reruns), and plans guides on process, natural extensions, linear remainders and study sizing. X273 is an audit correction with no library roadmap entry.

## 1. Contract

Restrict positive support to the native point target and its measured pointwise procedure, subject to every existing condition. Each row cites `ctmle-derivative` only for eligible estimates.

| C10 suffix | Property cell | Eligible difference |
| --- | --- | --- |
| in_sample | in_sample | binary ATE |
| stacked | cross_fitted | binary ATE |
| missing_outcome | missing_outcome | binary ATE |
| clustered | cluster_robust | binary ATE with cluster variance |
| multi_arm | multi_arm | second encoded arm minus first only (study 1 vs 0) |

Use the study's order in the fitted arm design. Pure label changes preserving that order change no estimating equation. Another comparison, including 2 vs 0, has different weights and covariance and cannot inherit the result. Restrict to the measured direction, including binary. Do not promote an alternate reference. Retain ordinary default binary ATE. No new fit refusal or withholding. Keep numbers and intervals available under their existing statuses. For an uncovered target say “The derivative C-TMLE study checked only the binary ATE for this design.” For three arms substitute “the difference between the second and first encoded arms (1 vs 0 in the study)”. For the wrong procedure say “The derivative C-TMLE study did not check this interval procedure.” Explain both gaps where applicable.

This includes every absolute arm risk and direct constructor RR and OR. [X271](../X271/plan.md) owns post-fit functions and ratios, including custom names. No callback recognition here. No changes to other strategies, learners or inference mathematics.

## 2. Theory

Under consistency, exchangeability given W, positivity and conditionally ignorable outcome missingness, identify risk by the population mean of Q_a(W), the observed conditional mean in arm a. With R the observation indicator and p_a the product of treatment and observation probabilities, the arm curve is I(A=a)R(Y−Q_a)/p_a + Q_a − risk_a. Difference the curves in target order and aggregate by independent cluster where applicable. The arm remainder is E[(p0_a/pn_a−1)(Q0_a−Q*_a)]. This is a product under the existing consistency and rate assumptions, without the estimated-index linear remainder. No new H1/H2 case. Equal shifts in both risks preserve the difference while altering levels and generally both ratios. Delta-method availability cannot establish their calibration.

## 3. Implementation

Paths below are under `src/cleverly`.

1. Declare a private target restriction on the five SupportRows beside `_support.py:3292–3323` and `_support_rows.py:2571–2620`. Distinguish binary and three-arm patterns. Keep multi-arm P2 in the fit matching envelope so mixed requests preserve ATE. Suppress its automatic derived kind at construction and explicitly describe the measured subset in limits. Do not change the global P1/P2 rule for unrelated rows. The row match alone identifies a configuration.
2. Resolve the native target at fit time with actual requested stems, arm axis, data.arm_codes, arm_label and resolved reference (`estimators/tmle.py:7808–7857,9059`). Carry the restricted eligible key set on the private Classification (`_support.py:3548–3572,5789–5806`) or equivalent immutable fit context retained on restamps. Construct keys forward with `targets/base.py:128` and native collapse rules, including bare binary ate. Require the fitted reference to equal the first code, using explicit None checks. Require a unique native match. Never split rendered labels, trust a numeric-looking string, or authorize an absent target by a bare name. No global SupportKey expansion.
3. In `_support.py:3791–3948` apply this restriction to point and interval kinds before returning support. Require native target context even for explicit kind overrides. For intervals pass the actual estimate metadata from `inference/influence.py:1049–1064` and `estimators/_arm_leverage.py:780–799`. Check the native 95% pointwise procedure (inference alpha .05, distinct from submodel alpha .995), ordinary Wald kind with the fitted difference's own interval rule, including correlated MOVER on eligible bounded iid components and identity for clustered differences (`inference/influence.py:2208–2268`). Preserve native data-dependent fallbacks of that rule. Reject substituted scales, references, nonnative components, alternative confidence levels, alternate aggregation, bootstrap and simultaneous claims without matching evidence. Fail closed on missing context. Keep existing non-C10 wald_estimands semantics. Do not treat a forced point kind as authority for a shown interval.
4. Accumulate reasons through existing experimental construction. Preserve matched row as provenance, limits, conditions and negative citations. No positive study citation on a miss. Keep F44 independent (`_arm_leverage.py:331–344,780–799,888–949`, `_inference_status.py:1735–1755`). Both arms determine sparse status, including reference zero. Neither sparse status nor a target miss should erase the other. Retain cluster floors, shortfalls and truncation checks.
5. Audit headline, pooled and fold-evaluated reports (`estimators/tmle.py:9565–9583`, `estimators/base.py:446–455`), repeat and condition restamps (`tmle.py:1402–1412`), retarget, stored pre-check record, component records, combined and band support (`_support.py:336–419,5095,5454–5525`). Only the scored headline procedure or an identical copy can qualify. Keep the native ATE independent of the unmeasured marginal intervals. Ensure reconstructed classifications cannot silently restore broader claims.

## 4. Discriminating checks

- Extend `tests/unit/test_support_rows.py:1055–1088` to replace unconditional kind positives with named measured positives, targetless negatives, explicit point and Wald misses and absent derived. Preserve C09, limits and alpha tests. Extend `test_support_label.py:951–984` or adjacent focused tests. Pin the five cells to the declaration in the study-aware tier. Review and disclose shared test changes. No exemptions or threshold edits.
- For all five rows exercise public CausalStudy with CollaborativeTMLEMethod and lower CTMLE.fit, both derivative, using declared bounds, correct split, observation indicator and equal cluster design. Request ATE and all levels separately and jointly where available. Include binary aliases. Check direct RiskRatio and OddsRatio and lower rr/or with reference 0, alone and mixed with ATE. Test both three-arm contrasts on the same fit. Verify a sufficiently dense 1 vs 0 positive with 2 vs 0 experimental even when neither is sparse. Include relabelled arms, misleading numeric strings, reversed and changed references, absent/ambiguous identity and post-fit rename to a measured key. Mutate confidence level, procedure and kind independently. Keep binary RR no-match, default submodel mismatch and tight bounds controls.
- Use the two fixed audit designs (review lines 110–186) as small regression witnesses. Seed 78021 flags arm 2 and seed 420613 flags arm 1. Check actual leverage counts before labels, level by level and pair by pair. Also make only arm zero sparse in a deterministic block fixture. Both comparisons must carry F44 there. Removing either operand, promoting by family, or testing only experimental without the reason must fail. Do not require an unmeasured target to trigger F44.
- Compare support label, reason, evidence, limits and row in objects, ordinary/full summaries, frames and propagated records wherever exposed. Include current save/load and retarget. Assert unchanged inference, point, curve, SE and endpoints against the same fit with only the restriction removed in a test double. No new mathematical term requires an exact-law study. Run focused support, derivative, arm leverage and rendering tests, then CI.

## 5. Studies

Zero CPU-hours. No new or repeated study, comparator, artifact or verdict change. This corrects attribution only. No reason to question the existing ATE runs. A future positive claim requires separately scored target and interval evidence. The R comparison remains limited to its measured binary scenarios.

## 6. Plots and assessment

No new class, method, target, option, estimand, support key, KINDS or matrix entry. Plot and assessment availability is unchanged because estimates, curves and fitted inputs are identical. Check a mixed result's plotted labels and any diagnostic or assessment carrying support against its individual records. A band or post-fit contrast cannot recover positive support via a parent row.

## 7. Documentation

Update `docs/technical-reference/collaborative-tmle.md` at the C10 evidence paragraph and `docs/user-guide/reading-output.md:228–262` with the measured set, mixed-report example and separate F44 reason. Cross-link `docs/technical-reference/method-evidence/ctmle-derivative.md:127,133` without changing generated results. Check methods-learners and evidence indexes for broader wording, run docs impact and strict docs build. No roadmap deletion.

## 8. Order

Land and review this plan, then implement the registry and stamping with regression checks, verify propagation and documentation, and complete implementation and docs reviews before merge. Coordinate shared support files and tests with X271. Neither positive gate depends on the other's implementation. Recheck integration in merge order.

## 9. Open questions

None. Preserve measured native differences only and keep unmeasured results experimental.
