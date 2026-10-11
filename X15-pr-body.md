Known treatment mechanism for TMLE, DR-TMLE and LTMLE (X15)

## What this changes

Data can now declare its treatment mechanism, and `LTMLE` data can declare its treatment and
censoring factors at each node. A fit on such data divides by the declared values and runs no
mechanism learner. The declaration lives on the data, so every reader that subsets rows carries it
and every reader that rewrites the treatment drops it or re-derives it. Read
`docs/technical-reference/point-treatment-tmle.md`, "Known treatment mechanism", first.

| change | where |
| --- | --- |
| `KnownMechanism`, `KnownNodeMechanisms`, the parsers and the refusal texts | `data/known_mechanism.py` |
| `CausalData.known_treatment`, set by `from_frame`/`from_arrays(treatment_probabilities=)` and `with_known_mechanism`; `subset` carries it and `with_treatment` drops it | `data/causal_data.py` |
| `TMLE.fit(treatment_probabilities=)`; a `KnownPropensity` nuisance; the bound rule refuses a declaration that a bound would move | `estimators/tmle.py`, `estimators/_nuisance.py` |
| `incremental=` on a declared mechanism is the known stochastic regime of the tilt (no mechanism fluctuation, no $(A-g)$ term); a discrete `policies=` fit reads the declaration (`ratio="classifier"` refused) | `estimators/_nuisance.py`, `interventions/incremental.py`, `inference/influence.py` |
| complete-data `DRTMLE` admits a declared mechanism at every guard and reduction, in sample, cross-fitted and nested, and with `n_bootstrap=`. The estimator-held array is gone. With `delta=`, a guarded fit on declared data refuses `n_bootstrap=` (see the remediation) | `estimators/drtmle.py`, `estimators/composite.py` |
| `LongitudinalData.known_mechanisms`, `from_frame`/`with_known_mechanisms`, `from_time_to_event(treatment_probabilities=)` and `TimeToEvent(treatment_probabilities=)`; `fit_mechanism` reads declared nodes; a categorical MTP at a declared node reads the declared matrix | `longitudinal/data.py`, `longitudinal/sequential.py`, `study.py` |
| `_refuse_unidentified_regimens`: a regimen whose followers need a declared zero is refused before any learner, naming the regimen, the node and the row count | `longitudinal/sequential.py` |
| study API: `PointTreatment`/`LongitudinalTreatment` take column mappings; `DRTMLEMethod.treatment_probabilities` is deleted; `collaborative_tmle` is unavailable on a declaring design | `study.py`, `methods.py` |
| readers: bootstrap and refutation subsets carry the declaration; simulated confounding declares the flipped mechanism $(1-s)g_0 + s\,g_0[:, ::-1]$ on each flipped cell; the OVB `benchmark` is refused on a known mechanism; the positivity and nuisance reports name the declaration | `validation/refute.py`, `sensitivity/`, `assessment.py`, `validation/nuisance.py` |
| `tmle(g1W=)` in the R-style shorthand | `estimators/tmle.py` |

Natural-extension part (n) in `natural-extension-verdicts.md` records the discrete MTP and the
categorical LTMLE MTP on a declared mechanism. X35 (efficient known-score ATT and ATC) joins the
roadmap at 2.2. The X15 row and section leave the roadmap.

## Evidence

Fast tier: `tests/unit/test_known_treatment_mechanism.py` and
`tests/unit/test_known_node_mechanisms.py` check exact laws (wrong outcome regression, declared
mechanism, truth returned) for every estimand family, CV-TMLE shape, guard and reduction, the
SMART with and without declared censoring, and the MTP, survival, competing-risk and time-to-event
compositions. 22 deliberate mutations were run against hash-verified backups: 20 killed, and two
are equivalent mutations with the reason recorded (M7b, M14b).

Three registered studies, 1,000 replications of n = 2,000 each, under `reporting`. Every gate
passes, so no red cell and no owner row.

| study | comparator | truth tests | paired tests | property cells |
| --- | --- | --- | --- | --- |
| `known-treatment-mechanism` | R `tmle` 2.1.1, `g1W` | 24/24 | 12/12 | 21/21, plus 2 reported rows |
| `known-treatment-mechanism-drtmle` | R `drtmle` 1.1.2 at `538a3a2`, `gn` | 34/34 | 17/17 | 4/4 |
| `known-node-mechanisms` | R `ltmle` 1.3-0, numeric `gform` | 12/12 | 6/6 | 2/2 |

- The estimated-mechanism control (intercept-only $g$, wrong outcome regression) has bias 0.0773
  to 0.0807 against a margin of 0.0051, as declared.
