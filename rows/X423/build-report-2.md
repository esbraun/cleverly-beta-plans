# X423 second repair

## Open questions and limits

No unresolved decision on the four repairs. The optional trim withholds inference. Its shift uses the matching untrimmed fit's standard error. No threshold, gate, floor, label, penalty, law or registered seed changed.

The review reports 12,509 static passes. This lean checkout produced 12,414, up two from the earlier lean build. The review does not supply a collection list to reconcile the difference. I leave that count unverified. See counts.sh for the two missing-file comparisons.

I lost access to the original shell when I interrupted a wait during verification. The replacement shell had separate temporary storage. I restored both pinned checkouts, reproduced the step 0 through 7 patch hashes, and regenerated evidence. Early progress times are approximate. The original shell and its scratch files are inaccessible.

## BASE audit before editing

Library 92f70dc40, plans b817617b4. X423 (4776791c0, 8df65f38c, 92f70dc40) already includes positive-row stopping, the battery and the fold threshold conversion. X421 supplied positive_rows and shifted targeting, X422 concerns adaptive IPTW. Neither edited the two direction calls. X372 and X374 supplied the coefficient and bounded-walk checks. X432 at 54e84aa8 is outside BASE. Its longitudinal edits concern classifier ranges. The quantile itself lives in ratio_trim.py.

BASE lines below are relative to src/cleverly. See evidence/build-2/routes.py and pairs-base.txt. Each matched comparison appends a quarter sample with zero weight. The point, working-model and effect fits hold five folds fixed, adding 50 and 10 rows to two folds. The panel has 300 subjects. Hazard uses a two-visit finite law. Sizes are maximum absolute point shifts divided by the original SE across both rules unless specified. These examples exercise the stopping paths. They cannot exclude effects on other data, especially at a numerical boundary.

