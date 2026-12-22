# X220 Match restricted mean support to the requested horizon
Rev 2, 2026-12-22

## 0. Sources read

[Scope](scope.md), EFA-037. All library paths below refer to 67e12827d41791b5915a0c46cbd1428bb75a2343, with source paths relative to src/cleverly. This corrects an empirical claim. The evidence is the registered experiments themselves. The only derivation needed is finite linearity.

- tests/studies/point_survival_properties.py:79–82,125–135,185–188,301–304,406,525–526 defines the 9,600-draw survival calibration, the signed target and its actual read. docs/technical-reference/method-evidence/point-treatment-survival.md:212–217 interprets the result.
- tests/studies/full_refit_bootstrap_properties.py:64–66,172–184,318–325 and tests/unit/test_full_refit_bootstrap_cell_design.py:26–36,227–235 identify the four-decision targets and the distinct percentile experiment. docs/technical-reference/method-evidence/full-refit-bootstrap-and-derived-contrasts.md:35–38,84–105 reports their verdicts.
- docs/technical-reference/longitudinal-tmle.md:2345–2365 states the grid convention and current claims. docs/development/contributing.md:90, testing-strategy.md:114, method-benchmarking.md:626 and docs/architecture-invariants.md §Longitudinal guide validation. Apply guide/science.md §§Natural extensions and The linear-remainder check and guide/studies.md §Sizing.

## 1. Scope and decision

Keep every valid estimate and its inference. Narrow the support label of binned one-event restricted means. Require the existing fit and input checks AND a matching calibration of the requested statistic. The table gives the maximum supported scope, all at unit-grid restriction 5.

| Existing row | Wald level | Wald difference | Percentile |
| --- | --- | --- | --- |
| G14.survival, held binary baseline, five visits | none | arm 1 minus arm 0, rmst_5 | none |
| G11.nodes4, four binary decisions | always 1, rmst_survival | always 1 minus never, rmst_contrast_survival | always 1 level only, boot_rmst_survival |
| G12.nodes4, four binary decisions with cross-fitting | always 1, rmst_crossfit | always 1 minus never, rmst_contrast_crossfit | none |

Allow the reverse difference by exact negation and one-event RMTL by reflection. Use the fitted binary arm codes, independent of regimen names. Never alone lacks level evidence. Switched paths, identical policies under two names, a different horizon (including 6 on G14), or other spacings cannot inherit a cell. Keep existing input restrictions even for equivalent arithmetic. No inference extension to competing events, continuous-time fits or other engines. No changes to risk, band, ratio or generic contrast licensing.

Refuse only the unsupported claim. For an otherwise licensed kind with no match use “Row G14.survival has no calibration for this restricted mean difference at visit 4. It measured the difference between the two static arms at visit 5 on the unit grid.” Substitute actual row, request, interval type and measured scope from the table, including the arm for a level. Keep existing more fundamental reasons, including “Row G14.survival licenses no restricted mean for this estimate.” No new exception or withholding status.

## 2. Theory

Under the fitted survival model's consistency, sequential exchangeability for treatment and censoring and positivity, the existing g-formula identifies each intervention risk F_d(k). With g_m = tau and w_k = g_(k+1) − g_k, RMST is tau − sum over k < m of w_k F_d(k). Subtract the reference functional for a difference. Apply exactly the same signed weights to the joint risk influence curves and remainders, dropping constants. The existing iterated-mean product errors remain products. No regression on an estimated index or new linear remainder arises. H1/H2 restrictions do not enter. Existing rate and inference conditions stand.

For arm 1 minus 0, visit 4 uses (−1,−1,−1,0,0) on risk differences and visit 5 uses (−1,−1,−1,−1,0). Removing the fourth term changes bias and covariance. Even perfect calibration of one sum need not calibrate another. A shared bias cancels between arms, so the difference cannot certify a level. Reversing the difference reflects both truth and interval. Single-event time lost equals tau minus survival time, so the same reflection preserves coverage and SE ratio, including equal-tailed percentile limits with endpoints exchanged. This argument does not license cause-specific time lost with competing events.

## 3. Implementation

1. Keep SupportKey and the fit classifier unchanged. In _support_rows.py:5060–5061,5515–5570 place an immutable restricted-mean calibration table beside the three row declarations, indexed by row id, interval and level/difference, with cell, horizon, unit grid and static arm pattern. Check membership against the live row's evidence and cells. Include boot_rmst_survival in G11.nodes4's cells for the percentile match (currently absent there, independently pinned at inference/results.py:1680). Pin table completeness against the declarations. Keep the existing kinds as prerequisites. A missing entry cannot pass.
2. In longitudinal/estimator.py:1235–1240,1287–1344,3039–3048,3195–3267 derive one private request from RestrictedKey, normalized node, grid, spacings and actual plans in config.regimens (regimen.py:205–250, data.py:573,652). Match static Regimen values to per-node treatment_levels, accounting for a held baseline. No parsing display names, calling dynamic rules, comparing observed assignments or inferring tau from n_times, reported horizons or the last risk. Fail closed for unknown plans. Distinguish the unit-grid one-past-last rule on four nodes from the same visit inside five. Check the full unit grid and intervening weights. Leave _restricted_weights and all arithmetic alone.
3. Use a shared private finisher on the ParameterEstimate after ordinary combination (_support.py:345–378, inference/results.py:900), including bootstrap attachment (inference/results.py:1845–1885, longitudinal/estimator.py:3268–3312). Only downgrade supported records. Use the existing experimental convention with no licensing row or evidence, retaining limits and applicable conditions. Check bootstrap.support independently after its derived-kind, finite-draw, confidence and refit checks. Never give a percentile contrast the Wald license. Preserve numerical results, diagnostic flags, inference, components and parent supports. Avoid any change to generic linear_functional or combine_support callers.
4. Route both computed and stored construction through that same request and finisher (3214–3226,10421–10453). A stored lookup or name override reads the already qualified record. Cover single-draw rebuilding at 1378–1398 and 10458–10480 using restricted_index and the saved weights, including repeated fits. Keep unclassified rebuilds unclassified. At 14299–14322,14345–14367 replay ultimately takes fitted support by parameter name, so the fitted record must already be correct. At 14336–14341 a mixed set of rows including None can suppress the bound check. Resolve the replay bound condition per fitted row for mixed results, retaining the homogeneous behavior and existing replay_support operation. Never let an experimental stored mean strip a risk's truncation condition or an off-bound replay promote a mean.

