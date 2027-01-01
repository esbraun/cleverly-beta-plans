# X424 rev 3 build

## Open questions and release gates

No unresolved formula question. **Google only after independent code and declaration review.**
`runner-brief-paf.md` assigns eight shards. Require all 32,000 finite ordered rows, at least
3,724 hits per production cell and fewer per control. Stop on any failure. No registered draw,
study or push here. Coverage of the revision is unverified.

At the X413 join, count `poor_overlap` before the supplement. Read the unsupplemented SE
as `sqrt(estimate.variance)` before `_apply_bound` in inference/influence.py:3058, per solve
before repeat pooling. Extrap 6 gives .0336048283 there and .5251396731 after addition.
Do not use the final plugin SE for that count. Recheck empty and mixed groups at integration.
BASE has no such count. No label, warning, withholding, support or eligibility change.

## Refresh and departures

- BASE 3fc04a60b after ab7b9df6. See evidence/build/anchors.txt for line pairs.
  X396/X384 changed cut tolerances, shared policy inference, records, median leverage and flags.
  PR 1401 fixed interval references on pooled additions. X379 changed parametric recovery
  and the ledger. X372 changed longitudinal hazards. Neither touches this formula.
- Few 5, three repeats, now .132581992 to .387694241. BASE with the reviewed prototype and
  the build agree on every split and pooled SE. Scaling pooled additions by the old leverage
  reproduces .132694256 and .388053043. Retained X396. See repeat.py and repeat.txt.
- Used the X424 plain argument interface. X428's proposed object, fifth cut return and cluster
  counts belong to its later adapter. Preserved the existing prediction tolerance for other rules.
- The first smoke exposed slope controls with no qualifying cut. Call the helper on empty
  selections too, returning zero. Kept the patch-call assertion and every gate.
- Release bullet in release-note.md awaits a merged PR link. Three review waivers in
  docs-waivers.md. No CI budget change needed against 1,500 seconds per group.

## Changes and interfaces

Library paths below omit src/cleverly. All risk vectors use the binary outcome scale.

- inference/influence.py:6645,6674 stores the natural prediction on ArmMean. estimators/tmle.py:13466
  pairs the targeted reference with that solve or local Y. Existing slicing handles strata.
  estimators/iptw.py:2158 uses the reported form's regression in each key, holding HT corrections fixed.
- inference/results.py:1145 requires surfaces for eligible untilted fractions.
  inference/influence.py:2411,2430 carries (row count, B, O, F, D) in gradient and fold-record order.
- inference/_hidden.py:227 `_ratio_inputs(arm,natural,ratio,a)` returns full-row reference indicator J,
  received indicator K, F, D, unit response vectors PB and PO, and zero log-odds tilt t.
- :330 `_qualifying_cuts(order,y,alpha,value,*,count_at_end,prediction_atol)` returns descending
  stable permutation, inclusive ends, common value (NaN empty) and opposite risk q.
  Optional counts align to all sorted tie ends before filtering. Nonfollowers have missing y.
- :238 `_risk_moves(cuts,group,u,J,K,F,D,PB,PO,t)` takes aligned eligible rows before sorting,
  zero-based folds, weights normalized over full folds, already fitted surfaces and response
  probabilities. Yields end, risk T and removed B/O then inserted B/O contributions by fold.
  Compensated sums retain internal gaps. Trailing absent folds contribute zero.
- :282 `_moved_means(B,O,C_B,C_O,A_B,A_O)` returns projected B, uncapped O and validity per fold.
  :292 `_ratio_reach` takes the move arguments followed by fold means B,O and alpha.
  It returns the largest absolute signed average change for that order, zero if none qualifies.
  :723 `observed_variance(...,ratio=None)` keeps the slope floor and credits signed residuals once.
- tests/studies/x424.py:30,51,118,130,145 implements design, generation, guard, shards and merge.
  Criteria in x424.md. tests/unit/test_x424_design.py:11 uses synthetic rows at the gate.
  tests/docs_map.py:350 and tests/tiers.py:137 register documentation and the once tier.
- docs/technical-reference/inference.md:191, policy-ratio-interval.md:8, evidence.md:82,
  adaptive-iptw.md:327, point-treatment-tmle.md:145 and twelve method notes explain the
  change and limits. Empty groups covered 196/213 with five folds and 39/46 with weights.
  Mixed groups covered 3/9 in the misspecified example. These are earlier exploratory results.

## Tests and mutations

Shared tests/unit/test_policy_ratio_interval.py replaced the general RR proportionality
assumption with independent whole-tie enumeration at :1054. The old fixed endpoint and
skew checks remain. The synthetic fold caller at :1152 now supplies surfaces.

