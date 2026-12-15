# X131 Part C registration design (2026-12-07)

The declared run of `longitudinal-calibration` (cleverly-tmle f31e6f09 on `claude/x131c-declared`,
declared at b07f56f7) passed every gate: no red cell, no defect suspect, M1 to M4 green, LC green with
its unit-sum contrast at 0.172 (so clustering is shown to matter on that law). This note says what
the result licenses and how the path readings ask for it. Plan-C rev 4 section 3 says only
"verdict licences through `resolve(...)` with the new instruments"; this note fills that in.

## 1. Instruments, kinds, rules

| constant | value |
| --- | --- |
| `PATH_PIT_INSTRUMENT` | `"path_pit"` (the global reading, `censored_pit()` on a path family) |
| `PATH_STEP_INSTRUMENT` | `"path_step"` (the per-step reading, `local_calibration()` on a path family) |
| `PATH_PIT_KIND`, `PATH_STEP_KIND` | `"longitudinal:path_pit"`, `"longitudinal:path_step"` |
| rules | the clock: `"survival"`, `"censoring"`, `"visit"` |

There are two instruments, one per reading, rather than one per family. The family split is the
scope's `methods` axis. Reusing Part A's and Part B's instruments would put two different
statistics under one rule name, and their sentences and theory differ. `_plain_inference` names
the two instruments ("a path censored PIT reading", "a per-step calibration reading"). The
study's property family `path_calibration` joins `ENDPOINT_GATED_PROPERTIES`. As for Part B, each
published row's verdict is recomputed through the driver's `reading_verdict`.

## 2. Rows (`_path_calibration_rows()`, appended after `_censored_pit_local_rows()`)

A row licenses a (reading, clock) on a family only when the study has a passing **fitted** size
cell for that composition and a passing power cell for that reading and clock in that family.

| instrument / rule | methods | size cells | power cell | licensed |
| --- | --- | --- | --- | --- |
| path_pit / survival | LTMLE, SurvivalCTMLE | LF1, LF5, LF6 | LF4h 0.984 | yes |
| path_step / survival | LTMLE, SurvivalCTMLE | LF1, LF5, LF6 | LF2 0.965 | yes |
| path_pit / censoring | LTMLE | LF1, LF5, LF7 | LF4c 0.875 | yes |
| path_step / censoring | LTMLE | LF1, LF5, LF7 | LF3 0.992 | yes |
| path_pit / survival | ContinuousLongitudinalTMLE | CF1 | CF5d 0.947 (n = 4,000) | yes |
| path_step / survival | ContinuousLongitudinalTMLE | CF1 | CF2 0.899 | yes |
| path_pit / censoring | ContinuousLongitudinalTMLE | CF1 | CF5c 0.969 (n = 8,000) | yes |
| path_step / censoring | ContinuousLongitudinalTMLE | CF1 | CF3 0.858 | yes |
| path_step / visit | ContinuousLongitudinalTMLE | CF1 | CF4 0.900 | yes |
| path_pit / visit | ContinuousLongitudinalTMLE | CF1 | none (M2 is a code mutation, not a misfit) | **no**: descriptive |

The following stay descriptive.

- **`SurvivalCTMLE`'s censoring clock.** It was declared descriptive (plan-C 2.2): LF6 reads
  per-step 0.88 because the collaborative selection may drop a covariate.
- **`SDR`, `IPSI` and `SurvivalDRTMLE`.** They read the same arrays (witness-tested), but no
  fitted size cell measured them. The method axis keeps them out.
- **The continuous-time visit clock's global reading.** Its size passed (CF1 0.009, CO1 0.048,
  CO2 0.057), but no misfit power was measured. A verdict of "passes" would imply a power that no
  cell shows.

The study tuple of each row is the study id, then its size and power cells as `cell/reading`. The
oracle cells (LO1, CO1, CO2) are study-level gates, as in Part A, and not cited per row.

**Scope (longitudinal rows).**
- `estimand_kinds` is the instrument's kind, and `inference` is the instrument.
- `outcome_families`, per rule:
  - survival: `{"survival", "competing_risks"}` (LD and LT1 are survival, LT is competing risks);
  - censoring: those two plus `"binomial"` (LF7's end-of-study outcome; check the value
    `_longitudinal_configuration` returns there).
