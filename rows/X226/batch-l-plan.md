# Batch L • evidence pages • 2026-12-28

Stage 1 at library `59921343ebc` (codex/batch-l = origin/main). X258 and X259 moved to X364
for support-registry edits. None of these six requires one. Leave support rows, dispositions,
point targets, APIs, estimators, inference, thresholds, verdicts and refusals alone. No simulations,
refits or artifact edits. No false result string found in the affected manifest configurations.
For any descriptive correction keep the original manifest and link the field and reason in
`tests/canonical/provenance-revisions.md#descriptive-manifest-text`.

**Shared build and checks.** Below, page stems mean `docs/technical-reference/method-evidence/*.md`.
Each folder is under `tests/canonical/`. In every listed pair the summary CSVs are here and
**the row files are absent**. Restore each whole folder before building. Both replicate
Parquets are missing, plus `interval-audit.parquet` for stratified foldwise and `r_folds.csv.gz`
for sequences. Use `document.fill(record)` only for these pages after `checkout.refuse_partial`
clears. The CLI also writes the ledger and navigation. Require a clean second render.

I compared published accuracy, agreement and property blocks with `document.GENERATED` via
`claims.load` and `_same_printed_table` for all 25 DR-TMLE/C-TMLE filenames and both case-control
pages. All applicable blocks agree. The discrepancies are outside them. I checked summaries
against `performance-tests.csv` (implementation, scenario, estimand), `properties.csv` (property,
cell, role), `equivalence.csv` (scenario, estimand) and `manifest.json` margins. Searches included
study declarations, src docstrings, tests, grid, ledger, guides and notebook sources and outputs
(including cross-fitting, collaborative-tmle, randomized-pilot and sampling-weights). No notebook
quote needs editing. Keep release history and independent support text separate.

For X236, X260, X241 and X261 add small per-study result blocks to `tests/studies/evidence/document.py`
(new `_result_blocks` called beside the table loop in `fill`, reuse `_replace_block`, `render`
and keyed `citation`). Put labels beside the relevant cell descriptions in `descriptions.py`.
Use a separate block per affected heading. Replace duplicate prose with links where possible.
In `tests/unit/test_method_evidence.py` add independent keyed comparisons of the published
blocks and measured rows with the CSVs, using `_published_block` and `_same_printed_table`.
Require unique keys, exact counts, roles and statuses, last-place tolerance for rounding.
Missing blocks or the old readings below must fail. Mutate an endpoint and a count in memory
and shuffle rows. Check interpretation after regeneration. Keep clear of K's accuracy/agreement
functions, calibration captions, measured-row loop and appended tests. Run targeted evidence,
link and API tests and `tests.prose --path` on changed pages.

## X226 • confirmed

`continuous-time-survival.md` lines 372–376 names generic contrasts under `cleverly.inference`.
A fresh import finds neither there. Both are callable in `cleverly.inference.results`.
`docs/api/object-index.rst` indexes `cleverly.survival.ContinuousSurvivalResult` only of these
objects. Document its contrast, ratio, rmtl and rmst methods and the lower-level helpers'
actual path. Generic switched estimates lack the matrix and still refuse. Keep the
influence-curve alternative. In `test_documentation_api.py` resolve the section's qualified
references in a fresh interpreter (today the first raises AttributeError), check result members
via the indexed class and retain the passing two-helper refusal test in
`test_continuous_survival_variance.py`. No new exports, index entries or generated pages.

## X236 • confirmed, shared renderer with X260

`dr-tmle-one-inconsistent-nuisance` ← `drtmle_one_wrong`. Generate Result from
`one_wrong_inference`, separately from primary accuracy. The old cross-fit ratio 1.1908
fails the keyed check. Current ATE readings follow.

| cell stem | SE ratio | conservative 99% limits | coverage |
| --- | --- | --- | --- |
| q_wrong_g_known | 1.0096 | valid | 0.9505 |
| q_wrong_g_glm | 1.1623 | 1.1297–1.1952 | 0.9752 |
| q_wrong_g_glm_cf | 1.1822 | 1.1457–1.2217 | 0.9813 |