| Check | Mutation or witness | Result |
| --- | --- | --- |
| :1270 sparse | extrap 6, extrap5 12, few 5, reference 8 | all cover, extrap5 width 2.229943 |
| :1367 readers | shrink 150, covariance, frame, test and reload | width 1.434621, pass |
| :1395 weighted | initial F, initial D, fitted G for K, wrong reference | each failed |
| :1395 credit | double credit, square before cancellation | each failed |
| :1567 complete | fitted D for Y | failed |
| :1493 moves | reverse direction, lose empty end, split near tie | each failed, direct odds at ±2 and zero pass |
| :1670 units | normalize by row count | failed |
| :1280 opposing | absolute before fold averaging | failed |
| :1435 poles | zero, 8/9 ulps, clipping, overflow and valid alternative | pass |
| :1520–1545 | cancellation, missing fold, four bypasses | pass |
| :1579–1689 | continuous median ratio 1, both HT forms, counts, every regression solve | pass |
| :1752 oracle | opposite risk .78 on verified 523/532-row cuts | .140592 and .157487, pass |
| :113,843 | even and odd splits, bootstrap, save, retarget and tilt | pass |

All twelve mutations applied individually in memory and removed. Three survived the
first witnesses. Explicit surface and fold-weight checks caught them on rerun.
edges.py also checked nonendpoint and mixed cuts, missing payload, joint rejection and overflow.

## Comparisons and registered reads

- compare.py ran 28 configurations plus derived contrasts. Point hex, curve hashes, labels,
  inference and variance statuses, warning categories and text, refusals and unchanged interval
  fields matched byte for byte, including PAR, cluster, RR/OR and nonzero tilt.
  Both transcripts are 42,038 bytes, SHA-256 96f5b690566dc486e1c780b1dc6eb6d1ce907e20823a83d3f35827dbcdad7e6c.
- Extrap 6 stayed .271733873, supported, influence_curve, PositivityWarning and OutcomeTailWarning.
  Limits moved from [-.576260,1.090122] to [-.797267,1.303413]. Mapped bound quadrupled.
  paths.txt records 49 reloads, 39 complete routes and existing refusals including AdaptiveIPTW tilt.
  Retarget comparisons applied the reported leverage. Repeats used the combined saved result.
- tests/canonical/recorded-before.md:3 and the twelve manifest rows retain historical verdicts.
  count.txt gives 154,600 potential reads in 13 directories including shared draws.
  Direct cells are paf_hidden, paf_median, paf_rare, paf_missing and paf_missing_plain.
  Other candidates include arm, missingness, repeated and adaptive fits and ordinary binary bands.
  Old summaries cannot identify individual changed draws. No scorer or historical rerun.

## Integration

Fetched both branches. conflicts.txt lists function-level intersections and adjacent changes.
X385 ce2f794c4 overlaps TMLE _with_arm_components and neighbors AdaptiveIPTW _assemble.
Keep the native fraction call separate from ratio and pair handling. X413 d78172a38 overlaps
_with_arm_components and _assemble.with_records. Keep both surfaces alongside caution records.
Resolve adjacent inference documentation, ledger and tier edits together. Neither branch was merged.

## Commands, last lines and limits

Commands and outputs are under evidence/build. The runs below overlap.

| Command | Last line or result |
| --- | --- |
| git checkout and worktree add, detached | 3fc04a60b in both, plans 7645563ff |
| uv sync --project tmle --python 3.13 --locked --extra dev --no-install-project | wcwidth==0.9.4, imports from each tree's own src verified |
| pytest policy ratio selection on BASE | 20 failed, 1 passed |
| pytest policy_ratio_interval, hidden_variance_refits, hidden_flag | 157 passed in 70.10s |
| python mutations.py, compare.py, repeat.py, controls.py | 12 rejected, identical paired outputs, 24 paired smoke rows at ten decimals |
| python -m tests.studies.x424 smoke | 8.121647363 CPU seconds, .902405263 CPU hours projected |
| pytest test_x424_design.py | 1 passed in 1.16s |
| python docs_check.py with scoped diff and waivers | PASS |
| ruff check and format --check on source, scripts, unit, studies, maps, tiers and docs | All checks passed, 3223 files already formatted |
| mypy | Success, no issues found in 418 source files |
| CLEVERLY_TEST_TIER=static pytest on 38 files | 2 failed, 10380 passed, 1 skipped in 220.09s |
| pytest selections near, focus, last | 453, 287 and 53 passed |
| git fetch origin codex/x385-ratios-pairs codex/x413-repair | both fetched |
| git diff --check on changed paths | clean |

Both static failures read absent continuous_time_longitudinal/longitudinal-rows.csv.gz.
The size check skipped in the lean checkout. No unexplained regression remained for BASE.
Three static files excluded for broad scans are listed in omitted_static.txt.
The static selection included all 14 reviewed-site files. The harness failure
test also uses a recursive R-file glob under canonical. I missed that scan before running it.
No large row files were fetched. Offline Sphinx stopped at missing myst_nb in the locked
dev environment. No extra package install. Prose advice reviewed on changed pages.

The broad scan found 574 non-static candidates. remaining.txt names 547 outside the runs.
To reserve CPU for the closest tests, the first selection stopped during the AdaptiveIPTW fold check in
test_observed_law_natural_course.py and the second during survival records in
test_correlated_contrast_interval.py. Some cases in test_interval_check.py and
test_plotting_core.py were selected directly. Point, baseline and C-TMLE memory
checks ran except the separate worker-pool case. Excluded registered-key tipping
tests and missing archived verdict rows. test_constant_level.py is absent at BASE.
The existing stress results were not regenerated. The Google gate remains outstanding.
