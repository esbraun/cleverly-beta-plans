# X433 independent binary PAR and PAF

## Open questions and deviations

- **Review the tilted empty PAF gate before Google assignment.** Its smoke rate was 302/323. At that rate the probability of failing at 4,800 is 17.82%. The first multiple of 100 above 4,800 with risk below 2% is 8,300 (1.93%). That is a sensitivity calculation from a small sample. At the design rate .95 the risk is 0.000027%. I left every cell at 4,800 and the line at .92. No other gate exceeded 2% at its smoke rate or its design alternative.
- **Seed exception.** I ran the existing test_missingness_tilt_targeted.py before tracing its fixture. Lines 667 and 772 request missingness_tilt_inference in_sample, n=1,000, replicate 0. This used a registered key in a unit test contrary to the instruction. I excluded those cases from the second pass. No X433 registered draw, study run, registration or push.
- The first shell exited during the documentation check. Its shared memory did not persist. I reconstructed both pinned checkouts and the edits, repeated the same smoke stream and retained the second shell. Step 5 matched the original patch digest. The two smoke runs are the same 2,800 inputs, never 5,600 independent fits.
- The Google study and independent reviews remain pending. Use runner-brief-x433.md. No coverage claim follows from the smoke. Small8 is reporting only.
- BASE already joins X399 tilted movements, X426 squared reach and X428 grouped attribution. No subsequent merge at the requested revision. The plan's tilted upper limit is for the split. Public leverage changes it from .00469047 to .00469626. Both are tested.

## Change and integration

- src/cleverly/inference/_hidden.py:859,895,987,1007,1021 selects grouped noise first or one coefficient per row. It retains row credit, the positive mask, whole ties, nonempty reaches, tilt floor and PAF denominator guard. Only empty endpoints consider the additional finite squared reach. PAR remains defined at zero moved natural risk.
- src/cleverly/inference/results.py:1137 passes the component and explicit link, preserving the singleton stamp. inference/influence.py:2415,2443 collects complete fold pairs in solve order and drops a partial independent PAR payload.
- src/cleverly/estimators/tmle.py:13553 checks both weighted means and reuses the local curves. sensitivity/_tilt_targeting.py:817,962 uses the aligned solves and restores the original contrast at actual zero shift. No extra solve or saved closure. No change to AdaptiveIPTW, generic contrasts, labels, warning rules or thresholds.
- X385 and X413 share _with_arm_components and its caller TMLE._estimates_for. Reconcile constant eligibility and split caution propagation before augmentation. X413 also touches _average_over_folds. X414 inherits the joined code. Its own changes after 08388378b touch none of these five modules. Based on X428 overlap records and local commit metadata, without fetching branch blobs. Preserve ParameterEstimate._apply_bound, median_estimates, transform_estimate and net mixture credit at integration.
- Verify thin_data/poor_overlap before widening, and inherited few_events and limits_bind, once X413 is present. Cautions are unavailable on BASE. No fit was counted as silent on missing information.
- tests/studies/x433.py:45,86,165,177,239,274,291 and x433.md:1 specify draws, cell instrumentation, decisions, integrity, shards and merge. Tests check both sides of every gate and damaged blocks. tests/tiers.py:141 assigns the design tests to once. tests/docs_map.py:352 routes the study to inference. Existing 1,500-second CI unit cap stands.
- docs/technical-reference/inference.md:236, policy-ratio-interval.md:57 and evidence.md:92 explain conditional noise and historical claims. Nine method pages and tests/canonical/recorded-before.md:63 retain the earlier readings. See also point-treatment-tmle.md:158 and user-guide/sensitivity.md:443. Release bullet in evidence/build/release.md awaits a merged pull request link.

## Checks

- tests/unit/test_independent_attributable.py:20,61,78 and test_tilted_attributable.py:137 gave six red cases before production edits. Upper PAR .00374271 to .00766348, lower PAF −.649964 to −.797706, tilted split PAR −.00007382 to .00469047. The other three failed on missing iid. All green after wiring.
- Mutations used separate in-memory copies and restored every original. All 22 failed numerically and all restored checks passed. See mutate.py and mutations.txt.
- test_noisy_inputs with noise on caught reversed J, G for K, initial F, initial D separately, swapped curves, omitted covariance and each PAF slope sign.
- test_signed_empty caught the PAR sign and fold divisor. test_trailing_mask caught the PAF divisor. test_spacing caught acceptance at eight spacings. test_zero_mass_follower caught counting a zero weight.
- Tilted enumeration caught endpoint-mask inversion, skipping agreement and swapped response probabilities. Witnesses caught disabled noise and missing local divisors in both fit and tilt. Weighted atoms caught reversal of Y−Q, Q−h and R−P. Joint and separate nuisance perturbations check the nonlinear remainder.
- Nonfinite extra, full credit, one-cut blocks, cancellation, unequal folds, weighted strata, three arms, reversal, 37-fold scaling, negative slope, inversion, covariance, bands, saved reload, bootstrap, retarget and repeated tilt are exercised. check_interval retains its refusals. Constant outcome and missing fold evaluation retained their exits.
- Shared test_policy_ratio_interval.py and test_tilted_attributable.py retain the original numerical limits with the new allowance disabled and add widened limits and independent sums of squares. test_x424_design.py adds a separate ledger pin. No tolerance was relaxed.
- freeze.py and compare.py checked 80 estimates from 20 fits. All point hex values, curve hashes, statuses, labels and warning categories matched. 65 interval pairs identical, 15 wider. protected.py matched seven further fixtures including JK1, grouped and delayed stamps, AdaptiveIPTW and three comparison laws, including export and warning hashes where available. These checks are finite fixtures.

