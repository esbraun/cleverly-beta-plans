# X413 build report 2

## Open questions

1. **Which one-visit list should Google run?** Section 5 names 26 laws including F16 and budgets 25. R6491 and R8641 have identical inputs. Originally they asked for different estimates. Asking for both means and the difference removes that distinction. I kept both names pending review. [Short check](evidence/build/law_count.py) and [output](evidence/build/law_count.txt).
2. **What reference and nuisance fits should the X357 study use?** The screen gives the policy and rule means without specifying the other mean for this comparison. Development used level zero, cell learners and the fitted route’s own interval. Confirm these choices before registration. [Study brief](runner-brief.md), place Google. No production key was drawn.
3. **Which standard errors and treatment chances apply to the trial and incremental mediation?** The adaptive trial reports a working-model difference with one curve. Its arm-specific shifts lack a divisor. An incremental mediation block retains the observed outcome weight in a continuous node. I did not use that as an unbounded exposure probability. [Inspection](evidence/build/questions.py) and [output](evidence/build/questions.txt).
4. **X385 ratio wording remains open.** Check `inference/results.py:1444,2391,2590`, `inference/influence.py:3057,3133,5320,8424`, `estimators/tmle.py:13780,14019` and `longitudinal/estimator.py:3119,7182–7260`. The restored difference and the ratio need separate wording.

## Scope and departures

**Partial implementation. Keep the display switch off.** The compact replay matched BASE. The [study](runner-brief.md) and [extended replay](runner-brief-replay.md) are for Google. The mapping and option matrix still have gaps. No existing assertion was changed. No commit, push, documentation page or new display was made.

- Continued from the committed counts and type. The owner settled the inclusive comparison. `limit_caution` is the single place for the 0.65 decision. An infinite stored reach can mean no bound is defined. The first internal audit found 67 such readings across 14 kinds. They now get an unavailable note. The existing withholding comparison is unchanged.
- The new fields are excluded from equality, representation, the assessment cache, median identity checks and exact replay. The bootstrap’s diagnostic dictionary keeps its old keys. The annotation fields are separate.
- The capability replay used live constructors at shipped thresholds. No arm floor or few-fold refusal was relaxed. I corrected the AdaptiveIPTW level-hit tuple annotation to include its existing count. The sample was 12 independent rare-group fits. The full run is described in [the Google replay brief](runner-brief-replay.md).
- The study has a reporting declaration and a development-only command. It is outside the published register pending review. The ledger stores individual draws. Its counts before merging are observed for descriptive tables only. The fitted field decides silence.
- The prior timing was for two arm counts over a cached 10,000-row retarget, 1.3163%. It does not establish the total cost of collecting the new annotations. I did not repeat the one-time benchmark.

## Reasons since the plan

| Row | Home |
| --- | --- |
| X352 | Missing or incompatible records give a check-unavailable note for `few_events`. Identical policies get `few_rows` zero. Added or flagged hidden variance goes to `few_events`. Withheld tilts stay withheld. |
| X385 | Constant levels retain their refusal. A restored difference gets `few_events` zero. Floor verification belongs with `few_clusters`. |
| X338 | A truncated coefficient stays withheld. A shown coefficient with a defined reach at or above 0.65 gets `limits_bind`. |
| X408 | All followers failing in a sum of incidences retains `constant_node_plugin` and no interval. |
| X392 | Known-assignment log-ratio projection changes add no reason. Applicable cluster floors remain. |

The [anchor inventory](evidence/build/anchors.txt) and [first report](build-report-1.md) cover the merged rows. There are 20 withholding and eight shown statuses.

## Implementation

Paths below are relative to `src/cleverly` unless prefixed with `tests/`.

- `_cautions.py:127,220–254` merges by code and place, combines inputs and chooses the middle crossing from at least half the shown splits.
- `inference/influence.py:2874,3066,4098,4704,6468`, `_assessment_cache.py:306` and `longitudinal/estimator.py:17437` separate annotation identity from numeric and support identity.
- `inference/_readings.py:20,42,92,173,211` handles fold masses, follower cells, final curves, cluster counts and selected variance replacements. `estimators/tmle.py:10873,12617,14341` reads point targets, including conditional populations and side reports.
- `estimators/_arm_leverage.py:1098,1159,1340`, `estimators/iptw.py:2080,2431`, `estimators/mediation.py:1575`, `estimators/atmle_result.py:1223` and `estimators/dose_response.py:2336` add estimator-specific readings.
- `longitudinal/estimator.py:5927,7099,7380,18290,18342`, `longitudinal/structural.py:1289`, `survival/engine.py:2439`, `survival/result.py:1181` and `survival/longitudinal_result.py:1098` cover widths, levels, contrasts, structural estimates and time points.
- `inference/results.py:1444,2588,2643,2896,3240`, `inference/bootstrap.py:224,662,1055` and `inference/multiplier.py:446,1116` carry separate joint, bootstrap and band findings. `inference/replicate.py:1009,1105` and `estimators/two_phase.py:1455` handle rebuilds.
- `effect_curves.py:2962`, `targeting_curves.py:1521`, `exposure_ranking.py:691` and `sensitivity/evalue.py:1373` cover score, tie, adjustment and inherited findings.
- `tests/docs_map.py:345` and `tests/tiers.py:46,637` register the changes. The readings module matches `inference/*`. The sites suffix selects static checks. Fitting tests use the ordinary 1,500-second CI cap. No budget exception was added.

