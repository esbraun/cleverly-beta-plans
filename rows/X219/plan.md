# X219 Check relative effects with restricted treatment adjustment
Rev 3, 2026-12-21

## 0. Sources read

Library anchors are at `e88577adc2a52c09f2b17ed45d9a70abb5c99283` unless marked X217.

- `rows/X219/scope.md`, EFA-036, gives the valid-restriction counterexample and acceptance criteria. This is an external audit fix. There is no X219 section to remove from `docs/roadmap.md`. Its Eligibility and Definition of done (§§ starting at 224 and 363) separate theory, evidence and checks.
- `tests/studies/canonical_option_treatment_adjustment.py:73–77,177–201` uses only lda_in_sample for primary ATE and both means. `tests/studies/_option_adjustment_laws.py:69,323–357` requests all three in both modes. `tests/studies/option_treatment_adjustment_properties.py:87,243–255,281–289` scores only ATE. The published accuracy table and calibration statistics in `docs/technical-reference/method-evidence/option-treatment-adjustment.md:40–42,123–126` confirm this distinction. The primary reports coverage and SE ratios for the means but gates accuracy. Neither mode measures relative effects.
- `docs/technical-reference/point-treatment-tmle.md:1328–1376,1441–1451` gives the restriction, gradient and failure mechanism. The following is algebra on the existing targets, with no new literature claim.
- Follow `docs/architecture-invariants.md:10–26`, `docs/development/contributing.md:90–100`, `testing-strategy.md:219–230`, `method-benchmarking.md:626–642` in that directory and plans guides process (row path), science (natural extensions and linear remainder), studies (reruns and sizing).

## 1. Scope

Reproduction at base on LDA (n = 2,000, seed 712, declared SUBSET) found supported RR 1.21798491 in sample and 1.21654625 stacked, OR 1.47367133 and 1.46955517. Both modes supported mixed requests, post-fit ratios and smooth ratio contrasts. ATT was experimental. These single draws witness routing only.

Correct the evidence label on ordinary binary point TMLE under a declared strict subset. Keep the fit, influence curves, SEs, intervals, warnings and model restriction. No new refusal. Use these rules when all other support requirements hold.

| Requested directly | In sample | Stacked |
| --- | --- | --- |
| ATE alone | supported | supported |
| ey1 or ey0, alone or with ATE | supported | means experimental, ATE supported |
| RR or OR, alone, together or with ATE | whole fit experimental | whole fit experimental |
| ATT or ATC | experimental | experimental |

Match the entire requested family set as in X217. A mixed P1/P2 fit is outside the measured configuration. Request ATE alone for the supported control. No inference that a true restriction or a smooth transform verifies coverage. Post-fit ratios and smooth contrasts become experimental, including a reconstructed difference. Preserve unrestricted fits and unrelated options.

## 2. Theory

Under consistency, conditional exchangeability given W and positivity, write Qₐ(W) for the arm regression, gₐ(W) for treatment probability and μₐ = E Qₐ(W). Restrict gₐ(W) = gₐ(Wg) for a fixed subset. The arm gradient Dₐ = 1(A=a)(Y−Qₐ)/gₐ + Qₐ−μₐ remains orthogonal to treatment scores. The ATE gradient is D₁−D₀. At interior means RR = μ₁/μ₀ has gradient RR(D₁/μ₁−D₀/μ₀), and OR = odds(μ₁)/odds(μ₀) has gradient OR times the difference of Dₐ/[μₐ(1−μₐ)] in arm order 1 then 0. The covariance and scale matter for each interval.

The arm remainder E₀[(1−g₀ₐ/ĝₐ)(Q̂*ₐ−Q₀ₐ)] is a product under the restriction. Smooth transforms add second-order Taylor error away from boundaries. No estimated index, hence no H1/H2 exception. Under the usual targeting, empirical process and product-rate conditions this is standard delta-method theory. It cannot certify finite-sample calibration. If the restriction fails, a persistent g discrepancy can leave a first-order outcome error. Keep the LDB controls and declaration warning separate. No data-driven truth test or status change.

## 3. Implementation

- `src/cleverly/_support.py:1966–1971,3117–3135,3559–3628` maps means and ATE to P1 and both ratios to P2. The fit must match one row. In `src/cleverly/_support_rows.py:4575–4616` give both T54 rows only P1. Keep point_row defaults (134–153), option, splitting, IDs, slug, calibration cells and in-sample treatment_correct. Add primary ey1 and ey0 cell references only in sample. Add mode-specific limits on measured targets alongside the existing restriction and failure details.
- Use X217 (`d13835f3229`) SupportRow.wald_estimands via replace on T54.stacked only, frozenset containing ate. Its two name-aware stamps (`inference/influence.py:1053`, `estimators/_arm_leverage.py:332` at base) preserve ATE while unnamed and non-ATE Wald estimates read “This study checked only the ATE interval for this fitting mode.” No P2 match gives “No registered study covers this configuration.” with the existing nearest-row diagnostic. A nearest study is no evidence.
- Keep point and Wald only. `_support_rows.py:182–184,214–216` adds derived automatically when both P1 and P2 are licensed. Removing P2 closes that path. `src/cleverly/inference/results.py:802–884` and `_support.py:307–367` require derived authorization even for supported components. Preserve “Row T54.<mode> licenses no derived estimate for this estimate.” using the actual row ID. No global changes to matching, kinds, stamps or study helpers.