At n = 1000/4000/16000 the first-order ATE coverage is .936/.917/.843 for q_wrong_g_slow
and .826/.788/.686 for q_slow_g_wrong. MAR arm controls read .922/.926. Render biases,
growth endpoints and nonconvergence from the same keys (mirror 130/106/63, cross-fit
5/3000 versus in-sample GLM 4/4000). Projected ratios .9941 and 1.0155. Distinguish
the nine positive and ten control passes from 13 ungated diagnostics, especially MAR ATE
versus arms. Replace repeated registered figures in `dr-tmle/theorem.md` lines 145, 542–546
and 702 with links to Result. Preserve the separate probes and theoretical conclusions.

## X260 • confirmed with two qualifications and additional pages

Use X236's checks for every current reading below. Require correct implementation, failed
criterion, interval side and verdict. A test comparing the randomized ATE status fails today.
Compute gaps before rounding. Retain the recorded-before notices.

| page ← folder | reproduction and change |
| --- | --- |
| canonical-dr-tmle ← drtmle | Contraction treatment_correct_n1500 covers 736/800, .9200, lower .8921 below .90. Label the 732/800 example in `tests/studies/drtmle_properties.py` as the earlier budget comparison (`0c35a1c54b5`, same CSV). |
| multi-arm-dr-tmle ← multi_arm_drtmle | Four misses. Keep treatment_correct bias miss (.00718 vs .00676). Calibration lower .9281 vs .93, outcome_correct_n4000 and n_500 coverage lowers .8988 and .8965 vs .90. Gaps .0019/.0012/.0035 all exceed .0001. |
| stratified-dr-tmle ← drtmle_stratified | Already corrected the V=2 treated mean (Python .9400 passes, R .8925 fails) and empirical efficiency upper 1.1237 vs 1.10. Separate six failures (one truth, four pooled treatment_correct bias, one calibration) from the seventh nonpass, paired V=2 ATE underpowered (.0618 vs .05, resolution .0725). |
| randomized-multi-arm-missing-outcome-dr-tmle ← drtmle_mar_multi_arm | All 22 properties pass. Low vs high ATE calibration .9334–1.0043 on 2400, band coverage .9392 (.9255–.9511). Remove stale red diagnosis or tie it and .9367 band coverage to `1fcb07ee059` properties. |
| selector-based-multi-arm-c-tmle ← multi_arm_ctmle_selector | Four own failures. Calibration misses both lower bounds (.9119/.8987 vs .92/.93), three selector_necessity paths fail. empty_control passes individually but fails jointly. n_500 lower .9118 and sharp_null rejection .0575 (upper .0943) pass on 400 each. Keep plug-in restrictions and two fold diagnostics. |
| dr-tmle-foldwise ← drtmle_foldwise | Primary minimum .9445, pooled leak coverage .9200, spline SE ratio .9774. Keep paired subset and first spline run separate. Share page with X261. |
| dr-tmle-foldwise-n1500 ← drtmle_foldwise_n1500 | Minimum .9550, outcome/treatment correct coverage .9505/.9471. |
| multi-arm-dr-tmle-foldwise ← multi_arm_drtmle_foldwise | Primary SE interval extrema .9355–1.1053, outcome_correct coverage .9487. |
| stratified-dr-tmle-foldwise ← stratified_drtmle_foldwise | Result opens with nine. All ten primaries and 32 ladder rows pass. |
| c-tmle-candidate-sequences ← ctmle_sequences | Python binary_lasso .9250, lower .8978 still fails. Attribute .92375 to `tests/diagnostics/x16_lasso_coverage/reading.csv`, separate from R and current accuracy. |
| outcome-adaptive-point-treatment-c-tmle ← ctmle3_oat | Introduction calls both generated_design cells red. Estimated and oracle pass, 14/14. Keep F19. |
| outcome-adaptive-per-arm-c-tmle-parametric ← ctmle_oat_per_arm_parametric | Result says every law calibrates. 40/41 pass, kappa_cubic__ey0__corrected upper 1.0862 exceeds 1.07. Preserve X313-held-factor exception. |