## Tests and mutations

All entries below passed unless a limitation is stated. The new fitting tests are in `tests/unit/test_cautions.py`. A changed input is a paired check. Only the arithmetic mutations in the earlier run were separate source substitutions.

| Test | Change detected |
| --- | --- |
| `test_identity_and_repeated_crossings` | An annotation alone preserves identity. A one-bit variance change fails exact replay and a changed support reason fails the median. One of three and one of four vanish. Two of four retain six events. |
| `test_reach_boundary` | 0.65 fires at the stored reach. The next smaller float clears it. Undefined reach gets a note. |
| `test_joint_inputs` | Remove one input’s row mark and it leaves the difference, ratio and band. A shared event mark remains once. |
| `test_event_ratio_routes` | Nine versus ten non-events in arm 1 on a mean, difference, native, derived and reversed ratio. The other arm stays clear. |
| `test_fold_counts` | Zero versus positive tenth weight, 20/80 versus 40/60 split, uneven versus equal weights. |
| `test_longitudinal_policy_half` | Six versus 60 takers of the rare level in the policy and its difference at visit one. |
| `test_longitudinal_rule_half` | Two versus 100 followers in the rare stratum. The half count is 1.18 at visit one. |
| `test_bootstrap_losses_by_source` | Remove each of one failed, two incomplete and three nonfinite draws independently. The main estimate stays clear. |
| `test_annotations_survive_rebuild_and_narrowing` | Remove the first arm mark from an unbounded difference and a two-phase remap. A third arm leaves the narrowed band. |
| `test_bootstrap_annotations_are_not_cache_inputs` | Change only marks, then the failed-refit count. Only the latter breaks replay. |
| `test_retarget_persistence_and_refit` | Save and reload a nine-event mark, replace the count by ten on retarget, then make any call to it raise inside a bootstrap refit. |
| `test_observed_arm_counts_across_designs` | Nine versus ten at first fit and retarget with weights, strata, clusters, missing outcomes and three arms. |
| `test_isolated_weighted_fold_bias` | Ten folds, each above the Kish floor. Bias 0.75 versus zero under equal weights. |
| `test_record_checks_are_distinct` | Shift 2 versus 1, half count 0.688 versus equal chances, limit bias 10/3 versus no clipping, and unavailable error at zero spread. |
| `test_tail_and_unread_arm` | Four rows hold the variance versus a distributed curve. A missing arm count gives a note and 160 does not. |
| `test_derived_inside_each_draw` | Different arms carry the event mark in two of four draws. Removing either crossing clears the derived median. |
| `test_bootstrap_band_reads_only_its_members` | Remove one failed refit from a band member. A nonmember’s nine events stay out. |
| `test_conditional_fold_centring` | ATT and ATC each have two folds of nine observed units. Known scores give mass to the entire fold. |
| `test_bootstrap_worker_omits_counts_on_each_draw` | The worker suppresses both nine-row marks. The same call after the draws returns its mark. |
| `test_caution_sites.py` | Check 424 frozen row identifiers, status dispositions, reason symbols and score keys. Reject an unknown status, row or opening clause. |
| `test_caution_counts.py` | 1,765 versus 1,766 covers, 400 versus 401 misses, 1,000 versus 1,001 fires, missing readings, prefix and cap, forced on and off. |

The nine earlier arithmetic tests also passed. [Mutation log](evidence/build/mutations.txt) covers target mass, raw chances, stay, ties, range, observation weights, cancellation and stored reach. On 1,250 visits, 858 half counts and 493 shifts differed in their last bits from the reference. Maximum absolute differences were 3.02e-14 and 6.04e-14. No decision differed.

## Replay

`tests/studies/cautions_replay.py:31,138,206,317` uses ordered fields and schemas, IEEE bits and byte digests. BASE is `ed1d27b3030825a8d7ecffc60b52ed516fdbde81`.

- 253 capability constructors plus 12 samples, 244 successful fits and 21 matching few-fold refusals. **Zero differences** in captured sections, including warnings, refusals, estimates, support, available bootstrap and band records, representations, summaries and exports.
- The first 15 differences came from addresses in the fallback representation of `UnitVariances`. The comparator now reads its stored factors or packed triangles. All 15 were rerun in both trees.
- It found a variance changed with `nextafter`, a changed refusal, warning, licence and verdict, both directly and through synthetic snapshot capture.
- [Final comparison](evidence/build/diffE.txt), [BASE](evidence/build/baseB.jsonl), [build](evidence/build/headE.jsonl) and [reason audit](evidence/build/auditE.txt). The audit found no unmapped status, registry identifier or opening clause in 820 records with 322 distinct texts. All 67 undefined reaches now have notes. It cannot detect every new clause appended to a known opening.
- Local omissions include 388 random fits, documentation examples, reversed sweep, plot texts and full assessment and sensitivity grids. The full command adds default plots, assessments and a law rotation. Documentation, reversed inputs and nondefault rendering still need a separate harness. The local equality result is limited to captured sections.