| BASE site | Decision and matched fit |
| --- | --- |
| data/validate.py:632, fluctuation/_score.py:160,177,659,695, iterative.py:911-919 | Full count normalizes weights and divides score and scale. Positive share converts the fold statistic and threshold. Point moved under 3e-15 SE, pooled strata under 3e-15. The fallback arm mean at _score.py:773 is bypassed with zeros. |
| fluctuation/_basis.py:97,181-204,243-263, one_step.py:464, iterative.py:1450 | Information and Gram divisors include excluded rows. The score and rule already convert units. Joint and bounded walks moved 0.0112 SE on scaled_var and 0.0437 on sample_size, 0.0109 capped at two steps. Effect modification moved 0.0188 SE. |
| fluctuation/one_step.py:319-325, iterative.py:1321-1328,1435,1470,1565,1753,1766-1798 | Norm descent, line search, cycle detection, zero design and Newton tolerance. Zero rows can enter array comparisons, weighted loss and gradient suppress them. Ordinary point and sequential comparisons stayed within 3e-15 SE. No cycle or zero design in these fits. |
| fluctuation/iterative.py:1101,1501,1607, one_step.py:523-568 | Pinned shares and separation name a failure. Non-mean masks can include zeros. No pinned or separated exit observed on the capped joint walks. |
| effect_modification.py:78-86,726, estimators/targeting.py:956-957,1061,1082,1115 | Weight mean, column moments and QR normalize the basis. Zero rows cancel in the moments, but dimensions can enter numerical rank tolerance. The intercept check can read all values. Alternation takes its maximum only on positive rows. The difference example moved under 8e-16 SE after correcting direction. |
| estimators/tmle.py:9934,9990,12245,12946,13973-14013 | Overlap shares are diagnostics. Stratum weight means normalize within strata. Repeat means average estimates and score offsets across splits. The pooled strata comparison moved under 3e-15 SE. Both repeat retargets reproduced their own points. |
| estimators/ctmle.py:4093,6292-6319, fluctuation/_score.py:160,177 | Candidate risk averaging and optional curve penalty. Ordered selection with matched partitions moved the point by zero, with no interval. Fold risks average over folds. The penalty uses the full row count and sample covariance at 5471,5695,6288-6319. |
| estimators/_ctmle_derivative.py:191-212, fluctuation/submodel.py:1893-1895 | Observed-arm maximum and centered mean reject zero or repeated directions. RMS scales the derivative columns. With a fixed propensity pair, appending the first 60 or the highest 60 values changed the ATE by under 4e-15 SE on each rule. Both positive-only derivative saves matched BASE. The optional logistic correction at ctmle.py:6520,6538 refuses observation weights at 6430. |
| estimators/targeting.py:245-246,3476-3485, fluctuation/mechanism.py:407-408 | Stall likelihood conversion and weighted mechanism score and scale means. DR moved 4.1e-10 SE with unpenalized learners, 0.00506 SE with regularized logistic learners as full weight mass changed. Left alone. |
| longitudinal/sequential.py:1194,1200,5854,7080, estimator.py:4567,7877,13296 | At-risk and truncation shares describe overlap, estimates average over fits, zero-mass fallback averages epsilons, curve mean checks stored offset. Node solves use the point score. Sequential moved under 3e-15 SE. |
| longitudinal/ratio_trim.py:246,248, estimator.py:17509 | Quantile over entries clips ratios, zero share explains refusal. At 0.9 the point moved 0.00085623 or 0.014361 untrimmed SE. Left alone. |
| longitudinal/hazard.py:3301,3485,4337,4396-4434,5183-5184 | Weighted score, scale, gradient and information means. The largest basis entry sets the finite-difference step. Inner Newton scale counts at-risk rows without weight. Per-horizon movement at most 2.97e-9 SE. |
| longitudinal/hazard.py:4113,4439-4444,4512-4517 | Pinned fraction names a failure after stopping, loss slack and bounded slope select line-search steps. No pinned exit in the per-horizon example. |
| longitudinal/hazard.py:4466,5125 | Unit-weight checks choose influence or score contributions. For example, in the first per-horizon scaled_var fit the ratio changed from 0.121510 to 0.121461 on BASE. |
| longitudinal/hazard.py:4988-4991,5002,5087-5090,5273 | Initial diagonal and coefficient spread determine step length. Ordinary and coefficient walks moved 0.01095 and 0.01094 SE, capped 0.18629 and 0.18671. Gram uses normalized weights. The full metric at 4988 is on the relative route. |

## Edits and mutation evidence

- fluctuation/_basis.py:222, one_step.py:447,465 and iterative.py:1401,1451 divide the joint direction by the square root of the fold score factor for declared rules. A factor of one returns the original step directly.
- longitudinal/hazard.py:4452,4473,5133 checks normalized positive weights. Lines 5094-5096 and 5281-5285 compute the initial second moments and covariance on that scale. The relative walk and stored curves keep their full arrays.
- tests/unit/test_stopping_rule.py:997,1031 strengthens the shared fold test. Its estimate comparison alone missed the threshold error. Removing division at iterative.py:918 failed the new per-fold comparison of thresholds, ratios, rounds and convergence.
- test_stopping_rule.py:1046 runs real working-model folds under each rule with a two-step cap and a 100-step budget. Removing the square root, one-step conversion or bounded conversion separately failed. The eight new cases failed on BASE.
- tests/unit/test_hazard_targeting_rules.py:546 exercises both metrics with both rules and budgets. Restoring either raw equality, retaining all curves, dropping weight rescaling, or dividing the spread by full n each failed. Eight new cases failed on BASE. All nine mutations were restored individually and the same tests then passed.
- docs/technical-reference/point-treatment-tmle.md:1102 explains mean one over the full positive sample and the two conversions. longitudinal-tmle.md:2100 explains the metric. docs/development/releases.md:9 updates Next release. No new module, tier or CI allowance.

## Results

