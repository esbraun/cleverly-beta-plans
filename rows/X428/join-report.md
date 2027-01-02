# X428 join

## Open questions and release gates

No unresolved choice about clustered tilts. X399 §2a.2 and its independent review
exclude clusters and replicate weights at nonzero tilt. X428 §§1 and 3 cover
the original solve. Neither allowance runs on a nonzero clustered tilt.
The 40 nonzero clustered PAR and PAF comparisons matched both parents.

Google coverage is pending. Keep the existing X428 runner-brief-x428.md,
X426 runner-brief-mar.md and runner-brief-width.md, and X399 runner-brief-tilt.md.
The registered gates decide release after independent review and declaration.
Do not infer silent coverage before the X413 replay. Mixed outcomes remain a gap.

## Merge and scope

- Merge c1bb12cc14a5baea389eb00c67178bce8fd8eb3bf196
- First parent 325a6ae3d36588dd45c34cb3aa1e6276390457f7
- Second parent b97d6ed5250d32c4945825b53043a96fdd3046fd
- Common ancestor 6773ab0c4033af661fb6f0f34569ded9004494f3
- HEAD^{tree} 18c69928f42e7ae9f154b1581dab05af97df9b4a

The X428 plan predates X424's exact movement and block sums, X426's original
MAR paths and the finished X428 build. The incoming overlap is X399
(5fe253de5, merged in 99358f3ed) and X426's b97d6ed52 repair.
Evidence under evidence/join includes anchors.txt for both parents.
No gate, threshold, law, seed, floor or support label changed in resolution.
The join instruction defers patch creation. The side worktree supplies the
second comparison. No push or study run.

## Resolutions

Source lines are under src/cleverly/inference unless qualified.

- _hidden.py:859,896 combines response pairs and the fraction switch with
  X428 unit codes. Keep one scalar per comparison. Credit the squared sums
  of signed contributions within units, count distinct responders and
  pass noise only for grouped fractions. At :988 use the common movement
  inputs for either the ratio or the difference. PAR can move to zero
  natural risk. At :1019 keep the grouped control hook around the total.
  X399 removed the separate withholding comparison. X426's :1058,1185
  retains sampling noise beyond empty moves for means and differences.
- influence.py:2405,2423,2462,2472 removes the second bound from storage,
  pooling, mixtures and mapping. Preserve grouped, net, delayed stamp,
  fold IDs and curves. Local net amounts combine with squared weights.
- results.py:1137,1185,1201 accepts both payloads and consumes one bound
  at the solve and delayed recomputation. Preserve grouped skew settings.
  sensitivity/_tilt_targeting.py:775,950 retains the design bypass and
  restores the original split record at zero before leverage is applied.
- docs/technical-reference/inference.md:230,236 distinguishes independent
  tilts from grouped arithmetic. evidence.md:100,106 retains both the
  tilted enumeration and clustered screen. policy-ratio-interval.md:42,109
  separates current scope and historical controls. docs/development/releases.md:14
  covers all three. tests/docs_map.py:351,761 and tests/tiers.py:138 retain
  all declarations. No new module or exception to the 1,500-second budget.

## Tests and deliberate failures

BASE failed test_two_successes, test_empty_linear_reach for level and
difference, and test_empty_interior_logit_reach. All four passed after merge.
In tests/unit/test_cluster_attributable.py:107 the existing agreement test
reads the scalar directly with fraction=False. Its expected values stand.
test_policy_ratio_interval.py:912 retains X428's grouped assertion alongside
the incoming scalar checks. X399 moves the historical withholding threshold
test to test_x399_design.py:9. test_missingness_tilt_targeted.py:294 now
requires reported limits on that witness. test_mar_hidden_design.py:28
includes the repaired control. No existing tolerance was relaxed.

- test_grouped_difference_with_surfaces at :322 puts four zero copies in one
  unit. The opposite risk is .975. B moves by q and O by 4q/6, so q/3 wins
  over .1q with no fraction curves.
- test_grouped_targets_share_fit at :342 checks ey1, ate and rr against
  independent prefix enumeration beside PAR and PAF. Zero restores the
  grouped record and limits after the fit's leverage correction. Both
  nonzero directions bypass it. Comparing the raw split to a corrected
  interval initially failed. Applying the public path's correction fixed
  that test setup without changing precision.

All 22 mutations failed individually, then passed after restoration.

| Test | Mutation caught |
| --- | --- |
| empty_noise | remove empty extra reach, zero grouped total |
| agreement | count rows |
| signed_credit | square rows separately |
| fold_noise | zero Gram noise |
| mar_direct rr | initial surface, omit missing, stale gradient, omit credit |
| mar_direct nat | use fitted chance, drop one side |
| mar_arithmetic | drop cross term, accept pole equality |
| mar_prefixes | count rows |
| mar_signed_folds | take first fold only |
| empty_linear_reach | remove level or difference cross term separately |
| mar_direct ey1, empty_linear_reach difference | remove cross term in each production branch |
| empty_interior_logit_reach | retain old gradient, take raw move |
| empty_linear_reach logit | subtract moved noise |