## Study prepared for review

`tests/studies/caution_counts.py:70,101,131,378,440,474,515` declares reporting only. The named lists have 26 one-visit cases, nine several-visit cases and three designs with 30 clusters of 40. The cases include F16 outside all gates. The study uses analytic means, deterministic normal integration and the existing exact clustered truths.

[Search](evidence/build/seed_search.py) found no previous use of 41327143, 41386259 or 41391367 in either worktree or the 263 available manifests. [Development smoke](evidence/build/smoke.txt) used 81735249. All 38 cases had readable counts. One clustered draw withheld two intervals. No registered study ran.

Take the first 2,000 silent intervals of each mean and difference, up to 10,000 draws per law. Require at least 1,766 covers or, for a short prefix, silent misses at most 4% of all draws. Sound laws may fire on at most 10%. No shown interval or unreadable counts fail. Off must fail protection and on must fail quiet separately for each kind. A surviving control invalidates the study. The ledger stops at 15 CPU-hours. Unfinished gated laws fail their kind. The result decides whether that kind prints `poor_overlap` or the missing-check sentence. No other safeguard changes.

## Shared functions and next work

The [source comparison and candidate list](evidence/build/inventory.txt) uses common ancestor `584db51158`. It includes enclosing functions and nested definitions touched by the same hunk.

- X395 shares `AdaptiveIPTW._assemble`, `_carry_cell_status`, `_stratum_estimates`, `embedded`, `_rebuilt` and `median_estimates`.
- X396 shares `_assemble`, `with_records`, `_leveraged`, `ParameterEstimate.__post_init__`, `apply_leverage`, `median_estimates` and `smooth_contrast`.
- X412’s plan names `interval_check_refusal(result, name)` and `interval_check_call(result, name)`. Neither helper was imported. No shared edited definition was identified from the plan. Its branch was not compared.
- Before the printer switch, distinguish unavailable infinite reach from a finite crossing. Keep the bootstrap diagnostic flags separate, handle missing hidden-variance records and restored levels, and keep X408’s diagnostic spreads on mixed tables. Add X412 calls only after checking the result-specific refusal. Leave constant-level ratio sentences open.
- Remaining work includes a paired fit for every mapping entry, full reason-clause coverage, blip and structural bands, all counts on every option and refit path, and final-error recomputation beyond retained point means. In particular, check clustered jackknives, repeated and longitudinal variance replacements, incremental mediation, Riesz limits, the trial shift, and full side-report isolation. The development audit does not establish all these routes.

## Commands and last results

Commands used the shared locked interpreter, one numerical thread, separate import paths and fresh pytest temporary directories. The new tests did not change any existing assertion.

| Command or selection | Last result |
| --- | --- |
| Static tier over `tests/unit` | 12,381 passed, one skipped, 16 failed before repairs |
| Centring and mediation failures selected on BASE | 4 passed, 90 deselected |
| Centring, arithmetic, tier and annotation follow-up | 39 passed |
| Documentation glob on BASE | 1 passed |
| Focused annotations, bound replay and sensitivity licences | 48 passed, 161 deselected |
| Memory-guard files, excluding slow, parallel, concurrent, workers, large and subprocess cases | 569 passed, one skipped without Torch, 19 deselected |
| Metadata, reviewed sites, hidden flags, two-phase labels and new tests | 90 passed |
| Trim, changed replay, conditional folds, derived draw and bootstrap band | 10 passed, 142 deselected |
| Bootstrap worker and column checks | 4 passed, 22 deselected |
| `python -m tests.studies.caution_counts --development` with a fresh ledger | 38 laws, one draw each |
| `python tests/studies/cautions_replay.py` with `--compact --random 12`, then `--against` | cases 265 refusals 21 changed 0 |
| `ruff check --no-cache`, `ruff format --check` and `mypy` on changed files | All checks passed, 32 formatted, no issues in 32 files |
| `python tools/plans_check.py` in plans | 0 errors, 5 missing archive commit warnings |

The first static run included 13 known Bash failures and two known ledger failures. The additional centring failure was fixed by passing target masses. Three mediation failures passed on BASE and after repair. The tracked-file glob failed here and passed on BASE. Removing the redundant explicit entry fixed it. The full static tier was not repeated after the targeted reruns.

The search found 643 candidate test files, above the 150-file cutoff. [Selections and commands](evidence/build/checks.txt) record the local subset. The inventory names the wider set left to CI beyond these selections. Installation-dependent package metadata, plotting diagnostics and refutation checkpoint tests, missing study artifacts, `test_method_evidence.py` and the known hazard golden case lack a local verdict. No full registered simulation, study regeneration or external run was performed.