## 4. Tests and falsifiers

Extend tests/unit/test_restricted_mean_estimand.py:575–703 using its G14 fixtures. Run the visit-4 regression first against base. Require the intended reason so a broken parent cannot make a negative test pass.

- Use the unweighted five-visit survival_t5 setup from tests/studies/point_survival_properties.py:268-294 with simultaneous=True. Before any restricted mean reads, require a populated all_reported band and G14.survival support for both the risks and the band. Snapshot the risk and band records, including family membership and support. On this fit request 5, 4, 5 again and 6. Only 5 supports the difference. Check single arms at 4 and 5, both directions, renamed outputs and renamed plans, RMST and reflected RMTL. Compare the snapshot with the records after the reads and with those from an otherwise identical fit using the same data and seed and storing restricted_horizons=(4,5). Require unchanged records in both comparisons. Preserve the separate ratio negative. Mutating the matcher to use design length must fail.
- Independently add arm-specific risks and curves for visits 1–3 and 1–4. Check psi, influence curve, its SE and symmetric limits. Require nonzero fourth risk difference and nonzero curve increment, using a deterministic perturbed input if needed. The signed increment must reverse with versus. Retain exact-law, unequal-grid, cause and sign controls. A grid with node 5 and different spacings or tau 5 at another node fails matching even with an otherwise eligible row.
- Repeat on RegimeContrast with restricted_horizons=(4,5) and RegimeMean, direct stored reads, renamed access and engine storage, checking filtered study reports, individual support records and serialization round trip. Compare stored and computed numbers on the same fit. Exercise repeat rebuilding and bound replay at fitted and unmeasured settings, with mixed supported risks and experimental means. Verify the truncation reason survives on eligible siblings. Preserve tests at 382–403 and 975–977.
- Extend the two four-node fixtures at 645–658 with visit 4 negatives, visit 5 positives, never level negative, reverse positive and switched-plan and duplicate-assignment negatives. Pin each cell to its study declaration and actual target. Mutate away the kind, cell and horizon independently. Keep existing unrelated reasons exact. Test the percentile branch with compact controlled parent summaries meeting the 200-draw, 95% settings and a failed-parent control. Only G11's measured level and reflection can pass. Check stored and computed paths and verify that the supported Wald contrast still has experimental bootstrap support.
- Run targeted pytest on that module, test_contrast_conveniences.py, test_longitudinal_repeats.py, test_support_rows.py, test_bootstrap_percentile_support.py, test_full_refit_bootstrap_cell_design.py and test_point_survival_method_study.py under tests/unit. Include affected replay and support registry checks. Explain any required shared pin edit in review and PR, with a negative control and no threshold changes.

## 5. Studies

Zero new studies, zero reruns, 0 CPU-hours. The measured targets, data, estimates and verdicts are unchanged. Recheck committed verdicts and declaration pins. There is no new law, ladder, replication, comparator, power calculation or red-cell decision. Any broader claim requires its own matching calibration and reviewed design before enabling it. Mathematical computability alone supplies no such evidence.

## 6. Plots and assessment

No new result class, fitted method, engine, family, estimand, option, support-key value, KINDS entry, matrix case or exemption. All public plots, refutations, validation and sensitivity operations keep their availability and inputs. Readers of support display the corrected record. Verify existing restricted curve, band and assessment tests in test_restricted_mean_estimand.py:975–1098 and replay as above.

## 7. Documentation

Clarify the paired visit-4 and visit-5 example in docs/user-guide/survival.md:144–161. Update docs/technical-reference/longitudinal-tmle.md:2351–2365,2399, evidence.md:674 and method-evidence/{point-treatment-survival.md:212–217,full-refit-bootstrap-and-derived-contrasts.md:100–106} under that reference directory. In docs/technical-reference/index.md:56 specify that rmst_5 measured the Wald restricted mean difference between static binary arms (1 minus 0) at visit 5 on the unit grid. Distinguish design, horizon, plans, reflection and interval type. Preserve measured tables. Update estimator.py:3137 and 11895–11902 docstrings. Check docs impact for other affected claims and follow both .claude/rules files. X220 lives in scope.md, with no docs/roadmap.md entry to remove.

## 8. Order and dependencies

No prerequisite row. Land and independently review this plan, then write the failing witnesses, implement the evidence match and replay safeguards, update claims and verify. Run Ruff, mypy, prose, docs impact and warning-free docs build per contributing. Leave the full suite to CI and use full-ci for study-facing library changes. Review implementation and shared tests before opening a merge-ready PR. Close the audit row after green checks and merge.

## 9. Open questions

None requiring a decision. Retain only exact transformations of measured targets and require new evidence for every other extension.