Keep RM18 fresh draws distinct (`tests/diagnostics/rm18_boundary/bd-1-reading.csv` and
`bd-2-reading.csv`). The derivative page already separates earlier MOVER from X151 Python
binary_declared_pair 743/800, SE ratio .9365 (`ctmle_derivative/performance-tests.csv`).
Leave that page and the remaining matching studies alone. D10 and registry limits stay outside L.

## X241 • partly repaired, paired review with X242

`case-control-known-prevalence` ← `case_control_known_prevalence` and
`case-control-known-prevalence-small` ← `case_control_known_prevalence_small`.
Both READMEs, evidence.md, inference.md and point-treatment-tmle.md reflect the 0.2.12 rerun.
The opening docstring in `tests/studies/case_control_known_prevalence.py` still claims all pass.
Link to current results there, keeping the pre-run rule. Identify previous matched failures
by run (large properties `ee6d8a45256`, small performance `fb828d6ec16`).

Both primary sets pass 12/12. Large coverage .9367–.9675 and ratio .9803–1.0875,
small .9500–.9808 and 1.0083–1.0878 (maximum absolute standardized bias .1490).
Large scored 49/52 = 40 controls plus 9/12 positives, excluding eight diagnostics.
Design I positives span .9961–1.0647 for ratio and .9486–.9614 for coverage.
Design II spans 1.0130–1.0264 and .9531–.9597. Only Design I ey0 J=1,3 and log RR J=1
miss by upper 99% endpoints 1.0975, 1.0837, 1.0760 above 1.07. Keep X315 and its separate
`tests/diagnostics/x315_calibrated_variance/reading.csv`. Small remains reporting-only.

Generate counts and ranges across whole groups. Test all extrema including ties, control
subgroups and passing rows. Change a passing row to a new extreme in memory, which today's
fixed-key summary misses. Keep the original decision and support exceptions.

## X242 • already repaired, close

`35779d53109` fixed the large introduction. Compare van der Laan (2008) Definition 1 as
given in point-treatment-tmle.md with `estimators/two_phase.py:CaseControlRecord.weights`.
Independent sampling gives each case q0/n1 and control (1−q0)/n0. With J controls per case,
multiply by n1 to get q0 and (1−q0)/J, total 1 per case-equivalent group. For matched sets,
q(m) is stratum prevalence and q0 population prevalence. A case gets q0, each control
q0(1−q(m))/(J q(m)), total q0/q(m). Cancel q0 globally, then multiply all weights by
n/sum(weights), preserving relative set masses.

Direct calls at q0=.10 returned [.2,1.8] and [.4,1.2,1.2,1.2], case shares .10.
One matched set at q(m)=.20 gave [.6,1.2,1.2], share .20. Both TestWeights checks passed.
Keep the additional weights refusal. No change, failing regression or regeneration needed.

## X261 • confirmed

`dr-tmle-foldwise` ← `drtmle_foldwise` (absent as above). Limitations line 273 and
`tests/studies/drtmle_foldwise_properties.py` module documentation lines 69–73 attribute
the pilot to D03. Commit `05417fd71d` replaced that note. I read both live POINT_ROWS
limits and ran TestDefaultStratifiedDRTMLE. D03 covers pooled reduction and references the
later ladder. D13 covers registered foldwise evidence including `stratified-drtmle-foldwise`.
Neither supplies the pilot.

Link the generated limitation and module note to `STRATIFIED_TC_PILOT` (pilot_b.csv,
200 paired draws, STRATIFIED_N = 2000). Marginal and V=1 (foldwise, pooled) biases
are (.2905, .5823) and (.3035, .4242) SD. Render the first components as +.29 and +.30.
Test the published source link and values against the mapping in
`test_drtmle_foldwise_study_design.py` (today the link is missing), review the comment
against both returned notes and keep the existing pilot exclusion and routing tests.
Leave the .12 sizing gate, .25 margin and registered scenarios unchanged.
