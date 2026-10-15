# RM39b2 implementation review

Branch `rm39b2-props` at `8ed5e1f2`, diffed against `origin/main`. Spec: `RM39b2-plan.md` (rev 2) and
`RM39b2-plan-rev3.md`. Rev 3 wins where they differ. The reviewer edited no code and made no commit.

## Verdict

| item | value |
| --- | --- |
| verdict | approve with changes |
| BLOCKER | 0 |
| HIGH | 2 |
| MEDIUM | 5 |
| LOW | 8 |
| property FAILURE_BOUND 0.01 | sound. The owner confirmed it. |
| primary bound 0.01 (`8ed5e1f2`) | sound, not post hoc. It needs an explicit owner acknowledgement (M5). |

The statistical core is correct. No path rescues a cell. The not-accountable path always turns the cell
red. The fast-tier exactness test (p30) fails under each deliberate mutation of S6, S12, S13 and S14. The
two HIGH findings are a missing refusal and an undeclared deviation from F5. Neither moves a committed
verdict today.

## Findings

| id | grade | area | finding | evidence | remediation |
| --- | --- | --- | --- | --- | --- |
| H1 | HIGH | refusals | The property bound has no raise-after-failure refusal. Rev 3 section 6 requires one. | `tests/canonical/regenerate.py:1222` calls only `failures.raised_after_failures`, which reads the primary bound. | Add a property analogue. Read the committed `property-failures.csv` and `property_failure_bound`, refuse in the driver, and add a unit test next to `tests/unit/test_canonical_regenerate.py:974`. |
| H2 | HIGH | failure recording | 23 call sites run `fit_properties` without `draw=`. Their sampler and fit are separable. The docs list no per-module deviation, contrary to F5 and D3'f. | See the table "Call sites without draw=". Example: `tests/studies/weighted_tmle_properties.py:280`. | Pass `draw=` where the body samples before it fits. List each remaining site with its reason in `docs/development/method-benchmarking.md`. |
| M1 | MEDIUM | clause binding | `clause_binding` keys a binding by (family, clause name) across all studies. A per-module parameter can be unbound in one study while another study binds the name. | `tests/studies/evidence/property_failures.py:3193-3257`. The per-subject table below shows 58 such pairs in 34 of 61 subjects. | Key the binding by (subject, family, clause), or by rule instance. Require each used pair to bind in its own subject, or record a reason. |
| M2 | MEDIUM | tests | Only S4 has a k=0 reproduction check on committed studies. The other clause types have none. | `tests/unit/test_method_evidence.py:2910`. A reviewer run over all 71 subjects found no mismatch today. | Add the all-clause k=0 reproduction to the `property-differential` job. |
| M3 | MEDIUM | CI | The job trigger ignores `src/cleverly`, `pyproject.toml` and dependency changes. A failing `git diff` writes `run=false`. That is a silent skip. The job sets no `timeout-minutes`. | `.github/workflows/ci.yml:99-113` | Add `src/cleverly/**` and `pyproject.toml` to the paths. Fail the step when `git diff` exits non-zero. Set `timeout-minutes`. |
| M4 | MEDIUM | plan coverage | Rev 2 section 3.1 requires `RM39b2-inventory.md`. The file does not exist. | `/home/claude/cleverly-beta-plans/` has no such file. | Produce the inventory, or record in the PR why rev 3 removed it. |
| M5 | MEDIUM | primary bound | The primary bound 0.01 is sound. The raise refusal exists, and the claims quote the applied bound (`tests/studies/evidence/claims.py:571-583`). Rev 3 L8 had deferred this decision. The owner confirmed only the property bound. | commit `8ed5e1f2` | Record the owner acknowledgement in the PR. State the primary cost per R in the docs. |
| L1 | LOW | docs | The runtime statements conflict: 4,700 CPU-seconds and about 20 minutes against about 40 minutes and 4,577 cases. | `tests/canonical/property_differential.py` docstring, the `ci.yml` job comment, the `test_method_evidence.py` docstring, `method-benchmarking.md` | Measure once. Use one figure in all four places. |
| L2 | LOW | docs | The docs say the bias S6 adds the zero-mean fill to the survivor mean. The code replaces the survivor mean with it. | `property_failures.py:1171` (`rung_options`) | Correct the docs. |
| L3 | LOW | docs | The docs give S13 the labels "range and support". The leg publishes "range" only, because `rmse_ratio_clause` sets no imputation. | `property_failures.py:1711` | Align the docs or the label. |
| L4 | LOW | failure mode | An undeclared pair group with more than one pair raises in `_pair_arms` at accounting time, after all fits. | `property_failures.py:1313`, `group_members` at 421 | Check the group shape at import time or in the fast tier. |
| L5 | LOW | ledger | When a not-accountable cell's complete case also fails, the red-cell ledger still names the accounting as the reason. | `tests/studies/evidence/red_cells.py` (`_property_fails_by`) | Read the complete-case verdict first. |
| L6 | LOW | failure mode | A cell left with fewer than 2 survivors crashes in `summarize` after the whole phase. It does not read `bound exceeded`. | `properties.py` (`require_accounted`), `regenerate.py` (`_property_artifacts`) | Gate on the survivor count before `summarize`. |
| L7 | LOW | tests | p30 checks soundness only (`slack >= worst`). Attainment holds by construction, but no test states it. The S12, S13 and S14 boxes enumerate diagonal corners only. A random sample of 10k covers the rest. | `tests/unit/test_property_failures.py` (`TestExactness`) | Add an attainment assertion. Enumerate the full corner product where it is small. |
| L8 | LOW | byte identity | The 7c claim holds against the pre-extraction dump (66 of 66). Against the committed bytes, 7 of 66 match. The 59 differences are float noise at 1e-16 to 3e-12, and `origin/main` shows the same noise. | `RM39b2-7c-bytes.log`, `RM39b2-identity.log` | State the comparison basis in the docs and the PR. |

