# RM42b plan: support rows and the experimental label (rev 2.1)

Row: TRACKER row 17b, milestone B0. Roadmap: `docs/roadmap.md` "RM42. Experimental status and
support rows" (line 520) and "Classify the analysis and its inference" (line 380). Code read at
cleverly-tmle `5a8b31c` (origin/main, after RM42a #303). Branch `claude/project-thread-3qebl2` in
both repos. Rev 1 is kept as `_rm42b_plan_rev1.md` (review `RM42b-plan-review.md`), rev 2 as
`_rm42b_plan_rev2.md` (review `RM42b-plan-review-rev2.md`, verdict implement after fixes).

## Rev 2.1: what changed

| finding | fix | section |
| --- | --- | --- |
| M1 probe | every X53/X60 site is under missing outcomes: one informative-missingness law, complete-case as the naive answer, dropping the `delta` factor as the mutation; own mutations for the weight and ATT/ATC sites; cluster sites use the iid SE as the mutation and require step 3 to fail | 4.3 |
| M2 adapters | per-module `support_cases()` dropped. Each row declares its configuration once in `tests/studies/support_cases.py`, built at the cell's own n, cluster count and fold count; the test checks rows, not all 2,206 cells; real runner keys are checked by a phase-1 primary run; effort re-estimated | 3.6, 8, 9 |
| M3 label timing | `classify` returns a `Classification` (row, nearest, conditions); each estimate's `Support` is computed at the stamp from (classification, status, reference) | 3.1, 3.5 |
| M4 `tmle.py:2332` | flagged with its twin `:2207` (Q4); A count 22 | 4.2 |
| m1 | B2 item 3 and `validation_folds` dropped; the witness asserts the existing refusal (`tmle.py:3200-3231`) | 3.3, 5.1 |
| m2 | `POINT_BOOTSTRAP_INFERENTIAL` and `LICENSED_BOOTSTRAP_DESIGNS` retired; hooks return `diagnostic`; a test maps every design they licensed to a row with `bootstrap` | 3.4 |
| m3 | goldens: `summary()` text exact, `to_dict` numbers at `rtol=1e-10` | 5.1 |
| m4 | the label reason lists every applied shown status, in table order, plus the few-cluster reason when `reference_df` is set below the floor | 3.2 |
| m5 | the `_derived` RR takes its own classification | 5.1 |
| m6 | `retarget` reruns the preflight for its conditions (fits nothing) | 3.5 |
| n1 | `no_cluster_variance_plugin`: `InferenceStatus` member, placed before `few_cluster_plugin`, row in `inference.md` | 3.3, 9 |

## Rev 2: what changed

| finding | fix | section |
| --- | --- | --- |
| B1 precedence | two-tier `precedent_status`: the first withheld status in table order wins; only when none applies, the first shown one. Three witnesses (g-computation, constant node at 10 to 19 clusters, a contrast), each with a single-tier mutation | 3.2, 5.1 |
| B2 few-cluster path | `stamp_inference` stamps every labelled status; the reference applies at every shown status; `cluster_reference_df` floor 3; fold-evaluated `J - V >= 1` or point-only; longitudinal `_reference_df` follows; witness `t(3)` at J=5; J >= 10 byte-identical | 3.3 |
| B3 row mapping | Option 1 adopted: `support_cases()` per study module, a registry test requires it; G2 split in two groups by study list; work estimate | 3.6, 9 |
| B4 group-A probe | nonzero witness: a law where the naive answer is at least 5 Monte Carlo SE from the truth, point within tolerance, SE within 15 percent of the Monte Carlo SD, and a deliberate mutation that must fail | 4.3 |
| M1 `median_estimates` | carries `support`, requires equality across draws; added to 2.1; test | 2.1, 3.2, 5.1 |
| M2 identity check | `BootstrapSummary.diagnostic: bool` beside `support`; no sentinel; three-route round trip | 3.4, 5.1 |
| M3 reason texts | `StatusRecord.shown_reason`; the two shown records get one; `:102` test restricted to withheld records | 3.2 |
| M4 point label | kind `point`; a withheld-status estimate is labelled from the row's `point` kind | 3.1, 3.5 |
| M5 B4 kinds | kinds `point` and `test`; explicit family table; disposition `withheld (status)` for F18 and F19 rows; counts restated (54 F19, 9 F18 of 119) | 6 |
| M6 `tmle.py:2024` | reclassified A, flagged (Q4) | 4.2, 10 |
| M7 A mechanism | `Preflight(estimands, conditions)` through the override chain; A conditions never short-circuit; B-after-A test | 4.1 |
| M8 phase-1 tables | record at each A and flagged site where the refusal is built; studies table from `support_cases()`; dedupe by process | 8 |
| M9 controls | golden copies from origin/main for every surface; the five witnesses | 5.1 |
| m1 | adopted: `learned.py:569`, `msm.py:165`, `:175`, `drtmle.py:1229` are B | 4.2 |
| m2 | adopted: bootstrap diagnostic below `MINIMUM_INTERVAL_CLUSTERS` | 3.4 |
| m3 | adopted: all 10 notebooks re-executed; doctests that print frames checked | 7 |
| m4 | adopted: `architecture-invariants.md:43` amended | 7 |
| m5 | adopted | 5.2 |
| m6 | adopted: `support_limits` emitted when non-empty | 3.1 |
| m7 | adopted: G3 and G4 are one group; capability rows carry the same `Support` | 4.1, 9 |
| m8 | adopted: coverage limit stated; grep evidence goes to the progress file | 5.3 |
| n1, n2, n3 | adopted: lines fixed; notebook path from the record subdirectory; G3's `interval` values come from Eric's Q1 answer | 2, 3.7, 3.3 |

Pending owner decision (card posted): whether the four undercovering statuses stay withheld. This
plan builds "keep withheld" as the default. The alternative is in 3.3.

## 0. Owner decisions this plan implements

| date | decision | effect here |
| --- | --- | --- |
| 2026-10-15 14:07 | No `experimental=` opt-in and no gate. Every result marks what is experimental, in metadata and in printed output. A fit that withholds its interval today shows it, labelled, wherever an interval can be computed; otherwise the estimate stays point-only with its reason. The registry and the classifier decide the label. One label field and one printed marker | supersedes Q1 (opt-in) and the M1 default of `RM42-plan.md` 9.4. No gate refusal, no opt-in keyword. Reclassification at refit and retarget stays (3.5) |
| 2026-10-15 14:08 | Shift existing refusals to this framework | section 4 |
| open | the four undercovering statuses (Q1); B4 dispositions (section 6) | 3.3, 6 |

Superseded parts of `RM42-plan.md` section 9: 9.1 measures flips, not refusals; 9.3 bullet 3 drops
the opt-in and the `INFERENCE_GAP` refit refusal; 9.4 Q1 and M1 are void.

## 1. Scope

| part | ships |
| --- | --- |
| (a) the label | `Support` on every `ParameterEstimate`, `BootstrapSummary` and `SimultaneousBands`: label, reason, evidence, row, limits. One printed marker, the word `experimental` |
| (c) support rows | `src/cleverly/_support.py`: explicit rows of axis values, pinned options, exact learner classes where a row needs them, a per-factor known-mechanism qualifier, an exemption list |
| the classifier | at every fit, refit and retarget entry; never raises |
| shown intervals | the shown statuses of 3.3; unlicensed bootstraps and unbuilt bands of 3.4 |
| the refusal shift | group-A refusals return a labelled result (section 4) |
| (d) persistence | the label, the support key, the engine key, the stated assumptions survive `save()` and `load()` |
| B4 | the disposition table of every positive red row (section 6) |

Out of scope: new studies; a change to an estimator's arithmetic; X58's predicate (X58 adds its row
after this merges); flagged items until Eric decides; any roadmap id (Q5).

## 2. Inventory (verified at 5a8b31c)

### 2.1 Fit, refit and retarget entry points

| entry | file:line | classification action |
| --- | --- | --- |
| `TMLE.fit` (DRTMLE, CTMLE inherit) | `estimators/tmle.py:1126`; single result `:1216`; intermediate path `:1221-1240` | classify in `_fit_single` |
| `TMLE._fit_single` | `tmle.py:1651`; preflight `:1676`; draws and stamp via `_retarget_detailed` | classify after the preflight, before any learner; pass `Support` down |
| preflight chain | `_preflight_fit_configuration` `tmle.py:1446` → `_resolve_estimands_for_data` `:1868` (overrides `drtmle.py:1152`, `ctmle.py:2314` → `:2359`); `_refit_configuration_refusal` `:1955`, its `try` at `:1988` | returns `Preflight` (4.1) |
| `TMLE.refit` | `tmle.py:1278-1350` | reclassifies on the refit data |
| `TMLE.retarget` / `_retarget_detailed` | `tmle.py:3593`, `:3629`; stamp near `:3891` | public `retarget` reclassifies for its estimand set; `_fit_single` and the bootstrap pass the parent `Support` |
| `CTMLE._retarget_detailed` | `ctmle.py:2236-2249` | forwards `support=` |
| `median_estimates` | `inference/influence.py:1136-1246` (status equality `:1195-1201`, copy `:1232-1246`); callers `tmle.py:1738`, `:4953`, `sensitivity/_derived.py:46`, `positivity.py:1663` | carries `support`; equality required (M1) |
| point bootstrap replicate | `tmle.py:4910`; `self.retarget` at `:4946` | `_retarget_detailed(..., support=parent)`; never reclassifies |
| point bootstrap and band | attach `tmle.py:1801-1814`; band `:1786-1799` | `Support` on each |
| status hooks | `tmle.py:747`, `drtmle.py:563`, `ctmle.py:1216`; bootstrap hooks `tmle.py:779`, `drtmle.py:596`, `ctmle.py:1273` | unchanged; they describe the curve |
| `_SequentialEstimator.fit` (LTMLE, SDR, IPSI, baselines) | `longitudinal/estimator.py:3825`; config `:4099`; status `:4143`; result `:4166`; bootstrap `:4186-4203`; `IPSI.fit` `:5176` → `:5205` | classify before the first mechanism fit |
| longitudinal bootstrap replicate | `_replicate_estimator` `:4206`; `_bootstrap_estimates` `:4220` → `.fit` `:4236` | the copy carries the parent `Support` in `_inherited_support` and skips the classifier |
| longitudinal replay | `_refit_bound` `:5941`, status `:5999`; `_fitted_replay_matches` `:6059` | reuses `result.support` |
| longitudinal bands | `:4440-4453` | band `Support` |
| wrappers | `ltmle` `:6298`, `sdr` `:6330`, `ipsi` `:6362`, `gcomp` `:6394`, `ipw` `:6426`; `tmle()` `estimators/tmle.py:5154` | none (call `fit`) |
| `CausalStudy` | `study.py:3998`, `:4165` | none (call `fit`) |
| refit callers | `validation/refute.py:1696`, `:2136`, `:2255`; `omitted_variable.py:1859`; `simulated_confounding.py:990`; `variable_importance.py:283` | reclassify |
| retarget callers | `sensitivity/_derived.py:36`; `sensitivity/positivity.py:1664` | reclassify |
| derived estimates | `base.py:902` `covariance`, `:946` `contrast`, `:1023` `ratio`; `longitudinal/estimator.py:1607`, `:1689`, `:1896`, `:2000`, `:2195`; `inference/results.py:183` `smooth_contrast` | `combine_support` (3.2) |

Runners subclass estimators (`canonical_drtmle.py:219`, `canonical_multi_arm_drtmle.py:169`,
`fold_targeted_cvtmle.py:126`, `bounded_cv_laws.py:1037`, `_learned_rule_law.py:164`,
`ltmle_crossfit_properties.py:250`). The engine axis reads `_assessment_method` and the options,
never `type(estimator)`.

### 2.2 Status consumers (review B1 of RM42, current lines)

| area | sites |
| --- | --- |
| leaf | `_inference_status.py:192-386` table order; `:405` `supplies_inference`; `:427` `status_record`; `:448-478` `precedent_status` (filter `:472`) |
| estimate | `inference/influence.py:210`, `:237`, `:250-272`, `:275-310`, `:439-479` `stamp_inference` (inferential branch `:474-479`), `:756-762`, `:790`, `:794-905`, `:934-976` `to_dict` (`:947-948`, `:956`), `:977-990` `__repr__`, `:1132`, `:1136-1246` |
| cluster | `inference/cluster.py:622-626` `cluster_inference_status`; `:669-683` `cluster_reference_df` floor; `influence.py:354-438` `ClusterReference` |
| composition | `inference/results.py:103-136` (`:118-126`), `:453`; `inference/multiplier.py:141`, `:449`, `:469`, `:476` |
| point result | `estimators/base.py:409`, `:456-468`, `:486-530`, `:831`, `:1342-1365`, `:1488-1653` |
| longitudinal result | `longitudinal/estimator.py:2245-2290`, `:2453-2525`, `:2639-2672`, `:3232-3296` (`:3289-3295`), `:3298-3319` `_reference_df`, `:3415-3449` (`:3420-3426`), `:4440-4445` |
| validation | `validation/simulation.py:397`, `:437-439`, `:461-464`, `:531`; `validation/score.py:457`, `:467-468`; `validation/nuisance.py:653`, `:665` |
| derived outputs | `variable_importance.py:112`, `:274`; `sensitivity/omitted_variable.py:1160-1173`, `:1245`, `:1966`; `sensitivity/evalue.py:124`, `:498-501`; `sensitivity/missingness.py:657`; `assessment.py:3106-3117`, `:4203-4212`; `study.py:2015-2020` |
| refusal text | `exceptions.py:245-292`; `data/weighting.py:632` |
| tests | `tests/unit/test_inference_status_registry.py:102`, `:108`, `:125-165`; `tests/unit/_inference_status_support.py:270-280`; `test_inference_status_reach.py:111-150` |

### 2.3 Bootstrap and band producers

| object | file:line |
| --- | --- |
| `BootstrapSummary` (`inferential`) | `inference/influence.py:994-1030` |
| point licence | `tmle.py:479`, `:803`; `drtmle.py:596`; `ctmle.py:1273` |
| longitudinal licence | `longitudinal/estimator.py:661`, `:5888`, `:4201-4203` |
| derived bootstrap | `inference/results.py:453-457`, `:601` |
| `SimultaneousBands` | `inference/multiplier.py:176`, builder `:407-527`; `tmle.py:1791`; `longitudinal/estimator.py:4453`; `study.py:2020`; skips `multiplier.py:141`, repeats `tmle.py:1512`, `:1784` |

### 2.4 Configuration and persistence

`TMLEConfig` `estimators/base.py:124-190`; `TMLEResult` `:546-680`; `LongitudinalConfig`
`longitudinal/estimator.py:1133-1200` (`_known_factors` `:1118`); `ParameterEstimate`
`inference/influence.py:538-560`; save `estimators/serialize.py:52-70`.

### 2.5 Studies

71 registered studies (appendix A.1). The inventory draft rows (`_rm42/support-inventory.md`
section 3) are the starting point; review B3 of RM42 found T01, T29 and T33 wrong, so every row is
rebuilt from the row cases of 3.6. Exempt (m5 of RM42): `omitted-variable-bound-se`,
`calibration-slope-warning`, `learned-rule-cvtmle-boundary`.

## 3. Design

### 3.1 The label

```python
# src/cleverly/_support.py (leaf: stdlib, _refusal, _inference_status only)
SupportLabel = Literal["supported", "experimental"]
Kind = Literal["point", "wald", "wald_t", "band", "bootstrap", "derived", "test"]

@dataclass(frozen=True)
class Support:
    label: SupportLabel
    reason: str                     # whole sentences
    evidence: tuple[str, ...]       # study slugs when supported; roadmap ids when experimental
    row: str | None = None
    limits: tuple[str, ...] = ()    # stated limits (B4) and the row's assumptions
```

1. `ParameterEstimate.support: Support = UNCLASSIFIED` (label experimental, reason "This estimate
   was built outside a classified fit."). `median_estimates` copies it (3.2 step 7), so no path
   the fit runs reaches the default.
2. Printed marker: `__repr__` appends ` [experimental]`. `summary()` adds a `support` column only
   when an estimate is experimental, and one note per distinct reason headed `experimental:`. An
   all-supported summary is byte-identical to origin/main.
3. Metadata: `to_dict()` adds `support` on every row; `support_reason` and `support_evidence`
   (`;`-joined) when experimental; `support_limits` (`;`-joined) when `limits` is not empty (m6).
   `to_frame`, `curve`, `incidence_total`, `CVTargeting.to_frame` take the columns from `to_dict`.
4. No keyword, no method field. The label is an output.
5. Label of an estimate: computed at the stamp (3.5), from the fit's `Classification`, the
   estimate's final status and its `reference_df`. An estimate that shows an interval needs `wald`
   (or `wald_t` under a t reference) in the matched row. An estimate at a withheld status needs
   `point`: a C-TMLE OAT point estimate is supported when row C03 lists `point`; its status reason
   still explains the missing interval. A group-A condition or a shown status makes it
   experimental whatever the row says.

The `inference` field stays and says why the curve may not be the estimator's influence curve.

### 3.2 Status records, precedence and the `to_dict` contract

1. Rename `NON_INFERENTIAL` to `STATUS_RECORDS`. `StatusRecord` gains
   `interval: Literal["shown", "withheld"]`, `shown_reason: str | None` (required when shown) and
   `reopened_by: str | None` (the anchor test reads non-empty values only).
2. `supplies_inference(status)`: `status == "influence_curve"` or the record is shown.
   `is_labelled(status)`: `status != "influence_curve"`.
3. **Precedence (B1).** `precedent_status(statuses)`:
   ```python
   applied = {s for s in statuses if s != "influence_curve"}   # each checked through status_record
   for s in STATUS_RECORDS:                                   # tier 1: withheld, table order
       if s in applied and STATUS_RECORDS[s].interval == "withheld":
           return s
   for s in STATUS_RECORDS:                                   # tier 2: shown, table order
       if s in applied:
           return s
   return "influence_curve"
   ```
   The table order inside a tier stays as today. The docstrings at
   `longitudinal/estimator.py:3420-3421` and `inference/results.py:113-115` change from "a withholding
   status comes first" to "a withheld status wins over a shown one". `architecture-invariants.md`
   states the two tiers.
4. `to_dict`: `std_err`, `ci_lower`, `ci_upper`, `p_value` present iff `supplies_inference`;
   `inference` present iff `is_labelled`; `support` always. Rewrite `influence.py:947-948` and
   `inference.md:97-99`.
5. Each 2.2 site that prints `status_record(s).reason` under `not supplies_inference` keeps that
   for a withheld status and prints `shown_reason` for a shown one under `is_labelled`.
   `summary_note()` applies to withheld records only; a shown record prints its `shown_reason` as
   the label note. `validation/simulation.py:439` orders by `[*STATUS_RECORDS, "influence_curve"]`.
6. Reasons at a shown status (m4): the label reason joins the `shown_reason` of every applied
   shown status in table order (the hook passes the applied set beside the winner), and adds the
   `few_cluster_plugin` `shown_reason` whenever `reference_df` is set and the positive-mass cluster
   count is below `MINIMUM_INTERVAL_CLUSTERS`. Example: DR-TMLE with estimated weights at 7
   clusters names both X50 and X54.
7. `combine_support(supports)`: equal records stay; any experimental input gives experimental with
   the union of reasons and evidence; two supported rows give experimental, reason "This estimate
   combines estimates of two support rows."
8. `median_estimates` (M1): requires one `support` across draws, as it requires one `inference`
   (`influence.py:1195-1201`), and copies it at `:1246`.
9. `test_inference_status_registry.py:102` runs over withheld records only; a new test requires a
   `shown_reason` without "no confidence interval" on each shown record (M3).

### 3.3 Which statuses show an interval

Every status keeps a plug-in curve with a finite variance (`influence.py:654-680`). G3 sets
`interval` from Eric's Q1 answer (n3). Default built here:

| status | record | default | label reason source | evidence |
| --- | --- | --- | --- | --- |
| `estimated_weight_plugin` | `_inference_status.py:256-289` | shown | new `shown_reason`: the interval conditions on the weights; no result gives the weight-estimation term | X50 |
| `few_cluster_plugin` (3 clusters to floor - 1) | `:319-351` | shown, `t(J - 2)` | new `shown_reason`: no registered study measures this count; Nugent et al. (2024), Section 2.2 | X54 |
| `no_cluster_variance_plugin` (new; 1 or 2 clusters) | new `InferenceStatus` member and record, placed before `few_cluster_plugin` | withheld, point-only | reason: no degrees of freedom remain | F28 |
| `working_mechanism_plugin` | `:195-223` | withheld (Q1) | today's reason | F18 |
| `generated_design_plugin` | `:224-255` | withheld (Q1) | today's reason | F19 |
| `adaptive_baseline_plugin` | `:290-318` | withheld (Q1) | today's reason | F35 |
| `constant_node_plugin` | `:352-384` | withheld (Q1) | today's reason | X54 |

An estimate whose variance is not finite (`influence.py:661-662`) stays point-only at any status.

Alternative (Q1 answered "show"): the four records take `interval="shown"` and a `shown_reason`
that states the measured shortfall (F18: SE ratio 0.8987 to 0.9862 and sharp-null rejection 0.0625
to 0.0700; F19: SE 8 to 24 percent small; F35: bias of the order of the learner error; X54: the
node's variance is left out). The two tiers then order shown statuses only, and the B1 witnesses
(b) and (a) change to assert the record that wins, not that the interval is withheld. The
`architecture-invariants.md:43` amendment (m4) is then required for these four too.

**Few-cluster path (B2).** Changes in G3:
1. `stamp_inference` (`influence.py:439-479`): under a withheld status, stamp it with
   `reference_df=None` (today's branch). Under any labelled shown status, stamp the status on each
   estimate and set `reference_df` from `reference` (today's inferential branch). Under
   `"influence_curve"`, unchanged.
2. `cluster_reference_df` (`cluster.py:669-683`): the floor becomes a new constant
   `MINIMUM_T_REFERENCE_CLUSTERS = 3` (`J - 2 >= 1`) in `_inference_status.py`. Its error text
   names that constant.
3. `cluster_inference_status` (`cluster.py:622-626`) returns `no_cluster_variance_plugin` when
   `J < 3`, and `few_cluster_plugin` from 3 to floor - 1. The fold-evaluated `min(J - 2, J - V)`
   needs no new check: `_preflight_cluster_validation_folds` (`tmle.py:3200-3231`) already refuses
   a split with fewer than 2 clusters in a validation fold, which keeps `J - V >= J / 2`.
4. G3 also adds the member to `InferenceStatus` (`_inference_status.py:49-57`) and a row to the
   `inference.md` status table (`test_the_page_lists_every_member_once`).
5. Longitudinal `_reference_df` (`estimator.py:3298-3319`) returns the reference at a shown status
   (it uses `supplies_inference`, which now includes it), with the same floor. Floor 20 stays the
   longitudinal threshold for the status.
6. `plugin_std_error` and `plugin_interval` read `reference_df` through `_wald_interval`, so at a
   shown few-cluster status `plugin_interval == ci`, both on `t(J - 2)`. The `few_cluster_plugin`
   text "which use the normal reference" (`:331-332`) moves into the withheld wording only.
7. Witnesses (5.1): at J=5 `ci` uses `t(3)` and is wider than the normal Wald interval of the same
   curve; at J in {10, 20, 39, 40} every number of a fit equals origin/main byte for byte.

### 3.4 Bootstraps and bands

| quantity | today | after |
| --- | --- | --- |
| licensed bootstrap (row lists `bootstrap`) | inferential names | inferential names, supported |
| unlicensed bootstrap at a status that supplies inference, 10 or more clusters or iid | diagnostic names | inferential names, experimental |
| bootstrap below `MINIMUM_INTERVAL_CLUSTERS` (m2) | diagnostic | diagnostic |
| C-TMLE bootstrap (`ctmle.py:1273`) | diagnostic | diagnostic (Q2) |
| bootstrap at a withheld status | diagnostic | diagnostic |
| band at a supplying status, shape not in a row | built | built, experimental |
| band at a shown status | skipped | built from the curves, experimental |
| band with a t reference (`multiplier.py:141`); band after repeats (`tmle.py:1512`, `:1784`) | skipped or refused | unchanged (Q3) |

`BootstrapSummary.inferential` becomes `diagnostic: bool` plus `support: Support` (M2).
`POINT_BOOTSTRAP_INFERENTIAL` (`tmle.py:479`) and `LICENSED_BOOTSTRAP_DESIGNS`
(`longitudinal/estimator.py:661`) are removed (m2): the supported label comes from a row listing
`bootstrap`, and a test maps each design they licensed (point in sample; `end_of_study/in_sample`,
`survival/in_sample`) to such a row. The hooks `_bootstrap_inferential` become
`_bootstrap_diagnostic`, `True` only for C-TMLE (`ctmle.py:1273`); DR-TMLE (`drtmle.py:596`) and a
cross-fitted TMLE return `False`, which now means "shown, labelled by the row" rather than
"unlicensed"; `bootstrap_is_diagnostic` reads
`estimate is withheld or summary.diagnostic or below the cluster floor`. No identity comparison
anywhere. `SimultaneousBands` gains `support`. `with_derived_bootstrap` (`results.py:453`) combines
with `combine_support` and `any(diagnostic)`.

### 3.5 Registry, key and classifier

Key, read before any learner:

| axis | point | longitudinal |
| --- | --- | --- |
| engine | `_assessment_method`; CTMLE `strategy`, `oat_design` | `estimator` value |
| family | parameter axis and estimand names (inventory P1-P15) | L1-L10 |
| outcome | `data.family`, `q_bounds is None` | family, event process |
| treatment | binary, arm count, continuous | node levels |
| weighting | none, fixed, estimated | same |
| splitting | in sample, stacked, fold-evaluated, fold-targeted (stitched, evaluated), repeated, supplied plan | in sample, cross-fitted |
| dependence | iid; clustered `>= 40`; `t` (floor to 39); below floor | same, floor 20 |
| qualifiers | strata; known mechanism; reference arm | known factors as a frozenset (m6 of RM42) |
| options | DRTMLE `guard`, `reduction`, `reduced_crossfit`, `update_order`, `randomized`; `multiplier_kind`; `fluctuation`, `targeting`, `target_weights` | `multiplier_kind` |
| learners | `type(learner)` per nuisance, compared with `is` | same |

```python
@dataclass(frozen=True)
class SupportRow:
    id: str
    key: SupportKey                  # one explicit tuple
    kinds: frozenset[Kind]
    evidence: tuple[str, ...]        # registered slugs
    cells: tuple[str, ...]           # licensing cells or truth rows
    learners: Mapping[str, type] | None = None
    limits: tuple[str, ...] = ()
```

- `ROWS`: explicit rows. `rows_over(base, axis, values)` expands one axis only where each value is
  a declared case of the evidence study (checked by the 3.6 test).
- `OPTION_ALLOWLIST`: learner choice (unless a row sets `learners`), numeric `g_bounds`,
  `n_folds`, `learner_folds`, `random_state`, `n_jobs`, `run_id`, each with its citation.
- `FAMILY_THEORY`: family to its `evidence.md` row (m4 of RM42). A family without one classifies
  experimental, reason "No exact-law or theory row covers this target."
- `classify(estimator, data, estimands, conditions) -> Classification(row, nearest, conditions)`:
  key; matching rows (key equal and learners match); none → `row=None` with `nearest` (row id and
  differing axes); one → that row; two → `RuntimeError` (the 3.6 test makes it unreachable).
- `support_for(classification, status, reference_df, clusters) -> Support`, called where the status
  is final: in `stamp_inference` (point; the `Classification` is a new argument) and in
  `_estimates` / `_msm_estimates` after `_parameter_status` (longitudinal). No row → experimental,
  reason "No registered study covers this configuration. Nearest row: <id> (<study>), differing on
  <axes>."; a row without the needed kind (3.1 rule 5) → experimental naming the kind; each
  condition adds an experimental part (reason = its text, evidence = its roadmap id); a shown
  status adds its reasons (3.2 step 6). `median_estimates` then compares final records.
- Mixed-family fit: the key holds every requested family; a row matches only when it covers all.
- Refit and retarget: `refit`, `variable_importance` and the refute and sensitivity refits
  classify the refit data; `retarget` reruns `_preflight_fit_configuration` for its conditions (it
  fits nothing, m6) and classifies its estimand set (witness: `_derived.py:36` RR on a clustered
  stacked P1 fit). Bootstrap replicates and `_refit_bound` reuse the parent label.
- The classifier never raises a `CapabilityError`.

### 3.6 Row cases (B3; rev 2.1 scope)

The rev-2 per-module adapter is dropped: construction is fused with fitting in about 106 study
modules (for example `tests/studies/weighted_tmle_properties.py:126-139`), and the named helpers
build no estimator. Instead each row declares its configuration once.

```python
# tests/studies/support_cases.py
@dataclass(frozen=True)
class RowCase:
    row: str                 # support row id
    slug: str                # registered study
    cell: str                # runner scenario or positive-role property cell it stands for
    source: str              # file:line of the runner or property function it copies
    build: Callable[[], tuple[Any, CausalData | LongitudinalData, tuple[str, ...]]]

CASES: tuple[RowCase, ...]
```

- `build` draws one sample from the study's own law function (the runner's `_draw` or law module,
  for example `tests/studies/canonical_tmle.py` `_draw`) at the cell's own n, cluster count and fold
  count, and constructs the estimator with the settings of the function named in `source`. It fits
  nothing. A clustered or few-cluster cell uses its J, so it lands in the right dependence tier.
- `tests/unit/test_support_rows.py`:
  1. every row has at least one case, and every case classifies to its own row;
  2. every case's `slug` is in its row's `evidence`, and every row's `evidence` slug has a case;
  3. every registered study not in `EXEMPT_STUDIES` is the evidence of at least one row;
  4. every B4 entry's row lists that entry's study in `evidence` (6.3).
  Mutation control: a synthetic case whose row names another study fails 2.
- Drift from the real runners is caught in phase 1 (section 8): each study's primary phase runs
  once with recording, and every recorded runner key must equal a case key of a row naming that
  study. Mismatches go to the progress file and are fixed in G2b.
- Effort: about 80 rows (inventory section 3), one to three cases each, 10 to 25 lines per case;
  no study module changes. G2a takes the point rows (T, D, C), G2b the longitudinal rows (G).
  Moving construction out of fitting in the study modules is not needed; if a later row needs it,
  it is a result-neutral refactor (module hashes are not gated, CLAUDE.md).

### 3.7 Persistence

`TMLEConfig` gains `engine`, `engine_options`, `support_key`; `LongitudinalConfig` gains
`engine_options`, `support_key`; both results gain a `support` property (`combine_support` over
the estimates). `Support.limits` hold the row's stated assumptions. No migration code.

### 3.8 Phase-1 record switch

`_support.py` reads `CLEVERLY_SUPPORT_RECORD` (a directory) at each classification and at each
group-A or flagged refusal site. It appends JSON lines to `<dir>/<pid>.jsonl`: the key, the label,
the row, today's status, `would_show`, today's and the future bootstrap and band outcome,
`PYTEST_CURRENT_TEST`, the first frame under `tests/`, `sys.argv[0]`, and the subdirectory name
(the notebook path for notebook runs, n2). A refusal site records `(site, code, roadmap)` with
`site` a literal id written at the site (M8). In phase 1 nothing is stamped and no status moves.

## 4. The refusal shift

AST count (appendix A.2): 442 sites; `INVALID_DECLARATION` 182, `IMPLEMENTATION_GAP` 170,
`API_REDIRECTION` 48, `DIFFERENT_ESTIMAND` 29, `INFERENCE_GAP` 13.

### 4.1 Rule and mechanism

| class | condition | after |
| --- | --- | --- |
| A | the code computes the requested quantity, and the refusal exists only for want of evidence; the 4.3 probe passes | labelled result: reason = the old condition, evidence = its roadmap id |
| A, flagged | as A, but the result is known to mislead | stays a refusal until Eric decides (Q4) |
| B | `INVALID_DECLARATION`, `DIFFERENT_ESTIMAND`, `API_REDIRECTION`, or a gap with no code path, or a probe failure | unchanged |

The 259 sites of the first three codes are B.

Mechanism (M7):
- `_preflight_fit_configuration` and `_resolve_estimands_for_data` (and the overrides at
  `drtmle.py:1152`, `ctmle.py:2314`) return `Preflight(estimands: tuple[str, ...],
  conditions: tuple[Refusal, ...])`.
- In the ordered `refuse()` closures (`tmle.py:2116-2242`, `:2275-2420`) and in
  `_refuse_cross_fitted_missing_off_contract` (`:1995-2031`), an A rule appends its `Refusal` to a
  local list and continues; a B rule raises as today. So an A condition never masks a later B rule.
- Every caller unpacks it: `fit` intermediate path `tmle.py:1221`, `_fit_single` `:1676`,
  `_refit_configuration_refusal` `:1988` (returns `None` for a fit with conditions only: the refit
  runs, labelled), the replay slot, and `_retarget_detailed` (receives the conditions through the
  `Support` built in `_fit_single`).
- Capability rows (`MethodAvailability`, `AssessmentCapability`) carry `support: Support | None`
  from the same classification; no second flag (m7).
- `test_refusal_codes.py` keeps reading every `Refusal(` with its code and roadmap id.
- Test: a fit that breaks an A rule and then a B rule raises the B refusal.

### 4.2 Classification of the 183 gap sites

| sites (under `src/cleverly/`) | code, roadmap | class | after |
| --- | --- | --- | --- |
| `estimators/tmle.py:2138`, `:2145`, `:2152`, `:2176`, `:2214`, `:2222`, `:2353`, `:2360`, `:2367`, `:2385`, `:2392` (MAR contracts: linear, one-step, weighted fluctuation, ATT/ATC, weights, clusters) | IMPL X60 | A, probe | labelled fit |
| `tmle.py:2159`, `:2192`, `:2200`, `:2230`, `:2325`, `:2339`, `:2346`, `:2407` (fold-evaluated, supplied plan, repeats, strata, binary outcome) | IMPL X53 | A, probe | labelled fit |
| `tmle.py:2207` (arm-indexed contract) and its twin `:2332` (natural-course contract): fold targeting with missing outcomes | IMPL X53 | A, flagged Q4 | refusal |
| `tmle.py:2024` (off-contract axes; the fit "used to run and report an interval", `tests/unit/test_cross_fitted_missing_off_contract.py:1-14`) | IMPL X53 | A, flagged Q4: a `Static` regime or saturated MSM would reproduce the arm-indexed fit and escape its remaining B refusals | refusal |
| `tmle.py:2237` (F2), `:2376` (X55): bootstrap on the MAR contracts | INFE | A, probe | labelled bootstrap |
| `sensitivity/evalue.py:125`, `omitted_variable.py:1164` (F26), `:1173` | INFE | A by construction (they follow `supplies_inference`) | labelled output at a shown status |
| `drtmle.py:1238` (X62, weight-tilted MAR DR-TMLE) | IMPL | A, probe | labelled fit |
| `ctmle.py:2347`, `study.py:3662` (F22, C-TMLE with clusters) | IMPL | A, flagged Q4: selection folds split clusters | refusal |
| `interventions/learned.py:569` (F27); `longitudinal/msm.py:165`, `:175`; `drtmle.py:1229` (F21) | INFE / IMPL | B (m1): a different target per resample; an omitted term; no code path | unchanged |
| `estimators/base.py:933`; `tmle.py:1512`, `:1784`; `multiplier.py:141`, `:476` | INFE | B | unchanged |
| `tmle.py:1498` (X28), `:1489`, `:1555`, `:967` (X61), `:1540`, `:2399` (X60) | IMPL | B: a named construction is missing | unchanged |
| C-TMLE and DR-TMLE compositions: `ctmle.py:636`, `:647`, `:659`, `:670`, `:1385`, `:1479`, `:2326`, `:2384`, `:2394`, `:2415`; `tmle.py:2126`, `:2316`; `composite.py:88`, `:518`, `:530`, `:562`, `:570`, `:588`, `:658`, `:668`; `drtmle.py:774`, `:801`, `:1171`, `:1187`, `:1215`, `:1247`, `:1275`; `reduced.py:159`; `_nuisance.py:1596`, `:1608`, `:1666`; `methods.py:108`, `:1027`, `:1139`; `study.py:3626`, `:3634`, `:3671`, `:3694`, `:3708` | IMPL (F5, F27, F33, X32b, X50, X51, X62, R1) | B | unchanged |
| estimated declarations: `interventions/base.py:613`, `:723`; `policy.py:178`, `:548`; `msm.py:324`, `:367`; `study.py:2832`, `:2880` | IMPL (X40, X64) | B: the curve would omit a derivative term | unchanged |
| joint requests: `interventions/base.py:596`, `:675`; `tmle.py:496`, `:999`, `:1035`; `missingness.py:212`, `:234`; `learned.py:119`, `:154`; `study.py:2913`, `:3296`; `_simulated_confounding_request.py:299`; `omitted_variable.py:461` | IMPL (X57, X11, F27) | B | unchanged |
| no code path: `longitudinal/estimator.py:238` (F35); `longitudinal/data.py:469` (X31); `regimen.py:1363`, `utils/bounds.py:154` (F33); `incremental.py:155` (X43); `targeting.py:321`, `msm.py:467` (X10); `known_mechanism.py:72`, `validate.py:117`, `:511`, `population_intervention.py:54` (X63); `crossfit.py:199` (F32), `:1509`, `:1523` (F7) | IMPL | B | unchanged |
| sensitivity, E-value, refutation, simulated confounding: `assessment.py:472`, `:654`, `:1555`, `:3919`; `_derived.py:74`, `:91`, `:101`, `:116`, `:124`, `:131`; `_parameters.py:132`; `evalue.py:78`, `:109`, `:402`, `:418`, `:480`, `:517`; `missingness.py:126`, `:146`, `:162`, `:182`, `:272`; `omitted_variable.py:176`, `:193`, `:204`, `:303`, `:407`, `:416`, `:479`, `:524`, `:1775`; every `_simulated_confounding_*` gap; `refute.py:1475-1578`, `:1789`, `:1805` | IMPL (F16, F34, X9, X47-X49, X65-X67) | B: a missing derivation or adapter | unchanged |

Candidates: 22 A sites subject to the probe (11 X60, 8 X53, 2 bootstrap, 1 X62), 3 that move
with the statuses, 5 flagged (`tmle.py:2207`, `:2332`, `:2024`, `ctmle.py:2347`, `study.py:3662`).

### 4.3 The probe (B4, rev 2.1)

Per A candidate, in G5, on a scratch branch with the guard turned into a condition. R = 200
replicates at n = 1,000. The truth comes from quadrature or a 10^6-row draw.

Every X53 and X60 site and both bootstrap sites sit under `data.has_missing_outcome`
(`tmle.py:2138-2242`, `:2316-2420`), so one witness law serves them:

| step | rule |
| --- | --- |
| 1 law | an informative-missingness law (missingness depends on A and W) where the complete-case answer is at least 5 Monte Carlo SE from the truth. Record both numbers |
| 2 point | `|mean(psi) - truth| <= 3 * sd(psi) / sqrt(R)` |
| 3 spread | the mean IC-based SE is within 15 percent of the Monte Carlo SD of `psi`; for a bootstrap site, the mean percentile width is within 15 percent of the Monte Carlo 2.5 to 97.5 percent width |
| 4 mutation | drop the `delta` factor from the clever covariate in the scratch copy; step 2 must fail |

Extra mutations, beside step 4:

| sites | law addition | mutation | must fail |
| --- | --- | --- | --- |
| weight sites `tmle.py:2152`, `:2214`, `:2367`, `:2385`, `drtmle.py:1238` | weights correlated with the effect, so the weighted and unweighted targets differ by 5 MC SE | drop the observation weights | step 2 |
| ATT/ATC site `tmle.py:2176` | effect heterogeneity in W, so ATT and ATE differ by 5 MC SE | use the ATE clever covariate | step 2 |
| cluster sites `tmle.py:2222`, `:2392` | intra-cluster correlation such that the iid SE is below 0.85 times the MC SD | compute the SE with the iid curve | step 3 |

A site that fails step 2 or 3, or whose mutation passes, is B. Record every number per site in
`RM42b-progress.md`. The probe script is `_rm42/rm42b_probe.py` in the plans repo; it never lands
in cleverly-tmle.

### 4.4 Pages

`scope-and-refusals.md`: "Missing-outcome natural-course contracts" (`:171-252`) and
"Missing-outcome arm-indexed contract" (`:253-327`) lose the moved rows, which go to "Experimental
compositions" on the support page; "Not written yet" (`:76`) keeps the B rows; "How to read a
refusal" (`:7-75`) says an unvalidated composition returns a labelled result.

## 5. Tests

### 5.1 New and changed tests

| component that can vanish | witness | mutation control |
| --- | --- | --- |
| a supported fit unmarked (M9) | the `canonical-tmle` configuration at n=200: `summary()` and `repr` text exactly, and `to_frame()` and `to_dict` less `support` at `rtol=1e-10` (m3), against golden copies generated on origin/main and committed under `tests/unit/golden/rm42b/` | delete its row from `ROWS` in the test: the label turns experimental and the summary differs |
| the label at every surface | an experimental point fit (stacked `TMLE` on a `Static` regime) and an experimental longitudinal fit (in-sample `LTMLE`, 40 clusters) show the marker in `repr`, `summary`, `to_dict`, `to_frame`, `curve`, `incidence_total`, a `CoverageStudy` summary, variable importance, an E-value row, an assessment item, the bootstrap line, the band header; a C-TMLE OAT fit shows its point label (M4) | `combine_support` patched to return its first input as supported |
| precedence (B1) | (a) `SequentialGComputation` with a non-GLM learner and estimated weights: status `adaptive_baseline_plugin`, `ci` raises; (b) `LTMLE` at 15 clusters reading a constant node: the parameter is `constant_node_plugin`, `ci` raises; (c) a contrast of that parameter: same | patch `precedent_status` to one tier in table order: each of (a)-(c) fails |
| shown status | `DRTMLE(guard=("Q","g"))` with estimated weights: `ci` answers, `inference == "estimated_weight_plugin"`, label experimental with the `shown_reason` | set `interval="withheld"`: `ci` raises |
| few-cluster t (B2) | J=5: `ci` uses `t(3)` and is wider than `wald_ci(..., df=None)` of the same curve; J=2: `no_cluster_variance_plugin`, `ci` raises; fold-evaluated with V=5 at J=5 raises the existing `_preflight_cluster_validation_folds` refusal (m1) | restore the floor 10 in `cluster_reference_df`: J=5 raises `ValueError` |
| J >= 10 unchanged (B2) | J in {10, 20, 39, 40}: `summary()` text exact and `to_dict` less `support` at `rtol=1e-10` against the origin/main golden copies | — |
| repeats (M1) | a supported `repeats=3` fit keeps its row's label on every estimate; its `_derived` RR takes the RR's own classification (m5) | drop the `support` copy in `median_estimates`: label becomes `UNCLASSIFIED` |
| bootstrap persistence (M2) | a C-TMLE fit with `n_bootstrap=20` saved and loaded through `pickle`, `joblib` and `dumps`/`loads` (`_inference_status_support.py:270-277`) keeps `diagnostic=True` and prints the diagnostic line | set `diagnostic` to `False` after load: the line changes |
| row keys | each pinned option: canonical DR-TMLE matches `D01`; `reduction="bivariate"` gives experimental naming `reduction` | one case per option |
| learner class | a row with `learners={"outcome": LinearRegression}` admits it and labels a subclass instance experimental | — |
| known factors | the `#62` shape matches `G21`; both factors declared does not | — |
| row mapping | `test_support_rows.py` (3.6) | 3.6 |
| two shown statuses (m4) | DR-TMLE with estimated weights at 7 clusters: the label reason names X50 and X54 | drop the reference clause of 3.2 step 6 |
| retarget conditions (m6) | a positivity sweep of a moved-site fit keeps the condition text in its label | skip the preflight in `retarget` |
| bootstrap licence (m2) | each design the old constants licensed maps to a row with `bootstrap` | remove `bootstrap` from that row |
| families | each family the classifier emits has a `FAMILY_THEORY` anchor in `evidence.md` | delete one entry |
| refit and retarget | `_derived` RR on a clustered stacked P1 fit is experimental; a refute refit on a 12-cluster subset reclassifies; a bootstrap replicate never calls `classify` (counter) | make `_bootstrap_point_estimates` call `retarget` |
| A before B (M7) | a fit that breaks an A rule and then a B rule raises the B refusal | swap the two branches |
| moved sites | per moved site: the fit runs, label experimental, reason = old condition, evidence = old roadmap id | revert one site to a raise |
| B4 table | 6.3 | 6.3 |
| persistence | `assert_round_trips` (`_inference_status_support.py:280`) gains `support` on estimates, bootstrap and band, and `config.support_key`, for an experimental point and longitudinal fit | drop `support` from a loaded estimate |

### 5.2 Tests that change

`test_inference_status_registry.py:102`, `:108`, `:125-165`; `test_inference_status_reach.py`;
`test_estimated_weight_status.py`; `test_cluster_status.py`; `test_longitudinal_cluster_status.py`;
the bootstrap-name tests; `test_capability_row_predicates.py`; and (m5)
`test_arm_indexed_stacked_mar.py`, `test_cross_fitted_missing_off_contract.py`,
`test_natural_course_boundary.py`, `test_population_intervention.py`, `test_refusal_paths.py`,
`test_capability_row_sweep.py`, `test_drtmle_missing.py`, `test_outcome_adaptive_status.py`, and
every `pytest.raises` on a moved site.

### 5.3 Study question

Expected: no regeneration. Evidence (m8), recorded in the progress file: every study row reads
`plugin_*` through `reported_inference` (`tests/studies/evidence/schema.py:46-76`); no study catches
`CapabilityError`; no study declares estimated weights (`grep -l weights_estimated tests/studies/*.py`
is empty); study cluster counts start at 10 (point, `clustered_few_cluster_tmle.py:90`) and 20
(longitudinal, `few_cluster_crossfit_ltmle.py:63`), so the B2 change touches no committed cell.
After G4 and after G5, run `python_phase_identity` against an origin/main worktree (`--phase
primary`, then `--phase properties --mode budget` and `--mode payload`). Its limit: it covers
capped modules, batch modules and truncated loops only. A difference names a reader to fix; a
difference in a result value stops the work for a report.

## 6. The B4 disposition table

### 6.1 Scope

Positive red rows: property rows with role `positive`, truth rows whose implementation starts with
`cleverly`, and paired rows (`red_cells.py:836`, `:650`, owners `:585`). Count at 5a8b31c: 119 of 172
red rows (72 property, 42 truth, 5 paired) in 30 studies; 54 are F19 and 9 are F18.

### 6.2 Format and build

```python
# tests/studies/evidence/support_dispositions.py
@dataclass(frozen=True)
class Disposition:
    row: str
    kinds: tuple[Kind, ...]
    disposition: Literal["supported with a stated limit", "experimental", "withheld (status)"]
    limit: str            # printed in the row note; empty unless "supported with a stated limit"
    flag: str = ""        # non-empty: Eric decides (Q6)

DISPOSITIONS: Mapping[RedKey, Disposition]
DECISIONS: Mapping[RedKey, str]   # Eric's answer per flagged key
```

Kind per row:

| red row | kinds |
| --- | --- |
| `interval_calibration/*` except `boot_*` (21 less 3) | `wald` (`wald_t` under a t-reference cell) |
| `interval_calibration/boot_*` (3) | `bootstrap` |
| `few_cluster_reference/*` (3), `clustered_inference/*` (1) | `wald_t`, `wald` |
| `simultaneous_coverage/*` (10) | `band` |
| `root_n_and_efficiency/*` (8) | `point`, `wald` |
| `double_robustness/*` (7), `double_robust_contraction/*` (2), `sequential_double_robustness/*` (1), `targeting_necessity/*` (2), `selector_necessity/*` (6), `generated_design/*` (6) | `point` |
| `type_i_error/*` (4), `power/*` (1) | `test` |
| paired (5) | `wald` |
| truth (42) | from the failing leg in `performance-tests.csv`: bias → `point`, coverage or SE ratio → `wald`; both → both |

The owner picks the row by hand from the study's registered rows. Test 4 of 3.6 checks the pick. Defaults by owner:

| owner | default | flag |
| --- | --- | --- |
| F18, F19 | withheld (status) | through Q1 |
| `band-finite-sample`, `strata-boundary-mean`, `X13-finite-sample`, `mtp-point-calibration`, `mtp-longitudinal-limits`, `F1-power-design`, `X4-finite-sample`, `F4-calibration-draws`, `composite-high-arm`, `RM18-ordinary-weighted`, `RM18-fixed-weights`, `RM18-boundary`, `X8-identity-small-stratum`, `X8-drtmle-small-stratum`, `X16-plugin-variance`, `RM18-comparator-density` | supported with a stated limit: the owner's reading (finite sample, no defect) with the measured numbers | none |
| `X20-bootstrap` crossfit cells (SE ratio 1.17 to 1.33) | experimental | none |
| `X20-bootstrap` clustered cell (coverage 0.912 to 0.934) | experimental | yes |
| `X8-logit-small-stratum` (SE ratio 0.78 to 0.94) | experimental | yes |
| `X8-drtmle-one-sided-bias`, `RM18-one-sided-bias` | experimental | yes |
| `F28` informative-size t cells (bias 0.11 to 0.13, SE ratio 0.83 at J=10) | experimental | yes |
| `F27` boundary truth rows (coverage 0.894, SE ratio 0.82) | experimental | yes |

`python -m tests.studies.evidence.support_dispositions --draft` prints the entries; G6 commits them
with Eric's decisions; `RM42b-progress.md` holds the draft for the post to Eric.

### 6.3 Test

`tests/unit/test_support_dispositions.py`:
1. one entry per positive red row, and each entry is a current positive red row;
2. each entry's row exists and lists each of its kinds, except `withheld (status)` entries, whose
   row must hold the withheld status's engine;
3. each flagged entry has a `DECISIONS` value;
4. the support page prints each `limit` in its row note (generated-block byte check).
Mutation: drop an entry (1 fails); add a control-role row (1 fails); blank a decision (3 fails).

## 7. Documentation (STE rules of CLAUDE.md)

| page | change |
| --- | --- |
| new `docs/technical-reference/support.md` | generated rows table, option allowlist, exemptions, mixed-family rule, "Experimental compositions", how to read the label |
| `docs/technical-reference/inference.md:95-191` | `interval` shown or withheld; two-tier precedence; `supplies_inference`, `is_labelled`; `to_dict` contract (`:97-99`, `:128`); the few-cluster floor 3 and `t(J - 2)` |
| `scope-and-refusals.md` | 4.4 |
| `docs/architecture-invariants.md:43` (m4) | an experimental label makes no coverage claim; cite Eric's 2026-10-15 14:07 decision |
| `docs/architecture-invariants.md:149-199` | two tiers; `combine_support`; `median_estimates` carries `support`; the classifier reads nothing fitted |
| `docs/user-guide/results-assessment.md:77-81` | `support` and the marker |
| `docs/roadmap.md` | RM42 (`:520`) and "Classify the analysis" (`:380-388`): no opt-in; an interval shows with the label where one can be computed (Q8) |
| `README.md:126` | the bullet goes |
| `docs/examples/*.ipynb` (m3) | re-execute all 10 with `python scripts/execute_notebook.py <path>`, because every frame gains `support`; check doctests that print frame columns |
| docstrings | `ParameterEstimate`, `BootstrapSummary`, `SimultaneousBands`, `StatusRecord`, both results |

Then `python -m tests.prose`, `--update`, judge each finding, `nox -s docs`.

## 8. Phase 1: the measurement (stop point)

Phase 1 is G1, G2a and G2b. It changes no output. With `REC=$SCRATCH/rm42b-rec`:

```text
CLEVERLY_SUPPORT_RECORD=$REC/fast pytest -q -n auto --dist loadgroup
for nb in docs/examples/*.ipynb; do
  CLEVERLY_SUPPORT_RECORD=$REC/notebooks/$(basename "$nb" .ipynb) \
    python scripts/execute_notebook.py "$nb" --check
done
CLEVERLY_SUPPORT_RECORD=$REC/cases pytest -q tests/unit/test_support_rows.py
for d in tests/canonical/*/regenerate.py; do   # each registered study's primary phase, once
  m=$(dirname "$d" | tr / .)
  CLEVERLY_SUPPORT_RECORD=$REC/studies/$(basename "$(dirname "$d")") python -m "$m.regenerate" \
    --replicates 1 --skip-reference --skip-properties --output "$SCRATCH/rm42b-out" \
    --cache "$SCRATCH/rm42b-cache"
done
python -m tests.studies.support_measurement --records $REC --out $REC/measurement.md
```

The studies table comes from the row cases and from one primary-phase run per study (one
replicate, no reference, no properties, output outside the repository). Every recorded runner key
must equal a case key of a row naming that study (3.6); mismatches are listed. Records are per process; `support_measurement` dedupes by
(source, key) for distinct keys and keeps call counts per process.

Record in `cleverly-beta-plans/RM42b-progress.md`:

| table | rows |
| --- | --- |
| fits by label | source (fast suite, each notebook, each study) × supported / experimental: distinct keys and calls |
| experimental keys | key, nearest row, differing axes, inventory U-group |
| withheld to shown | per status, fits whose interval moves to shown under the default and under the Q1 alternative |
| bootstrap and band flips | per 3.4 row |
| group-A reach | each 4.2 A and flagged site: calls that reach it in the fast suite and notebooks |
| studies | each study whose runner keys classify experimental or match no case, with the scenario |
| B4 draft | 6.2 entries, flagged lines marked |
| 5.3 evidence | the grep results |

Stop point: post to Eric through the coordinator the counts, the B4 draft with its flagged lines,
and Q1 to Q8. G3 does not start before Eric answers Q1, Q4 and Q6 and accepts or edits the B4
table. The 4.3 probes run in G5, after that answer.

## 9. Order of work (commit groups)

| group | content | phase |
| --- | --- | --- |
| G1 | `_support.py` types, key extraction, `classify`, `combine_support`, the record switch, the record calls at the entry points of 2.1 and at the 4.2 A and flagged sites; unit tests of key extraction and `combine_support` | 1 |
| G2a | `ROWS` and `CASES` for the point rows (T, D, C) | 1 |
| G2b | `ROWS` and `CASES` for the longitudinal rows (G); `EXEMPT_STUDIES`, `OPTION_ALLOWLIST`, `FAMILY_THEORY`; `test_support_rows.py`; `support_measurement.py`; the B4 draft script; the run; the progress file; the post. **Stop** | 1 |
| G3 | statuses and label together (m7): `StatusRecord` fields, `STATUS_RECORDS`, two tiers, `shown_reason`, the B2 path, `no_cluster_variance_plugin` (member, order, `inference.md` row), every 2.2 site, `ParameterEstimate.support`, the stamp, `median_estimates`, derived estimates, marker, `to_dict`; tests of 5.1 rows 1-7 | 2 |
| G4 | `BootstrapSummary.diagnostic` and `support`, band `support`; persistence; round trips; the 5.3 identity run | 2 |
| G5 | `Preflight`; the 4.3 probes; the moves of 4.2 one file at a time; capability rows; 5.2 tests; the identity run again | 2 |
| G6 | `support_dispositions.py` with Eric's decisions; its test; row notes | 2 |
| G7 | section 7, notebooks, prose ledger, fast suite, `nox -s docs`; implementation review; PR | 2 |

In-flight rows: X58 adds its per-arm OAT row with `learners={"outcome": ParametricOutcome,
"treatment": ParametricMechanism}` after this merges (X58-plan 3.3, 7 step 6); its
`stack_failure_plugin` declares `code=INVALID_DECLARATION` and `interval="withheld"`. X22 and X33
options join `engine_options`; the option test fails until each has a row or an allowlist entry. A
newly registered study fails `test_support_rows.py` until a row with a case names it, or it is
exempt; the TRACKER merge checklist says so.

## 10. Open questions for Eric

| # | question | recommendation |
| --- | --- | --- |
| Q1 | (card posted) show the interval at `working_mechanism_plugin`, `generated_design_plugin`, `adaptive_baseline_plugin`, `constant_node_plugin`? Each has measured or structural undercoverage (3.3) | keep withheld (this plan's default); the alternative is in 3.3 |
| Q2 | show the C-TMLE full-refit bootstrap? | keep diagnostic |
| Q3 | build a band beside `t(J - 2)` intervals, or after repeats? | no |
| Q4 | move `tmle.py:2207`, `:2332`, `:2024`, `ctmle.py:2347`, `study.py:3662`? | keep each a refusal |
| Q5 | an experimental configuration with no roadmap item has empty `evidence`. Reserve a grouped roadmap id (TRACKER reservation) per U-group? | leave empty in RM42b; decide after the counts |
| Q6 | the flagged red cells of 6.2 | experimental with the measured number in the reason |
| Q7 | notebooks that become experimental: move to a covered configuration, or show the label? | move where a one-line change does it |
| Q8 | the roadmap wording of RM42 (a) and "Classify the analysis" | approve in the PR |

## Appendix A: commands

A.1 Studies: `.venv/bin/python -c "from tests.studies.evidence.registry import registered; [print(i, r.slug, r.runner_module, r.properties_module) for i, r in enumerate(registered(), 1)]"`.
Output at 5a8b31c: 71 studies; 1-41 are point-treatment and C-TMLE/DR-TMLE studies through
`incremental-interventions`, 42-71 start at `canonical-ltmle`.

A.2 Refusal codes, run from cleverly-tmle with `.venv/bin/python -I scan.py out.json`:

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

Output: 442; `INVALID_DECLARATION` 182, `IMPLEMENTATION_GAP` 170, `API_REDIRECTION` 48,
`DIFFERENT_ESTIMAND` 29, `INFERENCE_GAP` 13.

A.3 Positive red rows: iterate `red_rows(r, frames(r))` over `registered()` and count property rows
with role `positive`, truth rows whose role starts with `cleverly`, and paired rows. Output: 119
(72, 42, 5); owners F19 54, F18 9.