## Unregistered smoke and recorded evidence

400 fits per cell using stream 433970124. Numerators count inclusive hits. These are exploratory. Neither the lower limits at smoke size nor the following widths are registration criteria.

| Cell | PAR overall | PAR empty | PAF overall | PAF empty | Empty median width PAR / PAF |
| --- | --- | --- | --- | --- | --- |
| 0 extrap stacked |399/400|144/144|398/400|144/144|.5035 / 2.750|
| 1 extrap in sample |397/400|133/133|397/400|133/133|.5015 / 2.681|
| 2 small12 tilted |381/400|305/323|378/400|302/323|.02728 / .5152|
| 3 small12 in sample |388/400|293/303|386/400|291/303|.02797 / .4891|
| 4 omit noise |397/400|152/152|382/400|137/152|.5049 / 2.288|
| 5 omit noise |348/400|265/313|360/400|277/313|.02061 / .4120|
| 6 small8 report |382/400|329/343|382/400|328/343|.02356 / .4322|

- Gates use both columns per target for cells 0–3, only empty PAF in 4 and empty PAR in 5. power.txt integrates the random empty denominator for every gate. The design union bound is .967839. No inference of true coverage from one smoke rate.
- 267/400 fits in cell 1 had no noise call for each target. Cell checks accepted inactivity and rejected 70 planted faults across paired input, calls, moves, noise and omission counters. See smoke-summary.csv for tails and widths of all groups. No idle-fit assertion. At 554.305 CPU seconds, forecast 1.85 CPU hours.
- Candidate registered summary counts PAR/PAF from anchors.txt are TMLE 2/1, CV 2/1, five-fold 2/1, repeats 2/1, MAR 7/6, tilt 3/0, OAT parametric extensions 1/1, DR OAT 1/1 and adaptive pairing 6/6. Only paired binary independent solves can move. Exclude continuous, grouped, adaptive IPTW and unpaired one-step. No evidence of reversed production verdicts. Exact movement counts unavailable in the lean checkout.
- The policy ratio record has 12/11 historical readings. X424 cell 6 empty was 1333/1480. Wider intervals preserve the five production floors. Its initial control no longer reliably discriminates. No reruns, no X399 results on BASE.

## Commands and checks

- Both sparse clones used git clone --filter=blob:none --no-checkout. Verified library 5e7669c0a and plans 30631aac9. Imports resolved to the respective worktrees. uv sync --project tmle --python 3.13 --locked --extra dev --no-install-project installed 116 packages. No project install.
- Reproduction scripts, outputs and test lists are under evidence/build. verify.sh checks anchors, mutations, fit snapshots and power. smoke.sh uses two disjoint halves. checks.sh names the static, lint, type and selected test commands. Only the failed cases were rerun on the comparison tree.
- python -m tests.docs_impact --base BASE --worktree --body-file impact.md ended PASS. Prose checked on the affected pages. The locked dev environment lacks myst_nb. Offline Sphinx stopped there. Nox would install the project and docs dependencies outside the allowed sync.
- Search over unit and end-to-end files found 658 candidates including broad TMLE paths. Selected 31 nearest plus 12 adjacent files. See selected.txt, additional.txt and the remaining names in others.txt and near.txt excluding additional.txt. The static tier also covers source reviews. CI itself was not run.
- Ruff check passed. Ruff format --check reported 3,240 files already formatted. The scope was src, scripts, unit tests, studies, tiers and docs map, plus docs for formatting. Mypy passed 418 source files after renaming a local surface variable that collided with an arm code.
- CLEVERLY_TEST_TIER=static pytest -q tests/unit --tb=short ended 12,454 passed, 1 skipped, 2 failed. Both red-cell ledger cases failed identically on BASE without continuous_time_longitudinal/longitudinal-rows.csv.gz.
- pytest -q --tb=short --disable-warnings (group1) ended 1 failed, 1226 passed, 212 warnings in 248.88s (0:04:08).
- pytest -q --tb=short --disable-warnings (group2) ended 1 failed, 760 passed, 22 deselected, 176 warnings in 246.56s (0:04:06).
- pytest -q --tb=short --disable-warnings (extra) ended 504 passed, 159 warnings in 665.64s (0:11:05).
- The X424 committed-results test and the policy ratio committed-verdicts test lack their respective rows.parquet files. Both failed the same way on BASE. The 22 deselections in the second batch exclude tipping and report fixtures after tracing the registered seed. Exact failing node names and last lines are in results.txt.
- The applied patch covers 29 library files. A clean application check against BASE passed. No branch merge or published release check was performed.
- The additional 504 checks passed, including AdaptiveIPTW. The last 67 also ran separately while the slow case completed. They count once. Total across the three route batches was 2,490 passes and two missing artifacts. No failure unique to the build remained.
- The final variable rename was checked with mypy, Ruff and an exact replay of the mutation and snapshot outputs. The docs impact check used the repository helper, which internally lists repository-wide diff metadata. No study row archive was fetched.