- `treatment_kinds {"discrete"}`, `arms {2}`, `known_mechanism {False}`, `weighted {False}`.
- `cross_fitting {"folds=10"}`, `in_sample_adaptive=False`, `coarsened=True`.
- `nodes {6}`: every LD and LT cell has six nodes.
- `n_min 2000`, no `n_max` (L1LD reads at n = 8,000).
- `covariates_per_row_max 0.0035` (LD: W, L1 and five later L columns, 7 / 2,000).
- `observed_share_range`: see the next block.
- `clusters_min`: survival rules 200 (LC: 200 clusters of 10, cluster-summed, green); censoring
  rules `None`, so a clustered fit is descriptive (LC's censoring reading was declared
  descriptive).

**Scope (continuous-time rows).**
- `methods {"ContinuousLongitudinalTMLE"}`, `nodes {None}`, `cross_fitting {"folds=10"}`.
- `n_min 2000`, `clusters_min None`.
- `causes` as CT's.
- `covariates_per_row_max`: CT's width over 2,000.
- `observed_share_range` per clock (see the next block).
- The CF5 sentences say that the drift power was measured at n = 4,000 (death) and n = 8,000
  (censoring). They quote P0's n = 2,000 rates beside it: censoring 0.05 to 0.21, death at most
  0.77.

**Observed share** (`FitConfiguration.observed_share`). It is the clock's own `mean(clock.fired)`:
the share of its paths that fire. A path is a unit, or one gap between visits on the visit clock.
This is the value the run recorded per key (`record_<clock>_fired`). The ranges are those of the
fitted size cells, rounded outward to 1e-4:

| clock | longitudinal (cells) | continuous time (CF1) |
| --- | --- | --- |
| survival | 0.3105 to 0.5600 (LF1, LF5, LF6) | 0.3095 to 0.3810 |
| censoring | 0.2085 to 0.4510 (LF1, LF5, LF7) | 0.0950 to 0.1535 |
| visit | n/a | 0.5028 to 0.5552 (per-step row only) |

The registry test recomputes the ranges from `property-replicates.parquet`, as Parts A and B do.

## 3. Configuration and wiring

- **`path_calibration_configuration(result, clock_name, clock, *, step: bool)`** in
  `_interpretation.py`.
  - On `longitudinal` it starts from `_longitudinal_configuration`'s axes (method, outcome family,
    treatment kind, learners, folds, n, width, clusters, nodes, arms, coarsened). It then replaces
    `estimand_kind`, `inference` and `observed_share`, and sets `min_event_count=None`.
  - On `continuous_longitudinal` it reads the same axes off `result.estimator` and `result.data`:
    the folds from `n_folds` when `cross_fit`, otherwise "off".
  - It raises on a result-shaped stand-in, and the caller then reads the clock as descriptive. The
    study's CT readings come from stand-ins, but their recorded p-values do not depend on the
    licence.
- **`_path_pit`.** When the p-value is set, the fit is cross-fitted and `bins == DEFAULT_BINS`, it
  calls `resolve(PATH_PIT_INSTRUMENT, curve, fit)`:
  - licensed: `passed = p >= PIT_LEVEL`, plus `scope_sentence`;
  - otherwise: `reason` is the resolution's sentence.

  It replaces `PATH_UNSTUDIED_TEXT`. The clock's notes are still appended.
- **`_path_local`.** The same, with the default regressor only, and `LOCAL_LEVEL`. Any other
  regressor keeps `OTHER_REGRESSOR_TEXT`.
- **The `PATH_UNSTUDIED_TEXT` constant.** It is deleted if nothing else uses it.

## 4. Registration and docs (as Part B)

- **Evidence wiring.**
  - `registry.py`: `LONGITUDINAL_CALIBRATION`.
  - `_support_rows.EXEMPT_STUDIES`.
  - `asymmetric_audit.py`: "X131 Part C at b07f56f7".
  - `interval_audit.NOT_INTERVALS`: `("longitudinal-calibration", "path_calibration")`.
  - `document.py`: the family set.
  - `descriptions.py`: the `_LC_*` laws, roles, rules and cells.
  - `test_method_evidence.py`: the gated family, and the verdict recompute.
  - `tiers.py`: the new registry test.
- **New `tests/unit/test_longitudinal_calibration_registry.py`.**
  - The rows, scopes and containment of every passing fitted size cell.
  - The ranges, recomputed.
  - The descriptive compositions (the SurvivalCTMLE censoring clock, SDR, the visit clock's global
    reading, a clustered censoring clock).
  - The rates quoted in the sentences.
  - A refit of one LF1 key through the public `censored_pit` and `local_calibration`: the recorded
    p-values, licensed, with the sentence.
  - One CF1 key through a full fit, via `ct_standin_matches`' path: licensed.
  - An explicit regressor prints no verdict.
  - The phrases of the page, the grid row and the reference.
