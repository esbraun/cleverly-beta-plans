# X218 Check density grid resolution on T21
Rev 1, 2026-12-22

## 0. Sources read

[Scope](scope.md), EFA-035. Library anchors below refer to e88577adc2a unless marked X216 (audit/x216 at 8c56abdf06c). The integrated implementation base is b933d94135b, merging X216 into e88577adc2a. Use X216 line numbers for the merged policy checks and the named functions for pre-merge anchors. CLAUDE.md, docs/roadmap.md:224,363, docs/architecture-invariants.md:10, docs/development/{contributing:90, testing-strategy:219, method-benchmarking:626}. Apply guide/rules.md, science.md (natural extensions, nuisance standard and linear remainder), studies.md (sizing) and step-prompts.md §§0–1. This is a correction of an evidence claim using the registered experiment. No new paper result is invoked.

- tests/studies/canonical_shift_policies.py:32–51,146–181,221–230,269 names the five targets, policy pairs and primary oracle. For n=2,000 and 800 draws, tests/canonical/lmtp_shift/performance-tests.csv gives five passing cleverly rows. Coverage for natural, +0.25 and capped +0.5 means was 0.95375, 0.95125 and 0.95000. Coverage for their two active-minus-natural contrasts was 0.94625 and 0.96625. This is reporting evidence with paired R lmtp 1.5.4 (method-evidence/continuous-modified-treatment-policies.md:3–24), using a 320-core-bin Python representation.
- tests/studies/shift_policy_properties.py:59–113,129–156,204–216,259–296,331 selects only the capped +0.5 versus natural contrast for interval calibration. With both nuisances correct on the quadratic conditional-normal law, 20 core bins, n=2,000 and 4,000 draws, properties.csv in that directory gives coverage 0.949 and 0.82025 for the shrunken-SE control. Both met their respective gates. The natural identity compares with the sample mean. It cannot establish population coverage. Other configurations include a 320-bin density-correct, wrong-outcome arm. Neither fitting other estimates in the same call nor observing a negative control gives those estimates a calibration result.

## 1. Scope

Narrow the in-sample known-density point TMLE T21 support claim. Keep every fit, interval, inference status and numerical option. No new refusal or change to T22, tuned caps, the classifier route, longitudinal fits or the separate stacked learned-density row.

| Realized grid under the standard construction | Eligible T21 estimates after X216 and all other checks |
| --- | --- |
| 320 intact core bins | Natural and the two measured active means, each active against natural |
| 20 intact core bins | Only +0.5 with cap 3 against natural, under the stated both-correct property conditions |
| Anything else, including unknown or collapsed | None |

The sign-reversed difference has exactly the same two-sided coverage by negation. Preserve X216's reference symmetry. At 20, explicitly qualify the supported contrast as Python property evidence only, conditional on correct outcome and density, without a robustness or comparator claim. Analysts choose and validate nuisances. Do not gate on learner identity, hyperparameters or guessed correctness. Granting the whole 20-bin fit would overclaim, while dropping the measured difference would discard direct evidence. No interpolation, monotone threshold or extrapolation above 320 follows from two experiments.

Experimental reason for an unmatched grid, with the actual count substituted, “T21 used 3 core bins in this fit. Primary evidence requires 320 core bins. At 20 core bins only the +0.5 shift with cap 3 versus natural course has interval calibration with both nuisances correct.” For missing or collapsed grids replace the first sentence with “The fitted density core grid is unknown.” or “The fitted density lost core bins to tied quantiles.” For other targets at 20 use “T21 has no 20-core-bin calibration for this estimate. Only the +0.5 shift with cap 3 versus natural course was checked with both nuisances correct.” No invalidation of computations.

## 2. Statistical argument

Under consistency, conditional exchangeability given W and shifted-law absolute continuity, the mean is E[Q(d(A,W),W)]. For +0.5 move A when A+0.5 ≤ 3 and otherwise keep A. The IC is r(A,W)(Y−Q(A,W)) + Q(d(A,W),W) − ψ, where r is the pushed-forward density divided by the observed density, summing overlapping branches (src/cleverly/interventions/policy.py:1948–1980). Subtract the reference curve for differences (targets/builtin.py:690–705,922–939). The drift is E[(r−r̂)(Q̂−Q)]. No estimated-index linear remainder, H1/H2 restriction or new withholding. Even exact bin masses can approximate the continuous ratio poorly. Fixed discretization error can persist and multiply outcome error, so coverage under correct Q gives no generic guarantee when Q is wrong. No new consistency claim.

## 3. Implementation

Paths relative to src/cleverly. _support.py:1350–1366 returns a declaration or “rule”. In point_key around :2331 only out-of-fold density records the setting. _support_rows.py:709 requires only density and known family for T21. Adding a global in-sample option would alter neighboring rows, ties for nearest row and the learned-route diagnostic. Instead follow X216's post-match pattern.

