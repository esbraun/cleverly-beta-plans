# RM42b plan: support rows and the experimental label (rev 1)

Row: TRACKER row 17b, milestone B0. Roadmap: `docs/roadmap.md` "RM42. Experimental status and
support rows" (line 520) and "Classify the analysis and its inference" (line 380). Code read at
cleverly-tmle `5a8b31c` (origin/main, after RM42a #303). Branch `claude/project-thread-3qebl2` in
both repos. Carries `RM42-plan.md` section 9 and the findings B1-B4, M1-M4, M9, m4-m6, m9, m11 of
`RM42-plan-review.md` and m-d of `RM42-plan-review-rev2.md`.

## 0. Owner decisions this plan implements

| date | decision | effect here |
| --- | --- | --- |
| 2026-10-15 14:07 | No `experimental=` opt-in and no gate. Every result marks what is experimental, in metadata and in printed output. A fit that withholds its interval today shows it, labelled experimental, wherever an interval can be computed. Where none can be computed, the estimate stays point-only with its reason. The support registry and the classifier stay and decide the label. Keep the user surface minimal: one label field and one printed marker | supersedes Q1 (opt-in required) and the M1 default. No gate refusal, no opt-in keyword, no opt-in inheritance. Reclassification at refit and retarget stays (section 3.5) |
| 2026-10-15 14:08 | "This should shift existing refusals to this new framework" | section 4: every refusal and every withholding status is classified A (moves to the label) or B (stays a refusal) |
| B4 (open) | the red-cell disposition table goes to Eric with the phase-1 count before phase 2 ships | section 6 |

Superseded parts of `RM42-plan.md` section 9: 9.1 measures flips, not refusals; 9.3 bullet 3 drops
the opt-in and the `INFERENCE_GAP` refit refusal; 9.4 Q1 and M1 are void; the B4 dispositions are
"supported with a stated limit" and "experimental" (section 6).

## 1. Scope

In scope:

| part | ships |
| --- | --- |
| (a) the label | `Support`, a frozen record on every `ParameterEstimate`, `BootstrapSummary` and `SimultaneousBands`: `label` is `"supported"` or `"experimental"`, with the reason, the evidence (study slugs or roadmap id) and the stated limits. One printed marker, the word `experimental` |
| (c) support rows | `src/cleverly/_support.py`: explicit rows of axis values, pinned options, exact learner classes where a row needs them, per-factor known-mechanism qualifier, and an exemption list for studies outside the key |
| the classifier | runs at every fit, refit and retarget entry; never raises |
| shown intervals | the withholding statuses of group "shown" (section 3.3) supply their interval with the experimental label; unlicensed bootstraps and unbuilt bands follow (3.4) |
| the refusal shift | group-A refusals (section 4) return a labelled result instead of raising |
| (d) persistence | the label, the support key, the engine key and the stated assumptions survive `save()` and `load()` |
| B4 | the disposition table of every red positive cell (section 6) |

Out of scope: new studies; any change to an estimator's arithmetic; a new status that changes a
number; X58's predicate (X58 adds its own row after this merges); the four statuses and the
group-A candidates flagged in section 10 until Eric decides; any roadmap id (section 10, Q5).

## 2. Inventory (verified at 5a8b31c)

### 2.1 Fit, refit and retarget entry points

| entry | file:line | classification action |
| --- | --- | --- |
| `TMLE.fit` (and `DRTMLE`, `CTMLE`, which inherit it) | `estimators/tmle.py:1126`, single result `:1216`, intermediate levels `:1235`, `:1240` | classify in `_fit_single` |
| `TMLE._fit_single` | `tmle.py:1651`; preflight `:1677`; status stamp in `_retarget_detailed` | classify after `_preflight_fit_configuration`, before any learner; pass the `Support` down |
| `TMLE.refit` | `tmle.py:1278-1350` (calls `_fit_single`) | reclassifies on the refit data |
| `TMLE.retarget` / `_retarget_detailed` | `tmle.py:3593`, `:3629`; stamp `status = self._inference_status(prepared)` near `:3891`, `stamp_inference` after it | public `retarget` reclassifies for its estimand set; `_fit_single` and the bootstrap pass the parent `Support` |
| `CTMLE._retarget_detailed` | `estimators/ctmle.py:2236-2249` | forwards the `support=` keyword |
| point bootstrap replicate | `tmle.py:4910` `_bootstrap_point_estimates`, which calls `self.retarget` at `:4946` | calls `_retarget_detailed(..., support=parent)`; never reclassifies |
| point bootstrap attach | `tmle.py:1801-1814` (`run_bootstrap`, `attach_bootstrap(..., inferential=self._bootstrap_inferential(data))`) | the bootstrap `Support` replaces `inferential` |
| point band | `tmle.py:1786-1799` (`simultaneous_bands`) | band `Support` |
| status hooks | `tmle.py:747`, `drtmle.py:563`, `ctmle.py:1216`; bootstrap hooks `tmle.py:779`, `drtmle.py:596`, `ctmle.py:1273` | unchanged; they keep describing the curve |
| `_SequentialEstimator.fit` (LTMLE, SDR, IPSI, `SequentialGComputation`, `SequentialIPW`) | `longitudinal/estimator.py:3825`; config `:4099`; status `:4143`; result `:4166`; bootstrap `:4186-4203`; `IPSI.fit` `:5176` → `:5205` | classify before the first mechanism fit |
| longitudinal bootstrap replicate | `_replicate_estimator` `:4206`, `_bootstrap_estimates` `:4220` → `.fit(data)` `:4236` | the replicate copy carries the parent `Support` in a private attribute and skips the classifier |
| longitudinal truncation replay | `_refit_bound` `:5941`, status `:5999` | reuses `result.support`; the replay must equal the fit (`_fitted_replay_matches` `:6059`) |
| longitudinal bands | `:4440-4453` | band `Support` |
| functional wrappers | `ltmle` `:6298`, `sdr` `:6330`, `ipsi` `:6362`, `gcomp` `:6394`, `ipw` `:6426`; `tmle()` `estimators/tmle.py:5213` | none: they call `fit` |
| `CausalStudy` | `study.py:3998` (point), `:4165` (longitudinal) | none: they call `fit` |
| refit callers | `validation/refute.py:1696`, `:2136`, `:2255`; `sensitivity/omitted_variable.py:1859`; `sensitivity/simulated_confounding.py:990`; `variable_importance.py:283` (`fit`) | reclassify through `refit` or `fit` |
| retarget callers | `sensitivity/_derived.py:36` (RR on a fit that may not have asked for it); `sensitivity/positivity.py:1664` (truncation sweep) | reclassify through `retarget` |
| post-fit derived estimates | `TMLEResult.contrast` `base.py:946`, `ratio` `:1023`, `covariance` `:902`; `LongitudinalResult.contrast` `estimator.py:1607`, `ratio` `:1689`, `rmst` `:1896`, `rmtl` `:2000`, `incidence_total` `:2195`; `smooth_contrast` `inference/results.py:183` | the derived estimate takes `combine_support(inputs)` (3.2) plus its own family check |

Runners subclass estimators (`FixedFoldDRTMLE` `tests/studies/canonical_drtmle.py:219`,
`canonical_multi_arm_drtmle.py:169`, `FixedFoldTMLE` `fold_targeted_cvtmle.py:126`,
`FoldPolicyTMLE` `bounded_cv_laws.py:1037`, `ValidationRowRule` `_learned_rule_law.py:164`,
`FirstNodeStratifiedLTMLE` `ltmle_crossfit_properties.py:250`). The engine axis is therefore read
from `_assessment_method` and the estimator's options, never from `type(estimator)`.

### 2.2 Status consumers (review B1, current lines)

Every site below reads `supplies_inference`, `status_record`, `precedent_status` or
`NON_INFERENTIAL`. Each must be routed in commit group G3 (section 8).

| area | sites |
| --- | --- |
| leaf | `_inference_status.py:405` `supplies_inference`, `:427` `status_record`, `:448-478` `precedent_status` (filters with `not supplies_inference` at `:472`, which drops any status that shows an interval) |
| estimate | `inference/influence.py:210` `spread_name`, `:237` `bootstrap_column`, `:250-272` `bootstrap_is_diagnostic`, `:275-310` `bootstrap_line`, `:439-469` `stamp_inference`, `:756-762` property, `:790`, `:794-905` guarded accessors, `:934-976` `to_dict` (docstring promise `:947-948`, branch `:956`), `:977-990` `__repr__`, `:1132` `make_estimate` |
| composition | `inference/results.py:103-136` `inference_status`/`reported_status`, `:453` `licensed` in `with_derived_bootstrap`; `inference/multiplier.py:141`, `:449`, `:469`, `:476` |
| point result | `estimators/base.py:409` `CVTargeting.std_error`, `:456-468` `CVTargeting.to_frame`, `:486-530` `CVTargeting.summary`, `:831` `inference_status`, `:1342` `to_frame`, `:1488-1653` `summary` (`:1558-1563`, band lines `:1650`, `:1653`) |
| longitudinal result | `longitudinal/estimator.py:2245-2290` `incidence_total`, `:2453-2525` `curve`, `:2639-2672` `summary`, `:3232-3296` `_inference_status`, `:3317` `_reference_df`, `:3415-3449` `_parameter_status` and its warning, `:4440-4445` bands |
| validation | `validation/simulation.py:397`, `:437-439` (orders counts by `[*NON_INFERENTIAL, "influence_curve"]`), `:461-464`, `:531`; `validation/score.py:457`, `:467-468`; `validation/nuisance.py:653`, `:665` |
| derived outputs | `variable_importance.py:112`, `:274`; `sensitivity/omitted_variable.py:1160-1173`, `:1245`, `:1966`; `sensitivity/evalue.py:124`, `:498-501`; `sensitivity/missingness.py:657`; `assessment.py:3106-3117`, `:4203-4212`; `study.py:2015-2020` |
| refusal text | `exceptions.py:245-292` `inference_refusal`, `refuse_inference`; `data/weighting.py:632` |
| tests that pin today's contract | `tests/unit/test_inference_status_registry.py:102` (every record withholds all three accessors), `:108` (anchor), `:147-165` (order); `tests/unit/_inference_status_support.py:280` `assert_round_trips`; `test_inference_status_reach.py:111-150` |

### 2.3 Bootstrap and band producers

| object | file:line | today |
| --- | --- | --- |
| `BootstrapSummary` | `inference/influence.py:994-1030`, field `inferential` | names the columns diagnostic when `False` |
| point licence | `tmle.py:479` `POINT_BOOTSTRAP_INFERENTIAL = True`; `tmle.py:803` in sample only; `drtmle.py:596` and `ctmle.py:1273` always `False` | |
| longitudinal licence | `longitudinal/estimator.py:661` `LICENSED_BOOTSTRAP_DESIGNS`, `bootstrap_design_kind` `:5888`, attach `:4201-4203` | |
| derived bootstrap | `inference/results.py:457` `with_derived_bootstrap`, `:601` `attach_bootstrap` | |
| `SimultaneousBands` | `inference/multiplier.py:176`; builder `:407-527`; point `tmle.py:1791`; longitudinal `:4453`; study `study.py:2020` | skipped at a withholding status, a t reference (`:141`), or repeats (`tmle.py:1512`, `:1784`) |

### 2.4 Configuration records and persistence

| record | file:line | gap |
| --- | --- | --- |
| `TMLEConfig` | `estimators/base.py:124-190` | no engine, strategy, guard, reduction or `multiplier_kind` (inventory 2.1) |
| `TMLEResult` | `base.py:546-680` | no support field |
| `LongitudinalConfig` | `longitudinal/estimator.py:1133-1200`; `estimator` field, `known_factors` (`_known_factors` `:1118`) | no engine options, no support |
| `ParameterEstimate` | `inference/influence.py:538-560` (`inference` field) | no support field |
| save | `estimators/serialize.py:52-68` pickles the whole result | none needed beyond the new fields |

### 2.5 Studies the rows must map onto

71 registered studies (`registered()` in `tests/studies/evidence/registry.py`), each with
`runner_module` and `properties_module` (fields at `registry.py:195-198`). The 71 slugs and modules
are listed by the command in appendix A.1. Since the inventory (`_rm42/support-inventory.md`, 68
studies at bb7a0ce), three were added: `canonical-ctmle-sequences`,
`full-refit-bootstrap-and-derived-contrasts` and `default-simultaneous-bands` are now registered with
these slugs. The inventory's row table (its section 3, rows T01-T34, D01-D10, C01-C08, G01-G26) is
the starting draft. Review B3 found three of its rows wrong (T01 continuous outcome has no
`q_bounds`; T29 is 7 scenarios, not a product; T33 needs the known-mechanism qualifier), so every
row is rebuilt from runner metadata in G2.

Studies outside the key (m5): `omitted-variable-bound-se` (a bound's standard error),
`calibration-slope-warning` (a warning rule), `learned-rule-cvtmle-boundary` (reporting only, no
property cells). They go on `EXEMPT_STUDIES` with a reason each.

## 3. Design

### 3.1 The label

```python
# src/cleverly/_support.py (leaf: stdlib, _refusal, _inference_status only)
SupportLabel = Literal["supported", "experimental"]

@dataclass(frozen=True)
class Support:
    label: SupportLabel
    reason: str                     # one or more whole sentences
    evidence: tuple[str, ...]       # study slugs when supported; roadmap ids when experimental
    row: str | None = None          # the support row id, e.g. "T02"; None when experimental
    limits: tuple[str, ...] = ()    # stated limits from the B4 table and the row note
```

Rules:
1. `ParameterEstimate` gains `support: Support = UNCLASSIFIED`. `UNCLASSIFIED` is a module
   constant, label `"experimental"`, reason "This estimate was built outside a classified fit."
   An estimate built by hand is never labelled supported by default.
2. One printed marker. `__repr__` appends ` [experimental]`. `summary()` adds one column,
   `support`, only when an estimate is experimental, and prints one note per distinct reason under
   the table, headed `experimental:`. A summary of an all-supported fit is byte-identical to today,
   so the notebooks with pinned outputs move only where a fit is experimental.
3. Metadata: `to_dict()` adds `support` (the label) on every row, and `support_reason` and
   `support_evidence` (a `;`-joined string) when the label is `"experimental"`. `to_frame`,
   `curve`, `incidence_total` and `CVTargeting.to_frame` take the same columns from `to_dict`.
4. No constructor keyword, no method field, no `Inference` option. The label is an output only.

The `inference` status field stays. It says why the curve may differ from the estimator's
influence curve. It is no longer the carrier of "is this an interval". The roadmap text "a new
record in `cleverly._inference_status` ... not a second status field" changes to "a `Support`
record on each estimate" (section 7; Eric's 14:07 decision replaces that design).

### 3.2 Status records and the `to_dict` contract (B1 restated)

1. Rename `NON_INFERENTIAL` to `STATUS_RECORDS`. `StatusRecord` gains
   `interval: Literal["shown", "withheld"]` and `reopened_by: str | None` (m11: the anchor test
   reads only records with a value).
2. `supplies_inference(status)` returns `status == "influence_curve" or
   STATUS_RECORDS[status].interval == "shown"`. A new `is_labelled(status)` returns
   `status != "influence_curve"`.
3. `precedent_status` iterates `STATUS_RECORDS` and filters `!= "influence_curve"` (review B1
   step 2). Today's filter at `:472` would drop a shown status.
4. `to_dict`: `std_err`, `ci_lower`, `ci_upper`, `p_value` are present if and only if the status
   supplies inference. `inference` is present if and only if `is_labelled`. `support` is always
   present. The docstring at `influence.py:947-948` and `inference.md:97-99` change to this
   wording.
5. Every site of 2.2 that prints `status_record(status).reason` under `not supplies_inference`
   prints it under `is_labelled` instead, and prints the interval under `supplies_inference`.
   `validation/simulation.py:439` orders by `[*STATUS_RECORDS, "influence_curve"]`.
6. `combine_support(supports)`: equal records stay; any experimental input makes the result
   experimental with the union of reasons and evidence; two different supported rows give
   experimental with the reason "This estimate combines estimates of two support rows." A
   derived estimate (contrast, ratio, rmst, rmtl, totals, bands) takes it.

### 3.3 Which statuses show an interval

Every withholding status keeps a plug-in curve with a finite variance: `plugin_std_error` and
`plugin_interval` use the same bodies as `std_error` and `ci` (`influence.py:654-680`). So an
interval can be computed for each. The grouping below follows the 14:07 rule: shown unless the
computed interval is known to mislead, in which case it stays withheld until Eric decides
(section 10, Q1).

| status | record | computable | evidence on the interval | default in this plan |
| --- | --- | --- | --- | --- |
| `estimated_weight_plugin` | `_inference_status.py:256-289` | yes, fixed-weight curve | unvalidated; X50 reads it as conditional on the weights | **shown**, experimental, evidence `X50` |
| `few_cluster_plugin`, 3 to floor-1 clusters | `:319-351` | yes, with `t(J - 2)` | unmeasured below 10 (point) and 20 (longitudinal) clusters; Nugent et al. (2024) recommend `t(J - 2)` at any count | **shown**, experimental, evidence `X54` |
| `few_cluster_plugin`, 1 or 2 clusters | same | no: `J - 2 <= 0` degrees of freedom | none | **point-only**: split into a new status `no_cluster_variance_plugin` (withheld, `reopened_by="F28"`), set in `cluster_inference_status` (`inference/cluster.py:622-626`) |
| `working_mechanism_plugin` | `:195-223` | yes | F18: multi-arm SE ratio 0.8987 to 0.9862, sharp-null rejection 0.0625 and 0.0700 (red cells) | withheld, flagged Q1 |
| `generated_design_plugin` | `:224-255` | yes | F19: SE 8 to 24 percent too small, flat in n (`ctmle-oat-per-arm`) | withheld, flagged Q1 |
| `adaptive_baseline_plugin` | `:290-318` | yes | F35: first-order bias of the order of the learner error; no root-n argument | withheld, flagged Q1 |
| `constant_node_plugin` | `:352-384` | yes | X54: the node term is identically zero, so the SE omits a positive variance by construction | withheld, flagged Q1 |

Point-only also holds for any estimate whose variance is not finite (`_plugin_std_error`
returns `nan`, `influence.py:661-662`): its accessors raise with the existing reason of its status.

A shown status takes the label `experimental` with the record's `reason` as the label reason. Its
`plugin_*` accessors stay, since `tests/studies/evidence/schema.py:46-76` reads every study through
them.

### 3.4 Bootstraps and bands

| quantity | today | after |
| --- | --- | --- |
| licensed bootstrap (a row lists the kind `bootstrap`) | inferential names | inferential names, label `supported` |
| unlicensed bootstrap at a status that supplies inference | diagnostic names (`UNLICENSED_BOOTSTRAP_NOTE`, `influence.py:244`) | inferential names, label `experimental`, reason from the B4 entry or "No registered study measures this bootstrap." |
| bootstrap of an estimate with a t reference | diagnostic (`T_REFERENCE_BOOTSTRAP_NOTE`) | shown, experimental, evidence `X54` |
| bootstrap of a C-TMLE fit (`ctmle.py:1273`) | diagnostic | stays diagnostic: Q2 (a bootstrap of a superefficient or selected estimator) |
| bootstrap at a withheld status | diagnostic | unchanged |
| band at a status that supplies inference, shape not in a row | built, unlabelled | built, label `experimental` |
| band at a shown status | skipped (`NO_SIMULTANEOUS_BANDS`) | built from the plug-in curves, experimental |
| band with a t reference (`multiplier.py:141`, F28) | skipped | stays skipped: Q3 (no t-calibrated construction) |
| band after repeats (`tmle.py:1512`, `:1784`) | refused | stays refused: Q3 (the draws use the central-draw curve, not the median estimator's) |

`BootstrapSummary.inferential` is removed and replaced by `support: Support`.
`bootstrap_is_diagnostic` becomes `estimate is withheld or summary.support is DIAGNOSTIC`, where
`DIAGNOSTIC` is a third module constant used only for the C-TMLE case. `SimultaneousBands` gains
`support`. `with_derived_bootstrap` (`results.py:453`) combines with `combine_support`.

### 3.5 The registry, the key and the classifier

Key, read from the estimator and the prepared data before any learner (it reads nothing fitted):

| axis | point source | longitudinal source |
| --- | --- | --- |
| engine | `_assessment_method`; `CTMLE.strategy`, `oat_design` | `LongitudinalConfig.estimator` values: `tmle`, `sdr`, `ipsi`, baselines |
| family | parameter axis and estimand names (inventory 2.2, P1-P15) | L1-L10 from regimens, `outcome_names`, `causes`, `held_treatment`, `msm` |
| outcome | `data.family`, `q_bounds is None` | `family`, event process |
| treatment | binary, `len(treatment_levels)` arms, `is_continuous_treatment` | node levels |
| weighting | none, fixed, estimated (`data.weight_spec.estimated`) | same |
| splitting | in sample, stacked, fold-evaluated, fold-targeted stitched, fold-targeted fold-evaluated, repeated (`cross_fit`, `targeting_scheme`, `cv_evaluation`, `repeats`, `split_plan`) | in sample, cross-fitted (`n_folds`) |
| dependence | iid; clustered `>= 40`; `t` band (floor to 39); below floor | same, floor 20 |
| qualifiers | strata; known mechanism; reference arm | known factors as a frozenset of factor names (m6: `#62` estimates censoring and declares treatment) |
| options (B2) | `DRTMLE.guard`, `reduction`, `reduced_crossfit`, `update_order`, `randomized`; `multiplier_kind`; `fluctuation`, `targeting`, `target_weights`; C-TMLE `strategy`, `oat_design` | `multiplier_kind`; X22 and X33 options when they merge |
| learners | `type(learner)` of each nuisance, compared with `is` | same |

```python
@dataclass(frozen=True)
class SupportRow:
    id: str
    key: SupportKey                    # one explicit tuple; no wildcards
    kinds: frozenset[str]              # subset of {"wald", "wald_t", "band", "bootstrap", "derived"}
    evidence: tuple[str, ...]          # registered slugs
    cells: tuple[str, ...]             # the property cells or truth rows that license each kind
    learners: Mapping[str, type] | None = None   # exact classes; None admits any learner
    limits: tuple[str, ...] = ()
```

- `ROWS` is a tuple of rows. A helper `rows_over(base, axis, values)` may expand one axis only when
  each value is a run cell of the evidence study. The B3 test enforces that.
- `OPTION_ALLOWLIST` lists the options that do not enter the key, each with its citation: the
  learner choice (except where a row sets `learners`), a numeric `g_bounds`, `n_folds`,
  `learner_folds`, `random_state`, `n_jobs`, `run_id`. The support page prints it.
- `FAMILY_THEORY` maps each target family to its exact-law or theory row in
  `docs/technical-reference/evidence.md` (m4). A family without an entry classifies experimental
  with the reason "No exact-law or theory row covers this target." The test in 5.1 fails if the
  classifier can emit such a family, so the case is visible before merge.
- `classify(estimator, data, estimands) -> Support`: build the key; find the rows whose key
  equals it and whose `learners` match; none → experimental with the reason "No registered study
  covers this configuration. Nearest row: <id> (<study>), differing on <axes>." and evidence `()`
  (Q5); one → supported with that row; more than one → a package defect (`RuntimeError`, which
  the row test makes impossible).
- Mixed-family fit (m9): the key holds every requested family; it matches a row only when the row
  covers all of them. The support page states this.
- Group-A conditions (section 4) and shown statuses add to the result: the final `Support` is
  `combine_support([row_support, *condition_supports, status_support])`.

Refit and retarget (M4 without the opt-in): `refit`, `variable_importance` and the refutation and
sensitivity refits classify the refit data afresh, so a refit that crosses a cluster threshold or
drops a covariate takes its own label. `retarget` classifies its own estimand set; the
`_derived.py:36` risk-ratio retarget on a clustered stacked fit is the witness (row T09 covers P1
only). Bootstrap replicates and `_refit_bound` reuse the parent label and never classify.

The classifier never raises a `CapabilityError`. No `INFERENCE_GAP` refusal is added.

### 3.6 Persistence (9.5)

`TMLEConfig` gains `engine: str`, `engine_options: tuple[tuple[str, Any], ...]` and
`support_key: SupportKey`; `LongitudinalConfig` gains `engine_options` and `support_key`.
`TMLEResult` and `LongitudinalResult` gain a `support` property (`combine_support` over the
estimates). The `Support.limits` hold the stated assumptions of the row (the roadmap's "inference
assumptions"). No migration code (CLAUDE.md "Compatibility"): an old artifact loads with the
`VersionMismatchWarning` and without these fields.

### 3.7 Phase-1 measurement switch

`_support.py` reads `CLEVERLY_SUPPORT_RECORD` (a directory) at each classification. When set, it
appends one JSON line per classification to `<dir>/<pid>.jsonl`: the key, the label, the row, the
status today, `would_show` (the status moves to shown), the bootstrap and band outcomes today and
after, `PYTEST_CURRENT_TEST`, the first stack frame under `tests/` or `docs/`, and
`sys.argv[0]`. In phase 1 the classifier only records: no label is stamped and no status moves.
The switch stays after phase 2 for later measurements; it never changes an output.

## 4. The refusal shift

AST count at 5a8b31c (appendix A.2): 442 constructions with a literal code: 182
`INVALID_DECLARATION`, 170 `IMPLEMENTATION_GAP`, 48 `API_REDIRECTION`, 29 `DIFFERENT_ESTIMAND`, 13
`INFERENCE_GAP`.

### 4.1 Rule

| class | condition | after |
| --- | --- | --- |
| A | the code already computes the requested quantity, and the refusal exists only because the path is unvalidated or has no evidence | returns the result, label `experimental`, reason = the old `Refusal.condition`, evidence = its `roadmap` id |
| A, flagged | as A, but the computed quantity is known to be wrong or misleading | stays a refusal until Eric decides (section 10, Q4) |
| B | `INVALID_DECLARATION`, `DIFFERENT_ESTIMAND` (CLAUDE.md: never answer a different estimand silently), `API_REDIRECTION`, or an `IMPLEMENTATION_GAP` with no code path that computes anything | unchanged |

All 182 + 29 + 48 = 259 sites of the first three codes are B with no further review. Mechanism for
an A site: the `raise CapabilityError(...)` becomes `conditions.append(Refusal(...))` in the same
preflight, which returns the tuple. The record keeps its code and roadmap id, so
`tests/unit/test_refusal_codes.py` (every `IMPLEMENTATION_GAP` names a heading, `GAP_CODES` at
`:193`) still reads it. A capability row whose predicate returns that `Refusal`
(`MethodAvailability`, `AssessmentCapability`) reports available-and-experimental: the predicate
returns `None` for availability and the row gains `experimental: Refusal | None`.

### 4.2 Classification (the 183 gap sites, grouped)

"Probe" means: in G6, before moving a site, the implementer deletes the guard on a scratch branch,
fits the exact-law fixture of the nearest test, and records in `RM42b-progress.md` that the fit
runs and that its curve has mean zero at the truth. A site that fails the probe is B.

| sites (file:line under `src/cleverly/`) | code, roadmap | today | class | after |
| --- | --- | --- | --- | --- |
| `estimators/tmle.py:2138`, `:2145`, `:2152`, `:2176`, `:2214`, `:2222`, `:2353`, `:2360`, `:2367`, `:2385`, `:2392` (MAR contract options: linear, one-step, weighted fluctuation, ATT/ATC, weights, clusters) | IMPL, X60 | refused before folds | A, probe | labelled fit |
| `tmle.py:2159`, `:2192`, `:2200`, `:2207`, `:2230`, `:2325`, `:2332`, `:2339`, `:2346`, `:2407` (MAR contract: fold-evaluated, supplied plan, repeats, fold targeting, strata, binary outcome) | IMPL, X53 | refused | A, probe; `:2207` flagged Q4 (fold-specific targeting with missing outcomes has no interval result and reuses training rows) | labelled fit |
| `tmle.py:2024` | IMPL, X53 | refused | B (no code path, verify by reading) | unchanged |
| `tmle.py:1498` strata with `cv_evaluation` (X28); `:1489` strata with fold targeting, `:1555` `cv_evaluation` targets, `:967` fold targeting with incremental (X61); `:1540`, `:2399` intermediate with targets (X60) | IMPL | refused | B: each text names a missing construction (stratum shares, fold averages, both equations per fold) | unchanged |
| `tmle.py:2237` (F2), `:2376` (X55): bootstrap on the MAR contracts | INFE | refused | A | labelled bootstrap |
| `interventions/learned.py:569` learned-rule bootstrap (F27) | INFE | refused | A, flagged Q4: a relearned rule is non-regular at exceptional laws, where the boundary study measures SE ratio 0.82 | unchanged until decided |
| `estimators/base.py:933` repeats `covariance()` | INFE | refused | B: no joint aggregation rule exists | unchanged |
| `tmle.py:1512`, `:1784` repeats band; `inference/multiplier.py:141` t band (F28); `:476` second-moment band | INFE | refused or skipped | B (3.4; Q3) | unchanged |
| `longitudinal/msm.py:165`, `:175` saved MSM without known functions | INFE | point kept, interval refused | A, flagged Q4: an estimated design omits a derivative term (roadmap Eligibility) | unchanged until decided |
| `sensitivity/evalue.py:125`, `omitted_variable.py:1164` (F26), `:1173` (status-driven) | INFE | refused at a withholding status | A by construction: they follow `supplies_inference`, so a shown status computes them, labelled with the status reason | labelled sensitivity output |
| `estimators/drtmle.py:1238` MAR DR-TMLE weight-tilted (X62); `:1229` cross-fitted MAR DR-TMLE (F21) | IMPL | refused | A, probe; `:1229` flagged Q4 (the theorem needs Donsker conditions the cross-fit does not give, and the code has no cross-fitted MAR route to probe) | labelled fit or unchanged |
| `estimators/ctmle.py:2347`, `study.py:3662` C-TMLE with clusters (F22) | IMPL | refused | A, flagged Q4: selection folds split clusters, so the selection is known to use dependent rows | unchanged until decided |
| `estimators/ctmle.py:1385`, `:1479`, `:636`, `:647`, `:659`, `:670`, `:2326`, `:2384`, `:2394`, `:2415`; `tmle.py:2126`, `:2316`; `composite.py:518`; `drtmle.py:774`, `:801`, `:1171`, `:1187`, `:1215`, `:1247`, `:1275`; `reduced.py:159`; `_nuisance.py:1596`, `:1608`, `:1666`; `methods.py:1027`, `:1139`; `study.py:3626`, `:3634`, `:3671`, `:3694`, `:3708` (F5, X51, X62, R1, none) | IMPL | refused | B: no composition is written (a collaborative score, a reduced regression, or a longitudinal derivation is missing) | unchanged |
| `composite.py:88` (X50), `:530` (X62), `:562`, `:570`, `:588`, `:658`, `:668` (F27, F33) | IMPL | refused | B | unchanged |
| `interventions/base.py:613`, `:723`; `interventions/policy.py:178` (X40), `:548`; `msm.py:324`, `:367`; `study.py:2832`, `:2880` (X64) | IMPL | refused | B: an estimated density, policy or design makes the curve omit a derivative term; the roadmap forbids that route | unchanged |
| `interventions/base.py:596`, `:675`; `tmle.py:496`, `:999`, `:1035`; `missingness.py:212`, `:234` (X57, X11) | IMPL | refused | B: a joint request with no construction | unchanged |
| `interventions/learned.py:119`, `:154`; `study.py:2913`, `:3296`; `sensitivity/_simulated_confounding_request.py:299`; `omitted_variable.py:461` (X11, F27) | IMPL | refused | B | unchanged |
| `longitudinal/estimator.py:238` baselines cross-fitted (F35); `longitudinal/data.py:469` (X31); `longitudinal/regimen.py:1363` (F33); `utils/bounds.py:154` (F33); `methods.py:108` (X32b); `interventions/incremental.py:155` (X43); `targeting.py:321`, `msm.py:467` (X10) | IMPL | refused | B: no code path | unchanged |
| `data/known_mechanism.py:72`, `data/validate.py:117`, `:511`, `targets/population_intervention.py:54` (X63); `learners/crossfit.py:199` (F32), `:1509`, `:1523` (F7) | IMPL | refused | B | unchanged |
| every sensitivity, E-value, refutation and simulated-confounding gap: `assessment.py:472`, `:654`, `:1555`, `:3919`; `sensitivity/_derived.py:74`, `:91`, `:101`, `:116`, `:124`, `:131`; `_parameters.py:132`; `evalue.py:78`, `:109`, `:402`, `:418`, `:480`, `:517`; `missingness.py:126`, `:146`, `:162`, `:182`, `:272`; `omitted_variable.py:176`, `:193`, `:204`, `:303`, `:407`, `:416`, `:479`, `:524`, `:1775`; `_simulated_confounding_*` (X47, X48, X66, F5 sites); `validation/refute.py:1475-1578`, `:1789`, `:1805` (F16, F34, X9, X47-X49, X65-X67) | IMPL | refused | B: each names a missing derivation or adapter | unchanged |

Total: about 22 A sites after the probes (11 X60, 9 X53, 2 bootstrap), 3 sensitivity sites that
move with the statuses, 5 flagged, and the rest B. Appendix A.2 regenerates the full list; G6
writes it into `RM42b-progress.md` with each probe result, and the count goes to Eric with the
phase-1 measurement.

### 4.3 Pages that change for the shift

`docs/technical-reference/scope-and-refusals.md`: "Missing-outcome natural-course contracts"
(`:171-252`) and "Missing-outcome arm-indexed contract" (`:253-327`) lose the A rows, which move to
a new table "Experimental compositions" on the support page; "Not written yet" (`:76`) keeps the B
rows; "How to read a refusal" (`:7-75`) states that an unvalidated composition now returns a
labelled result. `tests/unit/test_refusals.py` and `tests/unit/test_refusals_before_the_nuisance_fit.py`
lose the pre-fit tests of moved sites; each gains a labelled-result test (5.1).

## 5. Tests

### 5.1 New and changed tests

| component that can vanish | witness | mutation control |
| --- | --- | --- |
| the label at every surface (B1) | `tests/unit/test_support_label_reach.py`: an experimental point fit (default stacked `TMLE` on a `Static` regime, inventory U6) and an experimental longitudinal fit (in-sample `LTMLE`, 40 clusters, U17) show the marker in `repr`, `summary`, `to_dict`, `to_frame`, `curve`, `incidence_total`, a `CoverageStudy` summary, variable importance, an E-value row, an assessment item, the bootstrap line and the band header | monkeypatch `combine_support` to return its first input supported: the test must fail |
| a supported fit stays unmarked | the `canonical-tmle` runner configuration at n=200: `support.label == "supported"`, row `T01`, and `summary()` equals the text built with the label code removed | delete `T01` from `ROWS` in the test: the label becomes experimental |
| a shown status (3.3) | `estimated_weight_plugin` on `DRTMLE(guard=("Q","g"))` with `weights_estimated=True`: `ci` answers, equals `plugin_interval`, and the label reason is the record's reason | set the record's `interval` to `"withheld"`: `ci` raises |
| a point-only status | 2 clusters: `ci` raises with the `no_cluster_variance_plugin` reason | none needed: the raise is the witness |
| precedence | `precedent_status(("estimated_weight_plugin", "few_cluster_plugin"))` returns the earlier record; a shown status is not dropped | restore the `not supplies_inference` filter: fails |
| row keys (B2) | per option of `OPTION`-keyed axes: the canonical DR-TMLE configuration matches `D01`; with `reduction="bivariate"` it is experimental naming `reduction` | a per-option parametrized test, one case per pinned option |
| learner class (X58 request) | a row with `learners={"outcome": LinearRegression}` admits `LinearRegression()` and labels a subclass instance experimental | — |
| known-mechanism qualifier (m6) | `#62` shape: censoring estimated, treatment declared, matches `G21`; both declared does not | — |
| runner and cell mapping (B3) | `tests/unit/test_support_rows.py`: for each registered study, import its runner and property module, build every configuration the module declares (`CONFIGURATION`, `property_cells`) without fitting, classify it, and assert that it maps to a row whose `evidence` names that study, or that the study is in `EXEMPT_STUDIES`; and every row's evidence study, in the other direction, has a configuration that maps to it | a synthetic row whose evidence names another study: fails |
| families (m4) | every family the classifier can emit has a `FAMILY_THEORY` entry whose anchor exists in `evidence.md` | delete one entry: fails |
| refit and retarget (M4) | `_derived` RR retarget on a clustered stacked P1 fit is experimental while the fit is supported; a refute refit on a 12-cluster subset reclassifies; a bootstrap replicate never calls `classify` (counting patch) | make `_bootstrap_point_estimates` call `retarget`: the counter fails |
| group-A sites | per moved site: the fit runs, the label is experimental, the reason equals the old condition, `support.evidence` holds the old roadmap id; a counting learner proves no fit happened before the old refusal point in the B sites that remain | revert one site to a raise: its test fails |
| B4 table | 6.3 | 6.3 |
| persistence (3.6) | `assert_round_trips` (`_inference_status_support.py:280`) gains the label: an experimental point fit and an experimental longitudinal fit, saved and loaded, keep `support` on each estimate, the bootstrap and the band, and `config.support_key` | drop `support` from a loaded estimate: fails |

### 5.2 Tests that change

`test_inference_status_registry.py:102` (withholding is per record now), `:108` (only records with
`reopened_by`), `:133` page order; `test_inference_status_reach.py` (shown statuses supply their
accessors); `test_estimated_weight_status.py`, `test_cluster_status.py`,
`test_longitudinal_cluster_status.py` (the shown statuses); the bootstrap-name tests of
`full-refit` and `test_full_refit_bootstrap*.py` (inferential names now with a label);
`test_capability_row_predicates.py` (rows of moved sites); every `pytest.raises` on a moved site.

### 5.3 Study question

Does a result-determining change need a regeneration? Expected no. Every study row reads
`plugin_std_error` and `plugin_interval` through `reported_inference`
(`tests/studies/evidence/schema.py:46-76`), and those bodies do not change. The risk is a property
module that reads `to_dict` column names, `bootstrap.inferential`, or `result.simultaneous` of a fit
whose status moves to shown. Check, after G5 and again after G6:

```text
git worktree add /tmp/rm42b-base origin/main
python -m tests.canonical.python_phase_identity --base /tmp/rm42b-base --out /tmp/rm42b-id
python -m tests.canonical.python_phase_identity --phase properties --mode budget \
    --base /tmp/rm42b-base --out /tmp/rm42b-id
python -m tests.canonical.python_phase_identity --phase properties --mode payload \
    --base /tmp/rm42b-base --out /tmp/rm42b-id
```

Byte identity means no regeneration. A difference names the module; fix the reader (a refactor,
which needs no regeneration and no provenance row) rather than regenerate. If a difference is in a
result value, stop and report it.

## 6. The B4 disposition table

### 6.1 Scope

Red rows come from `tests/studies/evidence/red_cells.py`: `red_rows(record, frames(record))`
(`:836`, `:650`) with owners in `OWNERS` (`:585`). A row is **positive** when it is a property row
with role `positive`, a truth row whose role (the implementation) starts with `cleverly`, or a
paired row. Control-role property rows and comparator truth rows are out. Count at 5a8b31c: 119
positive red rows (72 property, 42 truth, 5 paired) in 30 studies, of 172 red rows in all;
90 belong to F19 and 9 to F18.

### 6.2 Format

New module `tests/studies/evidence/support_dispositions.py`:

```python
@dataclass(frozen=True)
class Disposition:
    row: str               # support row id
    kind: str              # wald, wald_t, band, bootstrap or derived
    disposition: Literal["supported with a stated limit", "experimental"]
    limit: str             # one sentence printed in the row note; empty for "experimental"
    flag: str = ""         # non-empty: misleading if shown; goes to Eric (section 10, Q6)

DISPOSITIONS: Mapping[RedKey, Disposition]
```

Build: a one-off script in G7 (`python -m tests.studies.evidence.support_dispositions --draft`)
prints one entry per positive red row, with the row found by mapping the cell's configuration
through `classify` (the B3 machinery), the kind from the cell family (`interval_calibration`,
`few_cluster_reference`, truth rows → `wald` or `wald_t`; `simultaneous_coverage` → `band`;
`boot_*` cells → `bootstrap`), and a default disposition by owner:

| owner group | default | flag |
| --- | --- | --- |
| `band-finite-sample`, `strata-boundary-mean` (band and V=2 cells), `X13-finite-sample`, `mtp-*`, `F1-power-design`, `X4-finite-sample`, `F4-calibration-draws`, `composite-high-arm`, `RM18-ordinary-weighted`, `RM18-fixed-weights`, `RM18-boundary` interval and contraction cells, `X8-identity-small-stratum`, `X8-drtmle-small-stratum`, `X16-plugin-variance`, `RM18-comparator-density` | supported with a stated limit (the owner's reading: finite sample, no defect) | none |
| `X20-bootstrap` (`boot_ate_crossfit`, `boot_ey_crossfit`: SE ratio 1.17 to 1.33, conservative; `boot_ate_clustered`: coverage 0.912 to 0.934) | experimental | clustered cell flagged |
| `X8-logit-small-stratum` (`logit_v2_a`: SE ratio 0.78 to 0.94) | experimental | flagged |
| `X8-drtmle-one-sided-bias`, `RM18-one-sided-bias` (bias above the margin under one correct nuisance) | experimental | flagged |
| `F28` (`unequal_informative` t cells: bias 0.11 to 0.13 and SE ratio 0.83 at J=10) | experimental | flagged |
| `F27` (boundary study: coverage 0.894, SE ratio 0.82) | experimental | flagged |
| `F18`, `F19` | rows of a withheld status (3.3) | flagged through Q1 |

The script writes the draft; the implementer copies it into `DISPOSITIONS` unchanged and records the
table in `RM42b-progress.md`. Eric decides each flagged line and may change any default.

### 6.3 Test

`tests/unit/test_support_dispositions.py`:
1. Every positive red row of every row's evidence study has exactly one entry, and every entry is a
   current positive red row (both directions, like `findings` in `red_cells.py:999`).
2. Each entry's `row` exists and lists the entry's `kind`.
3. Every entry with a non-empty `flag` has a decision in `DECISIONS`, a mapping in the same module
   filled from Eric's answers. The test fails while one is missing, so G7 cannot merge before he
   answers.
4. The support page prints each `limit` in its row's note (byte check against the generated block).
Mutation control: drop one entry → test 1 fails; add an entry for a control-role row → test 1 fails.

## 7. Documentation (STE rules of CLAUDE.md)

| page | change |
| --- | --- |
| new `docs/technical-reference/support.md` | generated rows table (key, kinds, evidence, limits), the option allowlist, the exemption list, the mixed-family rule, "Experimental compositions" (group A), how to read the label. Generated blocks filled by `python -m tests.studies.evidence.document` |
| `docs/technical-reference/inference.md:95-191` "Inference status" | statuses with `interval` shown or withheld; `supplies_inference` and `is_labelled`; the `to_dict` contract (`:97-99`, `:128`) |
| `docs/technical-reference/scope-and-refusals.md` | 4.3 |
| `docs/architecture-invariants.md:149-199` | precedence over `STATUS_RECORDS`; the label rule (a derived estimate takes `combine_support`); the classifier reads nothing fitted; bootstrap and replay reuse the parent label |
| `docs/user-guide/results-assessment.md:77-81` | the `support` field and the marker |
| `docs/roadmap.md` | RM42 section (`:520`) and "Classify the analysis" table (`:380-388`): "experimental" means a labelled result with no opt-in; remove "explicit opt-in" and "an unsupported interval is withheld"; Eligibility text that says the status does not exist yet. Then remove the RM42 row once delivered, per roadmap practice |
| `README.md:126` | the roadmap bullet goes |
| `docs/technical-reference/evidence.md` | `FAMILY_THEORY` anchors are its rows; no new rows |
| `docs/examples/*.ipynb` | re-execute each notebook whose fit is experimental (`python scripts/execute_notebook.py <path>`); examples move to covered configurations where a one-line change does it (Q7) |
| docstrings | `ParameterEstimate`, `BootstrapSummary`, `SimultaneousBands`, `TMLEResult`, `LongitudinalResult`: numpydoc `Support` field under `Parameters`; `support` property with name and type only |

Then `python -m tests.prose`, `--update`, judge each finding, `nox -s docs`.

## 8. Phase 1: the classify-only measurement (stop point)

Phase 1 is commit groups G1 and G2 only. It changes no output.

Run, from `cleverly-tmle` with `REC=$SCRATCH/rm42b-rec`:

```text
export CLEVERLY_SUPPORT_RECORD=$REC/fast
pytest -q -n auto --dist loadgroup
export CLEVERLY_SUPPORT_RECORD=$REC/notebooks
for nb in docs/examples/*.ipynb; do python scripts/execute_notebook.py "$nb" --check; done
export CLEVERLY_SUPPORT_RECORD=$REC/studies
git worktree add /tmp/rm42b-head HEAD
python -m tests.canonical.python_phase_identity --base /tmp/rm42b-head --out $REC/id --replicates 2
python -m tests.canonical.python_phase_identity --phase properties --mode budget --budget 2 \
    --base /tmp/rm42b-head --out $REC/id
python -m tests.canonical.python_phase_identity --phase properties --mode payload \
    --base /tmp/rm42b-head --out $REC/id
python -m tests.studies.support_measurement --records $REC --out RM42b-measurement.md
```

The base worktree is the same commit, so both sides record. `support_measurement` (new, G2) dedupes
by (source, key) and writes the tables. `--check` executes a notebook without writing it.

Record in `cleverly-beta-plans/RM42b-progress.md`:

| table | rows |
| --- | --- |
| fits by label | source (fast suite, notebooks, each study slug) × supported / experimental, counted once per distinct key and once per call |
| experimental keys | each distinct key, its nearest row and differing axes, and the inventory U-group (U1-U23) it falls in |
| withheld to shown | by status: fits whose interval moves to shown under 3.3 |
| bootstrap and band flips | unlicensed bootstraps that move to inferential names; bands newly built; bands still skipped |
| group-A sites | each of 4.2 with its probe result and how many test or study calls reach it |
| studies | each study whose subject or property fits classify experimental, and which cells (expected: the U-groups the inventory names, and the cross-fitted `boot_*` cells) |
| B3 gaps | runner or property configurations that map to no row |

Stop point: after G2 and the progress file, the session posts to Eric (decision card, through the
coordinator) the counts above, the B4 draft table of section 6 with every flagged line, and the open
questions of section 10. Phase 2 (G3 onward) does not start until Eric answers Q1, Q4 and Q6 and
accepts or edits the B4 table.

## 9. Order of work (commit groups)

| group | content | phase |
| --- | --- | --- |
| G1 | `_support.py`: `Support`, `SupportKey`, `SupportRow`, `classify`, `combine_support`, the record switch; key extraction for point and longitudinal; calls at the entry points of 2.1 in record mode only; unit tests of key extraction and of `combine_support` | 1 |
| G2 | `ROWS` rebuilt from runner metadata, `EXEMPT_STUDIES`, `OPTION_ALLOWLIST`, `FAMILY_THEORY`; `test_support_rows.py` (B3, both directions); `support_measurement.py`; the B4 draft script; the measurement run; `RM42b-progress.md`; the post to Eric. **Stop** | 1 |
| G3 | `StatusRecord.interval`, `reopened_by` optional, `STATUS_RECORDS`, `is_labelled`, `precedent_status`; route every site of 2.2; `to_dict` contract; `no_cluster_variance_plugin`; registry tests | 2 |
| G4 | `ParameterEstimate.support`, the stamp at `_retarget_detailed` and longitudinal `:4143`, `:5999`; derived estimates; the marker in `repr`, `summary`, frames; label-reach test with its mutation | 2 |
| G5 | `BootstrapSummary.support`, band `support`, 3.4; persistence fields 3.6 and round trips; the 5.3 identity run | 2 |
| G6 | the group-A probes, then the moves of 4.2 one file at a time; capability rows; refusal tests; the 5.3 identity run again | 2 |
| G7 | `support_dispositions.py` with Eric's decisions; its test; row notes | 2 |
| G8 | docs of section 7, notebooks, prose ledger, fast suite, `nox -s docs`; implementation review; PR | 2 |

In-flight rows: X58 adds its per-arm OAT row with `learners={"outcome": ParametricOutcome,
"treatment": ParametricMechanism}` after this merges (X58-plan 3.3, 7 step 6); its
`stack_failure_plugin` declares `code=INVALID_DECLARATION` and `interval="withheld"`. X22 and X33
options join `engine_options` when they merge; the B2 test fails until each has a row or an
allowlist entry. A newly registered study fails `test_support_rows.py` until it has a row or an
exemption; the merge checklist in TRACKER says so.

## 10. Open questions for Eric

| # | question | recommendation |
| --- | --- | --- |
| Q1 | Show the interval, labelled experimental, at `working_mechanism_plugin` (F18), `generated_design_plugin` (F19), `adaptive_baseline_plugin` (F35) and `constant_node_plugin` (X54)? Each has measured or structural evidence that the SE is too small or that the bias is not negligible (3.3). Showing them also conflicts with `docs/architecture-invariants.md:43` ("Fundamental theory is missing ... blocks the affected claim") unless that row is amended | keep these four withheld (point-only with their reason); show `estimated_weight_plugin` and `few_cluster_plugin` (3 to floor-1 clusters) |
| Q2 | Show the C-TMLE full-refit bootstrap with the label? A bootstrap of a superefficient (OAT) or selected (F18) estimator is not consistent in general | keep it diagnostic |
| Q3 | Build a normal-multiplier band beside `t(J - 2)` pointwise intervals, or a band after repeats from the central draw? | no: both are a different construction from the reported intervals; keep the skip and the refusal |
| Q4 | The flagged group-A candidates: `tmle.py:2207` (fold targeting with missing outcomes), `interventions/learned.py:569` (learned-rule bootstrap), `longitudinal/msm.py:165`, `:175` (saved MSM without known functions), `drtmle.py:1229` (cross-fitted MAR DR-TMLE), `ctmle.py:2347` and `study.py:3662` (C-TMLE with clusters) | keep each a refusal |
| Q5 | An experimental label on a configuration no roadmap item covers has empty `evidence`. Reserve a grouped roadmap id (TRACKER reservation needed) for "registered studies of unstudied shipped configurations", one per U-group, or leave the evidence empty? | leave it empty in RM42b; decide after the phase-1 counts |
| Q6 | The flagged red cells of 6.2: `X8-logit-small-stratum` (SE ratio 0.78 to 0.94), `X8-drtmle-one-sided-bias` and `RM18-one-sided-bias` (bias above margin), `F28` informative-size t cells (SE ratio 0.83 at J=10), `F27` boundary (SE ratio 0.82), `X20-bootstrap` clustered cell. Experimental with the interval shown, or withheld for that cell's configuration? | experimental, with the measured number in the limit text, except F27, which stays as today (inside C3 the row is supported; outside it the fit refuses) |
| Q7 | Notebooks that become experimental: move each to a covered configuration, or keep the fit and show the label? `AGENT-BRIEF.md` says examples show working workflows | move where a one-line change does it; otherwise keep and show the label |
| Q8 | Roadmap wording of RM42 (a) and the "Classify the analysis" table changes to the 14:07 design (section 7). Confirm the text before G8 | approve in the PR |

## Appendix A: commands

A.1 Studies and modules:

```text
.venv/bin/python -c "from tests.studies.evidence.registry import registered
for r in registered(): print(r.slug, r.runner_module, r.properties_module, r.reference, len(r.property_cells))"
```

Output at 5a8b31c: 71 studies.

A.2 Refusal codes: every call under `src/cleverly` with a literal `RefusalReason.<code>` as its
`reason=` or `code=` keyword or first argument, with its `roadmap=` literal. Run with
`.venv/bin/python -I scan.py out.json`:

```python
import ast, collections, json, pathlib, sys
root = pathlib.Path("src/cleverly")
rows = []
for path in sorted(root.rglob("*.py")):
    for node in ast.walk(ast.parse(path.read_text())):
        if not isinstance(node, ast.Call):
            continue
        code = roadmap = None
        values = [k.value for k in node.keywords if k.arg in ("reason", "code")] + node.args[:1]
        for value in values:
            if (isinstance(value, ast.Attribute) and isinstance(value.value, ast.Name)
                    and value.value.id == "RefusalReason"):
                code = value.attr
                break
        for k in node.keywords:
            if k.arg == "roadmap" and isinstance(k.value, ast.Constant):
                roadmap = k.value.value
        if code:
            rows.append((str(path), node.lineno, code, roadmap))
print(collections.Counter(r[2] for r in rows), len(rows))
json.dump(rows, open(sys.argv[1], "w"), indent=0)
```
Output: 442 sites; `INVALID_DECLARATION` 182, `IMPLEMENTATION_GAP` 170, `API_REDIRECTION` 48,
`DIFFERENT_ESTIMAND` 29, `INFERENCE_GAP` 13.

A.3 Positive red rows:

```text
.venv/bin/python -c "from tests.studies.evidence import red_cells as rc
from tests.studies.evidence.registry import registered
n=0
for r in registered():
    for row in rc.red_rows(r, rc.frames(r)):
        k=row.key.kind
        n += (k=='property' and row.role=='positive') or k=='paired' or (k=='truth' and row.role.startswith('cleverly'))
print(n)"
```

Output at 5a8b31c: 119.