- After repair the joint and bounded examples moved under 2.4e-14 SE, the searched step under 1.7e-14, effect modification under 8e-16 and the two hazard walks under 2e-12, including the caps.
- The first raw byte comparison differed in provenance.created_utc. With only that clock fixed before fitting, SHA-256 of complete dumps and ordered warning records matched for 12 routes times two declared rules times equal and varied positive weights. Five relative fits with zeros matched too. This covers estimates, curves, rounds, statuses, labels and saved bytes. Reload also checked points and curves directly.
- The 58 supported option checks covered both point walks, effect modification, strata, unequal weights, clusters, missing outcomes, repeats, saved retargeting and hazard replay at fitted bounds. Longitudinal strata are refused. Hazard uses censoring, with no point missingness argument. Both constructors refused declared-rule bootstrap under both rules.
- No registered mover identified. Static inventory reproduced the five matches from the prior build. The stopping laws at tests/studies/_option_stopping_laws.py:208,331,380 do not supply zero observation weights. Line 227 uses quadrature weights. No study, simulation, new registration or gate recomputation.

## Checks and departures

The test search matched 805 files. The list in evidence/build-2/selection.txt marks 768 broader matches as cut under the 150-file rule. The static run includes the reviewed-function list in test_longitudinal_mixed_node_sites.py. The remaining checks use one numerical thread and up to three concurrent test commands.

- git clone --filter=blob:none --no-checkout for both repositories and the requested sparse checkouts succeeded. The comparison worktree and library both resolved to 92f70dc4041ed7eb3c0703596c1fc5c8c885a339. Plans resolved to b817617b43f4e08ffe0a42609326401a5f8e96dc.
- uv sync --project tmle --python 3.13 --locked --extra dev --no-install-project ended with wcwidth==0.9.4. Both import checks ended with cleverly/__init__.py from the intended source tree.
- bash checks.sh red on BASE gave 16 failed, 4 passed, 74 deselected. The same focused run with the repair gave 20 passed, 74 deselected. python mutations.py ended with restored, passed.
- bash checks.sh bytes for each tree and cmp gave 53 identical lines. bash checks.sh pairs ended with the searched fold trace. python options.py ended with hazard repeats sample_size iterative False OK.
- python inventory.py ended with point-survival-curve-crossfit. bash checks.sh docs returned PASS, with three documented waivers for survival guides that do not specify the metric. The prose check led to splitting one paragraph.
- ruff check and ruff format --check excluded tests/canonical. All checks passed and 3,472 files were already formatted. mypy found no issues in 418 source files.
- CLEVERLY_TEST_TIER=static python -m pytest -q tests/unit gave 12,414 passed, 1 skipped and 2 failed. BASE reran just the two red-cell ledger cases. Both failed on the same absent continuous_time_longitudinal/longitudinal-rows.csv.gz. The skip measures omitted checkout files. The review's 12,509 count was not reproduced. No count or threshold was adjusted to match it.
- No Sphinx build with external inventories, full-checkout artifact verdict, installed-distribution tests, push or study run. Network use was confined to GitHub clones and Python package index downloads.
- Shared test tests/unit/test_projection_basis_longitudinal.py:347 needed its mutation anchor updated. The original run collected the old expression before the edit. It failed because that expression had moved. The replacement still forces the reported-curve branch under unequal weights. Both variants passed in a fresh run.
- bash checks.sh nearest gave 677 passed and 1 failed on the stale anchor. The single original case passed on BASE. bash checks.sh anchor gave 2 passed after the update. Ruff and mypy passed again.
- bash checks.sh guard_main gave 516 passed, 1 skipped and 1 deselected. test_longitudinal_memory_guard_joint.py requires Torch, absent from the locked environment. The real executor test at test_point_memory_guard.py:1526 starts two workers plus helper processes and was left out under the three-process limit.
- bash checks.sh direct gave 204 passed in six hazard files. The 11 focused checks are a subset. No weakening of shared assertions, numerical tolerances or the remaining expected failure.
- The final command was python -m pytest -v --tb=short --durations=10 tests/unit/test_{stopping_rule,stopping_rule_longitudinal,hazard_targeting_rules,estimator_invariances}.py. Last line was 326 passed, 1 xfailed, 27 warnings in 224.83s. The 16 additional passes are the new cases. The remaining expected failure is X410 node-shuffle rounding. git diff --check was silent.