### Call sites without draw= (H2)

| file:line |
| --- |
| `tests/studies/calibration_slope_warning_properties.py:148` |
| `tests/studies/clustered_crossfit_ltmle_properties.py:294` |
| `tests/studies/clustered_tmle_properties.py:149` |
| `tests/studies/clustered_unequal_properties.py:359` |
| `tests/studies/composite_drtmle_properties.py:602` |
| `tests/studies/deterministic_regime_properties.py:249` |
| `tests/studies/known_mechanism_drtmle_properties.py:95` |
| `tests/studies/known_mechanism_properties.py:361` |
| `tests/studies/known_node_mechanisms_properties.py:111` |
| `tests/studies/learned_weighted_tmle_properties.py:229` |
| `tests/studies/ltmle_competing_crossfit_properties.py:163` |
| `tests/studies/ltmle_competing_properties.py:413` |
| `tests/studies/ltmle_crossfit_properties.py:550` |
| `tests/studies/ltmle_properties.py:401` |
| `tests/studies/ltmle_survival_crossfit_properties.py:576` |
| `tests/studies/ltmle_survival_properties.py:405` |
| `tests/studies/multi_arm_mar_drtmle_properties.py:464` |
| `tests/studies/omitted_variable_bound_properties.py:132` |
| `tests/studies/repeated_crossfit_properties.py:210` |
| `tests/studies/shift_policy_properties.py:308` |
| `tests/studies/stochastic_regime_properties.py:202` |
| `tests/studies/weighted_tmle_properties.py:280` |
| `tests/studies/evidence/property_verdicts.py:907` |

### Per-subject unbound pairs (M1)

The reviewer ran the differential and clause binding for each of the 71 subjects. 61 subjects loaded.
10 subjects failed to import, because another session edited the worktree during the run (see the
note on the worktree state). The run found no differential disagreement in the 61 subjects.

In 34 of the 61 subjects, the subject uses a (family, clause) pair that it does not bind itself. The
run found 58 such pairs. The table groups them by pair. The last column names the subject that binds
the pair in the committed `tests/canonical/clause-bindings.csv`.

| family | clause | subjects that use it unbound | bound by |
| --- | --- | --- | --- |
| interval_calibration | efficiency empirical in efficiency band | 25 | canonical-stratified-drtmle |
| root_n_and_efficiency | coverage resolves | 24 | policy-point-mtp |
| weight_necessity | bias discriminated | weighted-tmle | weighted-ltmle-crossfit |
| learner_weight_necessity | bias discriminated | learned-weighted-tmle | weighted-ltmle-crossfit |
| generated_design | coverage in calibration band | canonical-multi-arm-ctmle-oat | canonical-ctmle-oat |
| corrected_mar_inference | bias discriminated | composite-missing-drtmle | mar-drtmle |
| interval_calibration | coverage in calibration band | composite-missing-drtmle | stacked-mar-natural-course-cvtmle |
| robustness_contract | bias discriminated | ctmle-oat-per-arm-strata-missing | canonical-multi-arm-ctmle-oat |
| clustered_inference | coverage gain | longitudinal_incremental_dropout_properties | clustered-tmle |
| interval_calibration | efficiency reported in efficiency band | longitudinal_incremental_properties | point-treatment-survival-policies |
| sequential_double_robustness | P_D large-size bias bound under the small | longitudinal-sdr | longitudinal_sdr_properties (the same module under its synthetic name) |