## 4. Regression checks

Extend `tests/unit/test_option_adjustment_witness.py:303–339` with the study's deterministic valid LDA draw and setting overrides. Replace its blanket all-supported loop with exact per-name, per-mode assertions. Keep the missing-row mutation, unrestricted control, exact remainder and invalid-restriction witnesses and `tests/unit/test_option_support.py:139–159` default ATT/ATC control.

1. Both modes, each ratio alone, each with ATE, both together and all three. Require experimental, no row or evidence, no-match reason on every estimate. Include explicit ATT, ATE alone, each mean and both means with ATE. Pin binomial-only outcome, both point and Wald kinds without derived, the binary qualification and a continuous negative control. Assert exact T54 IDs, evidence, limits and stacked reason once where applicable, plus P1-only row keys and exact cells. Restoring either P2 or removing the stacked filter must fail distinct cases.
2. Assert nondegenerate numerical output, finite intervals, unchanged influence_curve status, consistency of top-level, retargeted, repeats, pooled and fold-evaluated reports where exposed, table and summary. Verify repeated and CV-evaluation splitting keys outside T54 remain experimental. Check supported study evidence is absent on stacked means despite their row ID. Check unrestricted binary positive controls. Compare post-fit rr and or from both means and smooth difference, quotient and odds ratio to hand calculations. Require experimental with derived reason once, retaining stacked component qualifications. Use a supported-input example to catch accidental derived licensing.
3. Run focused option witnesses including X217, design checks, option support, support rows and evidence/grid checks. Confirm the observed cases in `tests/studies/support_cases.py:3949–3966` still reach T54. Review every shared assertion edit against the measured cells. No loosened gates, exceptions or new tiers.

## 5. Studies

`option-treatment-adjustment` unaffected. Labels and documentation alone change. The primary arrays, ATE statistics, controls, declared verdicts and all other studies including X217's per-arm study are unaffected. No rerun, recorded-before entry, declaration, comparator, new calibration claim or pilot. Budget 0 CPU-hours. Sizing, power, red-cell reading and runner brief do not apply. Any positive ratio calibration claim would require direct target-by-mode evidence.

## 6. Plots and assessment

No new estimator, result class, engine, method, target, option, family or key value. All plots, validation, refutation and sensitivity operations retain their inputs, dispatch and eligibility. Where they display support they inherit the corrected record. No KINDS, sweep exemption or plot matrix change.

## 7. Documentation

Update `docs/technical-reference/point-treatment-tmle.md:1441–1451`, `method-evidence/option-treatment-adjustment.md:3–12,23,166–179`, `method-evidence/validation-grid.md:210` and `scope-and-refusals.md:449` under that reference. Distinguish requested means from in-sample primary coverage, ATE calibration in each mode, joint requests and derived support. Preserve generated results and LDB failures. Align `evidence.md:486–490` and the X217 passage `docs/user-guide/methods-learners.md:1261–1278` with X217's split paragraphs. Check `docs/user-guide/data-design.md:305` for consistency. Keep the existing comparator scope. No roadmap entry.

At `option-treatment-adjustment.md:173–175`, replace the blanket claim that flexible learners read experimental. The study measured only logistic GLMs for both nuisances, including controlled omissions and perturbations (`tests/studies/_option_adjustment_laws.py:199–221,307–329`). Keep the other outcome and method exclusions separate. For independent observations, a learner outside the recognized Donsker classes makes the in-sample Wald interval experimental. That condition does not apply to stacked fitting or point-only support (X217 `src/cleverly/_support.py:1758–1774,3743–3753`). The review's random forest example checks routing only. Leave the estimator and learner gates unchanged.

Follow `guide/science.md` (The nuisance standard) and X217's `option-outcome-by-arm.md:167–169`. Tell readers they choose and validate their learners for their data. A supported interval certifies no learner. Link to `../../user-guide/methods-learners.md#choosing-and-checking-learners` and point to `result.assess()` for diagnostics. Preserve the corresponding user-guide link when editing the option paragraphs. Check that guidance on each affected page that discusses learner choice.

Correct the current support description in `tests/canonical/option_treatment_adjustment/README.md:19–23`. For binary outcomes, T54 covers the ATE in both modes and the arm means only in sample. Requests that include the risk ratio or odds ratio are experimental. Leave the recorded run and artifacts unchanged.

## 8. Order and dependencies

Review plan and remediate. Stack on d13835f3229 and merge only after X217 lands. Verify its name guard and both stamps survive integration. Read library docstring and documentation rules. Show targeted failures before the fix, then implement and verify. Review implementation and remediate. Run Ruff, mypy, prose, docs impact against draft body and strict docs build, review docs, record study classification and shared test rationale. Use targeted local checks and CI for the full suite. Open only when merge-ready, merge after green jobs, then close plans records.

## 9. Open questions

None. Use the measured boundary above and reuse X217's guard.