- **Docs.**
  - The new page `method-evidence/longitudinal-calibration.md`, its index entry, its grid row and
    a fixture README.
  - `longitudinal-tmle.md`: the calibration section's registered scope.
  - `continuous-time-survival.md`, if it states the longitudinal readings are unstudied.
  - `roadmap.md`: lines 153 and 1626 to 1631, "Part C ships", and the item's status.
  - The licence sentence in `nuisance-learners.md`.
  - `validation-methods.md` and `technical-reference/index.md`.

## 5. Questions for the review

1. Should a row license a reading with no fitted size cell for that method, where the method reads
   the same arrays? This applies to `SDR`, `IPSI` and `SurvivalDRTMLE`. Proposed: no.
2. Should `nodes` be `{6}`, or unrestricted? Every cell ran six nodes. The per-step design grows
   with the nodes. Proposed: `{6}`, the measured value.
3. Should the clustered survival readings be licensed from LC, an oracle cell (true hazards given
   each unit's own history), with no fitted clustered cell? Proposed: yes, with
   `clusters_min = 200`, and the sentence saying it was measured on true hazards.
4. Should the visit clock's global reading stay descriptive (size measured, no misfit power)?
   Proposed: yes.
5. Should the continuous-time global rows be licensed at n ≥ 2,000 although their power cells ran
   at 4,000 and 8,000? Proposed: yes, with the sentence quoting both the measured n and P0's
   n = 2,000 rates. Power does not bear on a false alarm, and size passed at 2,000.

## Rev 2 (after `registration-C-review.md`: 0 blockers, 6 majors, 8 minors, 2 nits)

`check_scope_containment` requires each combination of a row's categorical axes to have both a passing
size cell and a passing power cell, and `n_min` to be at least the smallest passing cell's `n` of each
kind. That rule, together with M1, M2, M5 and M6, narrows the licence to the laws on which power was
measured. Implemented at cleverly-tmle be748684.

| finding | adopted |
| --- | --- |
| M1 | The outcome family of an LT fit is `"competing"`. With no competing-risk power cell, that family is out of the rows. `_PLAIN_FAMILIES` names it. |
| M2 | Clustered fits stay descriptive (`clusters_min None`): no power cell is clustered, so containment refuses any cluster bound. The page reports LC (0.0525 and 0.0535 with cluster sums; unit sums 0.172 global and 0.068 per step). |
| M3 | The configuration reads the weights, and `weighted {False}`. |
| M4 | A fit whose treatment is decided at more than one node prints `PATH_DECIDED_TEXT` before the registry is asked. The sentences say "decided at baseline and held". |
| M5 | The CT global censoring row has `n_min = 8000` (CF5c) and the CT global survival row has `n_min = 4000` (CF5d), as containment requires. No P0 rates are quoted. |
| M6 | The LTMLE rows cover LTMLE with a hazard model on survival panels only (law LD: size LF1, power LF2 to LF4). SurvivalCTMLE (LF6), competing risks (LF5) and the end-of-study censoring clock (LF7) stay descriptive, and their measured sizes are on the page. `path_method` tags other forms (`LTMLE:iterated_mean`, `LTMLE:sdr`). |
| m1 | The visit range starts at 0.5027. |
| m2 | The CT rows set `causes {2}`, the outcome family `competing_risks` and the width 0.0015 (W1, W2, L). `coarsened` is True on both families. |
| m3 | `_share_axis_problems` requires an observed-share range on the path kinds. The plain wording names visits. |
| m4 | Declared or constant censoring nodes set `known_mechanism=True`, so such fits are descriptive. |
| m5 | On a licensed reading the clock notes go to `caveats`; they go to `reason` only when no verdict prints. |
| m6 | `_longitudinal_axes` takes no estimand. A stand-in with no fitted estimator reads as unreadable, with no broad `except`. The registry test refits LF1, LF5, LF6, LF7 and CF1. A smoke of LF1, LO1 and CF1 keys reproduces their records exactly. |
| m7 and m8 | Stated on the page and in the sentences. |
| n1 and n2 | Done. `riesz_tmle` is tagged `LTMLE:riesz_tmle`, so it is descriptive. |

Licensed rows:
- LTMLE global and per-step, on the survival and censoring clocks;
- CT per-step, on the survival, censoring and visit clocks;
- CT global survival, at n ≥ 4,000;
- CT global censoring, at n ≥ 8,000.

Descriptive:
- the CT global visit reading;
- SurvivalCTMLE, competing risks, end-of-study outcomes, clustered and weighted fits;
- declared censoring nodes;
- treatment decided at more than one node;
- SDR, IPSI, riesz and SurvivalDRTMLE.