The two largest rows matter most. The efficiency band and the coverage resolution are per-module
parameters. One study binds each of them for 25 and 24 other subjects.

### Worktree state during the review

Another session edited the worktree while this review ran. `git status` shows 28 modified files. The
edits appear to address H1 (`property_failures.raised_after_failures`, `PROPERTY_BOUND_KEY`) and H2
(`draw=` and `splat_draw` in the study modules). This review judges the committed `HEAD` `8ed5e1f2`.
At `HEAD`, 23 study call sites still lack `draw=`, and no property raise refusal exists. The review
does not judge the uncommitted edits. Re-review them when they are committed.

## Finding details

### H1. No property-bound raise refusal

- Scenario: a regeneration records property failures above 0.01. The author raises
  `FAILURE_BOUND` to 0.02 and regenerates. The fast-tier equality between the constant and the manifest
  key forces a rerun. The rerun writes the new key and the cell passes. Nothing records that the bound
  rose after the failures were seen.
- The primary phase refuses the same move (`regenerate.py:1222`, `failures.raised_after_failures`).
- Remediation: mirror `raised_after_failures` for `property_failure_bound`. Compare the committed
  failure rows with the committed key. Refuse in `_property_failure_bound`, and test it.

### H2. Draw not separated in 23 call sites

- `fit_properties` records an exception from the fit body as a fitting failure. Without `draw=`, a
  sampler exception is recorded in the same way.
- Scenario: a law sampler fails in one region of the parameter space, for example an empty stratum.
  The failure enters accounting as a fitting failure. The range fill then judges the cell over the
  survivors. The fill can hide a broken region of the data-generating law.
- `_witness_values` returns NaN with `DRAW_NOT_SEPARABLE` for these sites. So `PROPERTY_WITNESS` also
  reports nothing there.
- F5 and D3'f allow a deviation only when it is declared per module with a reason. No such list exists.

### M1. Binding aggregated across studies

- Many clauses carry per-module parameters, for example an efficiency band, a necessity threshold or
  `both_wrong_floor`. A wrong parameter in one module leaves its clause non-decisive there.
- The committed binding still reads "bound" when another study binds the same (family, clause) name.
- The per-subject table shows 58 such pairs in 34 of the 61 subjects checked.

### M3. CI job trigger

- `summarize_replications` lives in `src/cleverly`. A change there can move every property verdict.
  The trigger does not watch it.
- On a `pull_request`, an error in `git diff origin/<base>...HEAD`, for example a shallow fetch,
  takes the `run=false` branch. The job then reports success with every step skipped.

## Verified areas

| area | check | result |
| --- | --- | --- |
| no rescue | `correct_properties` (`property_failures.py:2571`) only writes False | holds |
| gate order | `_gate` at 2206: bound exceeded, then worst case, then complete case | holds |
| not-accountable path | `_account_row` at 2265 sets the gate False | holds |
| rule precedence | `rule_for` reads `PROPERTY_RULES` before `FAMILY_RULES` | holds |
| group key | `group_members` at 421: an undeclared pair or family group is the whole family, diagnostics excluded | holds. See L4. |
| k=0 reproduction | all 71 subjects, all clause types, reviewer script | no mismatch |
| mutation controls | S6, S12, S13 and S14 mutation plugins against p30 | p30 fails under each |
| S15 mutation | `_s15_violations(5, 3, equal_fill=False)` | fails as intended |
| cells without their own row | `root_n_rate`, contraction `rate_` rows, one_wrong growth rows | `sources()` handles each |
| differential | 61 of 71 subjects, reviewer run | no disagreement |
| claims change | no study on `origin/main` declares `failure_bound`; committed manifests carry no bound key | no committed claim moves |
| identity | `RM39b2-identity.log` | all identical |
| docs prose | `python -m tests.prose` | 24 passed. The diff has no em dash. |
| roadmap | no RM39 row. The link to `2a8ad955` resolves on `origin/main`. | holds |
| `--skip-properties` | copies the committed failure files and carries the committed key or its absence | holds |

## Not checked in depth

| item | reason |
| --- | --- |
| differential and binding for 10 of 71 subjects | import failed against the concurrently edited worktree |
| `clustered_few_cluster` per-fit details | light read only |
| AST verdict-writer check | light read only |
| `longitudinal_sdr` `DERIVED_CELLS` | light read only |