## Comparisons

parity399.py, parity426.py and parity428.py produced identical bytes on
the three roots for their unchanged readings, including curve hashes,
labels, statuses and warnings. The X399 script excludes eligible changed
nonzero limits and statuses. The separate matrix compares those directly.

matrix.py used the same missing-outcome fixture on all trees, with and
without clusters, in sample, five folds and three repeats, plain, weighted
with zeros, weighted strata and in-sample bootstrap. Each fit was saved,
loaded and swept again. Each split was retargeted. All 224 fitted estimates
and 420 tilt rows matched the owner to absolute 1e-12. Warning sets matched.
Parent differences above tolerance are listed individually by target and
design in comparison.txt and explained below.

- Clustered PAR and PAF each differ on 16 reported and 10 zero readings.
  X428 supplies unit counts and signed credit, plus PAF empty-cut noise.
- Independent tilted PAR and PAF each differ on 20 readings. X399 supplies
  two targeted surfaces and separate response chances.
- Treated means differ on 15 independent and one clustered fitted reading
  and ten independent zero readings. X426 adds noise beyond empty moves.
- ATE differs on one independent and one clustered fitted reading for
  the same reason. RR and the remaining readings agree.
- Both additional route scripts passed, including JK1, singleton IDs,
  complete fold evaluation, calibrated fits, rescaling and bootstrap reads.

## Registered readings

No join-specific cell change identified. Inputs to all three declarations
and criteria are byte-identical to their owning parent. Actual movement
counts cannot be recovered from the lean summaries.
- X428 can affect clustered tmle_mar_attributable (800 historical fits,
  PAR .95375, PAF .955). Mixed cells 4 and 10 gate only empty or agreeing
  groups and report the whole and both-outcome subsets.
- X426 means and differences can move in mar_hidden 0–4 and 8–14.
  Controls 5–7 and 15 keep their definitions. The prior inventory names
  tmle_mar, tmle_mar_attributable, tmle_cde, drtmle_mar and
  in_sample_design_width as potential gated reads, plus nine reporting
  entries in X426 build-report-2.md. No new rerun decision.
- X399 affects policy_ratio_interval paf_missing and paf_missing_plain
  at −1, 1 and 2, tilt_few PAR at 2 and missingness_tilt_inference PAR
  at −1, 1 and 2. The earlier shown-only comparison is historical.

## Commands and limits

Run from the lean trees with the locked development environment. The replay
and checks scripts under evidence/join specify arguments and selectors.

- git clone --filter=blob:none --no-checkout succeeded twice, sparse
  checkouts landed at the pins. git fetch origin codex/x426 returned
  FETCH_HEAD b97d6ed52. The plans pin was 59bb36def.
- uv sync --project tmle --python 3.13 --locked --extra dev --no-install-project
  resolved 173 packages. All three imports came from their own src tree.
- bash anchors.sh ended with 6773ab0c. python red.py ended with the interior logit
  assertion on BASE and green here. python x428_mutations.py ended zero gross
  restored and passed, mutations.py difference restored green, and
  more_mutations.py subtract noise restored green.
- cmp returned 0 on all three parity outputs. python compare.py reported
  224 and 420 rows. group_routes.py ended routes passed and routes.py
  ended bands PASS. No exhaustiveness claim beyond the recorded fixtures.
- bash smoke.sh ran only smoke modes. X428 took 8.751 CPU seconds, MAR
  27.894, and X399 projected 2.858 CPU hours from the timed smoke.
  Synthetic design pytest ended 8 passed.
- docs_impact.py --base HEAD^1 --worktree with explicit diff paths passed.
  Prose review split long paragraphs. Offline Sphinx stopped at missing
  myst_nb in the dev extra. No additional network install.
- The first mypy found four argument errors at one call. Explicitly pass
  noise only when present to preserve the positional oracle.
- Static ran before that type fix. CLEVERLY_TEST_TIER=static python -m pytest
  gave 12,444 passed, 1 skipped, 4 paired-key cases deselected, 2 failed.
  Both test_red_cell_ledger continuous-time-longitudinal cases failed on
  BASE too, missing longitudinal-rows.csv.gz. No other static failures.
- Final ruff check and format outside canonical gave all checks passed and
  3,487 files already formatted. Final mypy passed 418 source files.
- bash checks.sh required first gave 252 passed. bash checks.sh near
  gave 405 passed, 24 deselected. Six registered-key tilt functions with
  parametrizations, one committed X424 artifact check and one real
  two-worker executor test were excluded for seed, lean and process limits.
- Search found 621 candidate files. static_hits.txt names 15, selected.txt
  names 19 targeted files including four outside that search, and deferred.txt
  names the other 591. Static includes the reviewed-function lists.
  No full-suite, installed-package, release or registered-coverage claim.
- Final bash recheck.sh exited 0. Mutation output and the entire fitted
  matrix were byte-identical after the typing fix. The nine required files
  ended 252 passed, 206 warnings in 118.25s. git diff --check was clean
  on the reviewed paths. The merge remains local for independent review.