1. In learners/density.py:332–348,447–552,1758–1788,2453–2460 record the count after unique quantiles and before outer refinement alongside resolved core_bins and final n_bins. Share the existing edge construction with bin_edges, computing quantiles once, with no change in padding, occupancy or refinement. Carry a private optional count through _Grid and the density diagnostics. Keep explicit external edges without a proven core unknown. core_bins alone records the requested or default count even with ties. Extra tail and gap bins are part of the studied procedure. They neither disqualify a good core nor rescue a collapsed one. Resolve None by the actual source sample and default_density_bins (:163), never by assuming a fixed default or reading oracle attributes. A rule yielding the identical intact 20 or 320 grid gets the corresponding conditional claim. Do not infer the count from total edges or truncate an invalid setting.
2. In _support_rows.py (X216:3329–3333,3383–3390) associate T21 with primary 320 and property 20 plus its exact pair. Replace the permissive limit, keep the pair list and learned limits. In _support.py (X216:4566–4651,4654–4696,4862) compute immutable fit-specific eligibility **after** cached row lookup (:3370–3478), using the same policy roles, exact pair and effective reference. Keep row T21 and add a separate reason on failure. Never alter a cached classification, register overlapping rows, add a support-key value or move a near miss onto T22. Preserve unmatched nearest-axis text (:3497–3548,3622), including learner family and stacked bin mismatches. Keep the existing whole-fit X216 veto on bad maps or comparisons. Accumulate distinct reasons once.
3. Use a provisional reading for declaration classification (explicit setting or rule on T21's ordinary full dose sample). Recompute on every actual stamp from nuisance.diagnostics["density"] (estimators/_nuisance.py:839,3293–3305), including fixed shifts before X216's no-FittedPolicy early return. Require consistent, complete readings across draws. Missing diagnostics must override optimistic declarations. Rebuild on ordinary fit, retarget and result reconstruction (estimators/tmle.py:4658–4696,5006,8534–8561,9069 and estimators/base.py:1934–1948). Keep this metadata separate from replayed policy conditions so resolution cannot remove a policy failure or carry forward stale grid reasons.
4. Carry the eligible target names for 20 on a replaced Classification, deriving names from actual arms via targets/base.py:87,671 and the contrast builder. Never parse display substrings or trust policy names as shift values. Pass estimate name from inference/influence.py:1047–1055 to support_for (_support.py:3559,3651–3705), and where rebuilt by name (inference/results.py:2026). Unidentified targets cannot inherit the 20-bin exception. Keep unrelated kinds and existing restrictions, with empty T21 evidence on failure and normal row limits. Include the property qualification directly in the 20-bin success text. Verify repeats, retarget, combined reports and interval rebuilds cannot restore rejected support. No change to returned numbers.

## 4. Tests

- Extend X216 tests/unit/test_policy_map_label.py:373–475. On the seeded 1,400-row primary law rebuild OracleShiftDensity from bin_edges(A,K) **for each fit**. Fix natural and +0.5 cap 3. Assert actual edges equal each oracle, diagnostic core and final counts separately (observed 3→5, 20→20, 320→320). Pin both mean and difference results separately and together, including natural. At 20 also use the property law and oracle Q and include +0.25, reversed reference, renamed policies and a misleading capped name. Only the measured contrast survives. Keep X216's near-shift, mixed-map and active-reference tests, including a simultaneous grid and map failure.
- Cover 19,21,319,321 via small classification witnesses, rule→20 and rule→other with matched oracle edges, an intact refined core, tied quantiles collapsing an eligible core, a synthetic final count equal to a measured value with wrong core, missing and inconsistent diagnostics and replay with a different declaration. Alternate same-key fits 320/3/20/320 and reverse, without flushing cache. Check reason multiplicity, evidence, limits, row, to_frame, repeats and retarget. Disable only the grid check in a control and require identical ψ, IC, SE, endpoints and inference, with support flipping on rejected cases. This catches missing guards without relying on sampling noise.
- Hold shift and cap fixed for learned in-sample 20 and 320 (experimental, nearest T21 with learner family), stacked learned 40 (supported on its own row), 20 and rule (experimental), for mean and contrast. Keep T22 and tuned negatives. Update tests/studies/support_cases.py:737 (5), tests/unit/test_point_density_learner_support.py:44,72 and X216 test_point_tuned_cap_support.py:52–65 (unset) to use 320 on the T21 positive and matched controls. Keep the coarse negative separately. Use a real oracle for expensive positive fits. Preserve the single tuned_cap key difference. List shared fixture changes in PR and have implementation review verify necessity and no weakening. Run those targeted modules, test_support_rows.py, relevant density/grid, retarget and method-evidence checks.

## 5. Studies

Zero CPU-hours. No declaration, run, rerun, comparator change, new gates or red-cell acceptance. The diagnostic count and support text leave study arrays, inputs and verdicts unaffected. No recorded-before entry. Pin constants, target and configuration against both declarations and verify committed verdicts. No new sizing or power calculation applies.

## 6. Plots and assessment

No new estimator, engine, fitted method, option, result class, family, estimand or support-key value. All public plots, refutation, validation and sensitivity operations keep their capabilities, since inputs and inference are unchanged. Consumers of support inherit corrected labels. No KINDS, plot matrix or exemption edits.

## 7. Documentation

Update docs/technical-reference/index.md, point-treatment-tmle.md (X216:3077), nuisance-learners.md (around :713) and method-evidence/continuous-modified-treatment-policies.md (limits, outside generated tables). Give the matrix, default and tie behavior, property assumptions, measured sample sizes, unchanged learned distinction and analyst validation link. Check X216's learned page for cross-references. No X218 entry in docs/roadmap.md to remove. Follow documentation and docstring rules, docs impact, prose, Ruff, mypy and docs build.

## 8. Sequence

Review plan, integrate after reviewed X216 in dependency order, add failing witnesses, propagate grid provenance, implement estimate-specific support, update fixtures and docs, run targeted checks and fresh implementation review. Fix findings, push reviewed work and merge only on green CI under project rules. No study dependency.

## 9. Open questions

None. Use realized intact core and target-specific evidence, preserving X216 policy restrictions.
