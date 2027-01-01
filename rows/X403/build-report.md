# X403 build at ab7b9df6ae9d323ca24831803b1a2ad1e06a211b

## Open questions

- Should X316's replay use the current fit scope? On both trees the three-arm smoke stops at
  tests/studies/curve_levels_replay.py:368 before writing the row. Its expectation omits the
  scope used by longitudinal/estimator.py:5979. Run evidence/build/overlay.py on each tree.
  Each call has one unscoped discrepancy. Every scoped comparison passes. Report and repeat
  hashes agree. I left that check, its thresholds and the labels alone.
- Which fitted reader did the review exclude? count.py found 44 AST candidates after removing
  configuration counts, against 43 planned. The 119 dependencies and 291,658 rows match.
  The configuration filter excludes plan, group, config, arm and spec. I did not infer an
  extra migration from the count. The 15 named modules still reach 56 studies and 30,219 rows.

## Scope and departures

The reviewed revision already names BASE. No intervening merged row touches the functions.
All 218 anchors in 54 files matched. No label, gate, floor, fit, seed or law was changed.
The Riesz test lives in test_riesz_persistence.py because importing that fixture from
test_few_folds.py would lower the fold floor for all its tests. No new test module, tier,
budget exception or docs-map entry was needed. The tests use the normal per-test cap.

The broad search returned 751 files. I limited execution to static and focused checks under
the local CPU budget. candidates.txt names the search set, shared.txt the 71 shared test
and helper files edited for full records, replacement keywords, node internals or new tests.
Some internal checks now use private tuples even for solo fits. Existing assertions remain.
The entire suite, complete tutorial runs, all assignment-only engines, the complete option
cross-product, all memory guards and the complete reviewed-function list remain unchecked.
X413 is outside BASE. Its post-merge annotation, cache and comparison checks remain open.

## Change map

Paths below on the library side start at src/cleverly unless otherwise indicated.

- inference/results.py:2147 defines the five-field point. The reported point stays on its
  scale. A named transform takes priority over the log scale for ratios.
- estimators/_nuisance.py:1340 and :1352 separate raw diagnostics from the point spread.
  estimators/base.py:869 projects only multiple stored splits, including Riesz.
- longitudinal/estimator.py:2338 and :2766 and longitudinal/structural.py:1694 and :4856
  expose diagnostic records without replay or reference-design internals.
- longitudinal/blip.py:2737 and :3069 reuse the weak cache and project nodes with two to
  four realized folds. plotting/_core.py:2027 unwraps only for four diagnostic plots.
  assessment.py:841 retains the projection refusal.
- Raw records feed all internal calculations and the 15 study readers. The public repeat
  plot still reads the points and draws the combined limits. No migration of saved formats.
- docs/user-guide/methods-learners.md:1167 gives the executable risk-ratio example.
  docs/user-guide/longitudinal-estimators.md:745 covers separate fits. The release note
  is in docs/development/releases.md:9. Thirteen documentation pages changed.

## Tests and deliberate failures

| Check | Witness and outcome |
| --- | --- |
| test_few_folds.py:544 | K=2,3,4,5,10 and R=3 across four engines. Injecting a full estimate raised AttributeError. |
| :553 | OR and RR pinned values and units. Substituting natural units failed. |
| :577 | Node access by time, name, slice, iteration and negative index, original and reloaded. Slim exposure failed on BASE. |
| :596 | Weighted learned rule. Copying draw 2 separately in each bound reader failed both controls. Public reads poisoned. |
| :623 | Empty, solo and duplicate storage, missing map, signed zero, NaN, throwing log and double transforms passed. |
| :655, :673, :687 | Adaptive IPTW, DR, stacked CTMLE raw and uncorrected spreads, and 11 structural splits passed. Riesz passed separately. |
| :710, :740 | Four node plots, GLM refusal and retarget at two and five folds passed. |
| test_longitudinal_repeats.py | Reusing the first covariance input at a different displacement failed the joint check. |
| test_fitted_policy.py:1523 | Two tilt_cap cases failed on public points and passed on BASE. Fixed the shared comparison in test_cluster_jackknife_fitted.py:787,805,826. Both now pass. |

All five deliberate mutations were scoped and removed. See mutations.py and mutations.txt.
25 failures on unchanged source became 25 passes. The final focused run passed 35 tests.
Two further ratios and replay checks plus a parameterization passed, as did the bound identity case.

## Parent evidence

reports.py compares ordered report fields, binary64 values, array dtype, shape and bytes,
summary, status, support, available bands, spreads, selected derived reports and warnings.
22 report pairs matched before access, after map clearing and through both persistence routes.
The planned node guidance differs in both node summaries. guidance.txt shows the text change.
The node comparison normalizes whitespace and that sentence. File archives were not compared.
The runs include frozen and sliced refits, kept and dropped learners, ranking copies, CV,
learned-rule means, structural fits, Riesz, two-phase, restricted means and projection draws.
options.py matched 20 successful option cases, 10 refusals or unsupported arguments and
one fitted-bound replay. These are selected inputs, not exhaustive coverage.

## Writers and registered evidence

253 manifests, 771,700 available CSV rows, nine single_draw_reading rows, zero direct hits
and 913 missing files. The regex found 11 modules reaching 51 studies and 29,425 rows.
No canonical folders were added. No registered draws, study runs or regenerated artifacts.
No registered cell was edited. The fresh writer smoke took 40.211 seconds for both trees.
14 modules matched, including the 17 longitudinal cells and both structural readers.
The fifteenth stopped identically as described above. No inference about absent draws.
No new study or Google runner brief is called for by rev 2.

## Commands and limits

See evidence/build/commands.txt for commands and last lines, and the paired reports and
writers files for hashes. The selected runs overlap, so their counts are not additive.

- Static passed 12,410, skipped one and failed two ledger checks. Both failed on BASE for
  the absent continuous_time_longitudinal/longitudinal-rows.csv.gz.
- Interrupted two selections after 13 and 21 passes. The next selection passed 49 and
  failed the two repaired cases. The final static tier was not rerun after test edits.
- Ruff passed on changed files. Mypy found no issues in 418 files before final formatting.
  Docs impact passed with waivers.md. Prose was checked. Sphinx stopped at missing myst_nb.
  The RR example printed a log spread and combined interval. No project installation.
- git apply --check accepted the patch on BASE. No push.

## Branch overlap

The full paths are in branches.txt. The following sets use paths relative to the repository.

- codex/x372, codex/x373, codex/x405 and codex/x385-ratios-events had no remote ref.
- codex/x379 shares docs/development/releases.md, docs/technical-reference/collaborative-tmle.md,
  docs/user-guide/methods-learners.md, src/cleverly/estimators/_oat_stack.py and
  tests/unit/test_oat_repeated_stack.py.
- codex/interval-reference shares tests/unit/test_policy_ratio_interval.py.
- codex/x385-transform-loss and codex/x385-study-readers share docs/architecture-invariants.md,
  docs/technical-reference/{adaptive-iptw,longitudinal-tmle}.md,
  docs/user-guide/longitudinal-estimators.md, src/cleverly/estimators/{iptw,tmle}.py,
  src/cleverly/inference/results.py, src/cleverly/longitudinal/estimator.py,
  tests/studies/evidence/simultaneous.py and tests/unit/test_{constant_arm_any_outcome,
  fitted_policy,learned_rule_ovb_limits_design,policy_ratio_interval}.py.
- codex/x413 shares those 13 plus src/cleverly/{estimators/two_phase,exposure_ranking,
  inference/replicate,longitudinal/structural}.py.