- The variance direction is reported, not gated: the estimated-over-declared spread ratio is
  0.989 (99% interval 0.980 to 0.998). Moore and van der Laan (2009) and Petersen et al. (2014)
  predict a ratio below one.
- Each study's targeting witness passes: both implementations move the contrast off its initial
  estimate by more than the declared floor.
- The DR-TMLE page scopes its interval to the declared-mechanism case. With an estimated
  mechanism and one wrong nuisance the interval is not established (RM40). The point-treatment
  contract no longer routes a flexible treatment learner with a possibly wrong outcome regression
  to `DRTMLE`; it routes to the declared mechanism only.

No default path moves. 26 default-path fits (TMLE in sample, CV, fold, evaluation, three arms,
weights, delta, incremental, bootstrap, learned rule; CTMLE; DR-TMLE at four guards and two
reductions, CV, nested, delta; LTMLE in sample, CV, survival) are bit-identical to the pre-X15 base,
after both merges of main.

## Deviations from the plan

| plan | shipped | why |
| --- | --- | --- |
| the wrong outcome regression is the main terms in $(A, W_1, W_2, W_3)$ | the main terms in $(A, W_1, W_3)$, omitting the randomization stratum $W_2$ | with $W_2$ the control's population bias is 0.0039, 0.8 margins, so the control could not fail. Without $W_2$ it is 0.0790, 15.6 margins (`known_mechanism_law.CONTROL_BIAS`) |
| `PointTreatment` and `LongitudinalTreatment` take arrays | column mappings only; arrays are refused with a remedy | a design names columns. Arrays go to `TMLE.fit` and `LTMLE.fit` |
| two `LongitudinalData` fields, treatment and censoring | one field, `known_mechanisms` (`KnownNodeMechanisms` holds both) | one carrier for subset and reindexing |
| node declarations in $(0, 1)$ | $[0, 1]$, for SMART certainty; an at-risk unit's taken arm at 0 and any regimen a declared zero leaves unidentified are refused | a SMART declares certain stages |
| a `tmle3` `LF_known` multi-arm pairing | a three-arm `drtmle` scenario at `guard=()`, which is the plain TMLE at the declared mechanism | no new image, the same estimator |
| an `ltmleMSM` pairing; a learned-rule property cell | dropped; unit tests equate each with a learner that returns the declaration | each reduces to shipped evidence |
| the exact-law module under `tests/studies` | `tests/unit/_known_mechanism_support.py`; CV exactness uses a test-only `ReplicaFolds` | random folds are not exact; no manifest lists a unit helper |
| one evidence page for the three studies | three pages, one per study | the evidence generator and gates read one level-one section per page |
| point MTP and LTMLE MTP refused | supported (natural-extension part (n)) | the review found the refusal unnecessary |

## Study runs

| study | run | notes |
| --- | --- | --- |
| `known-treatment-mechanism` | `--jobs 12 --reference-jobs 12`, 22:34 to 22:40, at 25dfe2e3 | first run |
| `known-treatment-mechanism-drtmle` | two failed R phases, then run 2c at de9f5626 with `--reference-jobs 3` from the cached Python phase | see below |
| `known-node-mechanisms` | `--jobs 12 --reference-jobs 3 --cache`, to 00:57, at f3566c9c | first run |

**R-phase memory incident.** Run 2 at `--reference-jobs 12` lost 2,917 of 5,000 R fits: 7 of 12
forked workers died, and their prescheduled shares sum to exactly 2,917. Run 2b at 6 workers lost
core 2's 834 fits. No fit raised: `study_fitter` turns an error into a recorded value, so the
workers were killed, which on Linux points to the out-of-memory killer. A probe fitted 135 groups,
covering both runs' suspect groups, each in its own R process in one container capped at 2 GB.
All 135 exited 0, with peak memory at most 340 MB. No group crashes alone, so the cause is the
memory of forked workers over a parent that holds the whole sample and its split. The job count
cannot move a result: the Python draws are seeded per replicate and the R runner uses no random
numbers. Run 2c at 3 workers completed. RM39 makes a killed worker a retried or recorded event.

**Cache paths**, kept for audit until this PR merges, then deleted:

- `C:/Users/erics/Documents/Projects/cleverly-beta-plans/_x15_run2b_cache` (run 2's Python phase,
  reused by run 2c, and run 2c's reference results)
- `C:/Users/erics/Documents/Projects/cleverly-beta-plans/_x15_run3_cache` (run 3)

## Harness changes

- The three X15 property modules named their truth table `declared_cells`, which the shared
  evidence tests read as `PropertyCell` objects. It is now `declared_truths`, and the design test
  binds the committed truths to it.
- `test_method_evidence.py` classifies `known_mechanism_accuracy` and `bootstrap_coverage` as
  endpoint-gated, each with a per-row check, and `variance_direction` as reported.
- `tests/studies/evidence/document.py` renders the three families.

No study result moves with these changes. Run 1's manifest hashes the properties module before the
rename; Python module hashes are not gated.

## Post-run review remediation

The post-run review (CI 9 of 9 green, every run verified, nothing moves) found one high, one
medium and six low findings. Each is fixed here. No study result moves, and nothing is
regenerated.

| finding | fix |
| --- | --- |
| H1: "consistent for any outcome regression, exact curve, not conservative" reached missing outcomes and the CDE | every such claim is scoped to fits where every mechanism the fit divides by is declared (complete data, no `intermediate=`): `point-treatment-tmle.md`, `data-design.md`, `inference.md`, the `TMLE.fit` docstring and the `known_mechanism` module docstring. Missing outcomes and the CDE get their own row: the declaration replaces `g_A` only, the second mechanism is estimated, and the ordinary product-rate conditions apply. `inference.md` also names the `"Q"`-guard curve of `DRTMLE` |
| M1: the DR-TMLE `delta=` route on declared data was not marked | `theorem.md` (known-mechanism section, as a table, and the conditions row), `known-mechanism-dr-tmle.md` (a fourth limit, "no missing-outcome path") and the `DRTMLE(randomized=)` docstring now state a theory gap: a declared `g_A` leaves `g_Delta` estimated, so with a wrong outcome regression the remainder is linear in its error (Díaz and van der Laan 2017, the equation (21) step of Appendix A.1). The audit's simulation with a known `g_A` measured coverage 0.85 at n = 16,000 with a growing bias |
| M1: the lifted `n_bootstrap=` | **restored as a refusal** for a guarded `DRTMLE` with `delta=` on declared data (`KNOWN_MISSING_OUTCOME_BOOTSTRAP_REFUSAL`). A full-refit bootstrap resamples the same estimator, so its validity rests on the same remainder. `guard=()` (the ordinary missing-outcome TMLE, product remainder) keeps the bootstrap. Tests: `test_bootstrapping_the_randomized_route_on_declared_data_is_refused` with a no-bootstrap control, and the unguarded bootstrap test. The refusal taxonomy row names it. `randomized=True` with `delta=` and `n_bootstrap=` (an estimated `g_A`) was admitted before X15 and stays admitted; it has the same gap and is RM40a scope |
| L1: the variance-direction rows printed one ratio twice | each row prints its own empirical SD and SE ratio (declared 1.0249, parametric 1.0372); the ratio 0.9888 (0.9803 to 0.9975) prints once, on the estimated-mechanism row. The page says the parametric SE ratio exceeds the declared one, as the conservative reading predicts |
| L2: "usual double-robust conditions" for estimated censoring | `longitudinal-tmle.md` and the LTMLE page: the censoring factor must be consistent; with a wrong outcome regression the interval is conservative for a correct parametric censoring model and not established for a flexible learner |
| L3: shared `ARMS` prefixes carried X15 text | "three arms" and "two-node SMART" moved out of `ARMS` into the X15 cell descriptions |
| L4: matrix row omitted the point-TMLE source | Moore & van der Laan (2009) added |
| L5: no pass probability for the R = 2,000 calibration cell | `test_the_calibration_cell_passes_with_high_probability_at_its_declared_size`: a normal approximation that reproduces the brief's anchors to within 0.04 gives 0.936 at R = 2,000. Recorded after the run, because the declaration predates the rule |
| L6: `--cache` reuse checks the count only | not changed here. RM39a1's resume key (RM39 plan, section 3.6) supersedes it: the Python-phase and reference reuse paths will require an equal key over the commit, the seed and the inputs |
| I1: `cleverly_worktree_clean: false` | every X15 manifest records `false`, because each run wrote its artifacts into the study directory while it ran (the non-declared run form), as 55 other manifests do. The tree was clean at each launch, and the review reproduced replicates 0, 1, 537 and 999 of every scenario bit for bit at HEAD |
| I2: `point-treatment-tmle.md:28` routes one-inconsistent to DR-TMLE | pre-existing; RM40a scope |

## Checks

ruff format and check, mypy (110 files), `python -m tests.prose --update` (no new finding),
`nox -s docs` with `-W`, and LF on every changed file. After the remediation, the targeted tests
at `-n 2` passed: the X15 units, the study design test, `test_drtmle_missing.py`, the refusal,
ledger, provenance, runner-parity, documentation and estimator-contract tests, and all of
`test_method_evidence.py` (6,147 passed, 284 skipped). CI runs the full fast suite.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
