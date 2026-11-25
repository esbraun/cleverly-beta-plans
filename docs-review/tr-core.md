# Docs review: technical reference core pages

Scope: `docs/technical-reference/{index,evidence,inference,validation-methods}.md` in
`esbraun/cleverly-tmle` at `origin/main` d30703e6. Reviewer: the tr-core thread. No docs or code
were edited and no PR was opened.

## Summary

The four pages are unusually clean mechanically. Every file path, anchor, test name, ALL-CAPS
constant, status-table row (`STATUS_RECORDS` against the inference.md table) and study count that I
checked resolves (for example the `vector_mtp`, `projection_*`, `score_assessment*` and
`targeting_curves` claims against `tests/canonical/*/*.csv`). No text still describes removed
non-TMLE extensions or `glmstar`. The findings are therefore semantic drift and omissions, not
broken references.

Counts: 4 STALE, 5 MISSING-USE, 1 MISSING-PAGE. Sizes: 8 S and 2 M (U2, P1). The checks that
found nothing are listed at the end.

Suggested groups for roadmap rows:

| group | findings |
| --- | --- |
| A. Stale statements that mislead (one small PR) | S1, S2, S3, S4 |
| B. Continuous-time survival is thin on the shared pages | U1, U3, S3, S4 |
| C. Shared-inference page gaps | P1, U3 |
| D. Assessment page does not cover every result family | U2 |
| E. Small additions, low reader value | U4, U5 |

Confidence: every finding below was re-read against the cited line and code at d30703e6. Guesses
are marked **guess**.

## STALE

### S1. Vector-MTP comparator reported as pending (size S)

- Where: `evidence.md:68` (the `ey_policy` row).
- Text: "Its label is 'Python property evidence, with comparator runs pending', and the `lmtp` 1.5.4
  runs register later."
- Evidence: `method-evidence/vector-modified-treatment-policies.md` (status paragraph and table)
  says both phases ran, 20 of 20 `lmtp` truth tests and 20 of 20 paired rows pass, and the label is
  "comparator-backed". `tests/canonical/vector_mtp/equivalence.csv` has 20 rows, all passed;
  `performance-tests.csv` 40 of 40; `properties.csv` 36 of 36. `index.md:29` already says
  "comparator-backed ... 20 paired `lmtp` rows".
- Fix: rewrite the sentence to the comparator-backed label and the 20 paired rows, as `index.md:29`
  does. Check `ate_policy` (line 69) for the same carry-over.

### S2. "ships seven operations" for the refuter, which ships ten (size S)

- Where: `validation-methods.md:2976` ("ships seven operations. Six test the implementation"). The
  table that follows lists nine.
- Evidence: `_KNOWN_TESTS` in `src/cleverly/validation/refute.py:848-859` names ten tests:
  `placebo`, `random_common_cause`, `subset`, `negative_control_outcome`, `dummy_outcome`,
  `simulated_outcome`, `bootstrap_measurement_error`, `bootstrap_stability`, `plasmode`,
  `future_treatment`. `future_treatment` has its own subsection (`validation-methods.md:3682`)
  but no row in the table at 2983-2993.
- Fix: state ten (or drop the count), add the `future_treatment` row, and say which of the ten run
  by default (`DEFAULT_TESTS` is `placebo`, `random_common_cause`, `subset`, `refute.py:193`).

### S3. Replay failure text names an error and a roadmap part that no longer exist (size S)

- Where: `validation-methods.md:2423-2424`, under "Continuous-time survival replay".
- Text: the engine's "initial survival reaches zero" error "grows with gamma. ... the work planned
  under X6 part (a) removes that error."
- Evidence: no source line contains "reaches zero" for the survival engine. The refusal is
  `SURVIVAL_UNDERFLOW` (`src/cleverly/survival/engine.py:757`, message at `engine.py:1604-1610`:
  "The initial survival falls below 1e-250 before the last time a target reads"). The X6 table in
  `docs/roadmap.md:738-742` starts at part (a2); there is no part (a).
- Fix: quote the real refusal and its 1e-250 floor, and point at the X6 item that now owns replay
  cells that fail this way, or say none does. **Guess:** high-gamma replay cells still fail with
  this refusal; I did not run one.

### S4. The simultaneous band is described as on by default for every estimator (size S)

- Where: `inference.md:798` ("`simultaneous=` ... It is on by default"), `inference.md:799`
  ("10,000 by default on every engine"), `inference.md:805` ("the same for ... every estimator and
  `Inference`").
- Evidence: the default is `False` for `ContinuousSurvivalTMLE`
  (`src/cleverly/survival/engine.py:547`), `SurvivalCTMLE` (`longitudinal/collaborative.py:1739`,
  and the refusal text at line 248: "SurvivalCTMLE builds no simultaneous band") and
  `SurvivalDRTMLE` (`longitudinal/drift.py:1645`). It is `True` for `TMLE` (`estimators/tmle.py:1490`),
  `LTMLE`, `SDR`, `IPSI`, the sequential baselines and the structural estimator.
  `continuous-time-survival.md:239` says the band is opt-in there.
- Fix: say the band is on by default for the point and sequential estimators, opt-in for
  `ContinuousSurvivalTMLE` and `SurvivalDRTMLE`, and refused for `SurvivalCTMLE`. A one-row table
  by estimator is enough.

## MISSING-USE

### U1. The E-value pages omit the continuous-time survival fit (size S)

- Where: `validation-methods.md:2450-2468` (the E-value path table) and `:2951-2960` (the scope
  rule, which names only "two static-regimen risks of a `TimeToEvent` fit").
- Evidence: `src/cleverly/sensitivity/evalue.py:564-609` (`_select_continuous`) admits the risk
  ratio of two arms' risks at one cause and time of a `ContinuousSurvivalResult`, exact, with the
  confidence-limit E-value descriptive because no study registers it.
  `continuous-time-survival.md:385-388` and `:414` state this.
- Fix: add one row to the path table and one clause to the scope rule, linking
  `continuous-time-survival.md`. Also say which other sensitivity operations that family runs; the
  capability table (U2) gives them.

### U2. `validation-methods.md` claims to account for every instrument but leaves out four result families' operations (size M)

- Where: `validation-methods.md:3` ("accounts for every instrument"); the status-contract section
  `:682-812` and the scope rule `:2951` describe only point and longitudinal behaviour.
- Evidence: `ASSESSMENT_CAPABILITIES` (`src/cleverly/assessment.py`) has 47 rows over seven
  families (`point`, `longitudinal`, `structural`, `augmented_trial`, `effect_modification`,
  `continuous_survival`, `dose_response`). Running it:
  - `calibration`, `modifier_stability`, `risk_comparison`, `stability`, `targeting_curve` exist
    only for `effect_modification`. They appear in `conditional-effects.md` and nowhere on
    `validation-methods.md` (`targeting_curve` has 0 mentions there, 10 in conditional-effects).
  - `dose_response` and `augmented_trial` have 0 mentions on the page. Their rows are:
    `nuisance_models`, `score_equations`, `support` run; `refute` unavailable for both;
    `truncation_curve` not applicable (dose response) and unavailable (augmented trial);
    `corrections` not applicable (dose response) and run (augmented trial).
  - `refute` runs for `point`, `longitudinal`, `structural` and `continuous_survival` only.
  - `structural` runs only `refute`; `nuisance_models` and `support` are unavailable.
- Fix: add a "Which operations each result family runs" table (seven columns, eleven operations,
  generated from `ASSESSMENT_CAPABILITIES` by a test that pins it, as the status table is pinned),
  with a link to the family's own page for each cell. Narrow line 3 to what the page covers.

### U3. Inference page lacks a pointer to the variance rules each method owns (size S)

- Where: `inference.md:1103-1112` ("What is not on this page" lists two rules).
- Evidence: `VarianceSource` (`src/cleverly/inference/policy.py:56`) has five literals:
  `influence_curve`, `policy_weighted`, `predictable_variation`, `boundary_node`, `jackknife`.
  Only `jackknife` has a section on `inference.md` (`:687`). The other three rules are defined
  elsewhere: switched variance in `continuous-time-survival.md:162` and `:499`, boundary-node
  supplement in `longitudinal-tmle.md:1093`, policy-weighted in `longitudinal-tmle.md:2731`.
  `inference.md` never says `ContinuousSurvivalTMLE` or `variance="switched"`, and mentions
  `variance_source` only for the jackknife (`:729`).
- Fix: add one row per owned rule to the "What is not on this page" table, and one sentence naming
  the `variance_source` column and its five values.

### U4. DR-TMLE follow-up foldwise studies are not linked from the implementation matrix (size S)

- Where: `index.md:54` (DR-TMLE row) links `dr-tmle-foldwise.md` only.
- Evidence: `method-evidence/dr-tmle-foldwise-n1500.md`, `multi-arm-dr-tmle-foldwise.md` and
  `stratified-dr-tmle-foldwise.md` exist with committed artifacts under
  `tests/canonical/{drtmle_foldwise_n1500,multi_arm_drtmle_foldwise,stratified_drtmle_foldwise}/`.
  `dr-tmle-foldwise.md:8` says its own study measured the default at n = 1,000 and 3,000 only;
  `multi-arm-dr-tmle-foldwise.md` says support row D12 rests on it. They are listed in
  `method-evidence/index.md` and `validation-grid.md` but not on `index.md`, `evidence.md` or
  `dr-tmle/index.md`.
- Fix: add the three links to the DR-TMLE row, with the configuration each one gates.
  **Guess:** low reader value; a reader who wants the evidence goes through the study index.

### U5. Default gamma grid of the marginal sensitivity bounds is not stated (size S)

- Where: `validation-methods.md:2597-2750` ("Marginal sensitivity model bounds").
- Evidence: `DEFAULT_GAMMA_GRID = (1.0, 1.5, 2.0)` (`src/cleverly/sensitivity/marginal.py:144`).
  The page names `breakdown` as the smallest grid gamma but never gives the default grid. It does
  state other defaults, such as the missingness grid (line 356) and the subset fraction.
- Fix: one sentence stating the grid and that `gamma=` replaces it. **Guess:** nit.

## MISSING-PAGE

### P1. No shared section on the full-refit bootstrap interval (size M)

- Where: `inference.md` has the column-renaming table (`:388-390`) and refusal rows (`:719`, `:897`)
  but no section on how the bootstrap interval is built.
- Evidence: `src/cleverly/inference/bootstrap.py` module docstring (lines 1-38) states the
  construction: full refit per replicate, whole-cluster resampling with distinct codes per draw,
  dropped replicates counted in `n_failed` and the interval conditional on the survivors,
  weights resampled with rows and not re-derived. `n_bootstrap=` appears in ten technical pages
  (13 times on `scope-and-refusals.md`, 12 on `longitudinal-tmle.md`) but each states its own
  piece. `bootstrap_interval="percentile"` and `"bca"` are documented only on
  `longitudinal-tmle.md:2000` and `continuous-time-survival.md:274`. BCa has no mention on
  `inference.md` and none on `validation-methods.md`.
- Fix: add a "Bootstrap" section to `inference.md` that defines the percentile and BCa limits,
  the dropped-replicate rule, cluster and weight handling, and the diagnostic naming already
  tabled, and link the per-method pages for their conditions and evidence.

## Checked and dropped

Each of these resolves correctly at d30703e6: every `method-evidence/` link and anchor on the four
pages; `STATUS_RECORDS` against the inference status table (16 rows, no extras); the "comparator runs pending" wording on `index.md` (every other pending row,
`mtp-pricing-censored`, `longitudinal-incremental-interventions(-dropout)`,
`eliminated-competing-events`, `targeting-curves`, match their study pages); the 27 rows of the
evidence manifest against `TestEvidenceManifest`; `CLUSTER_INTERVAL_FLOORS` and
`MINIMUM_FOLD_TRAINING_CLUSTERS`; the t reference (`max(df, 5)`, `small_sample_df`); the default
band (Mammen, logit, 10,000, `DEFAULT_BAND_*` in `inference/multiplier.py:345-348`);
`SurvivalCTMLE` refusing a non-default band reference; EP curve reporting no interval
(`estimators/ep.py:100`, stated at `conditional-effects.md:18`); the study-count claims for
`conditional_projection`, `projection_compositions`, `projection_evidence`, `score_assessment`,
`score_assessment_compositions`, `dose_response`, `targeting_curves`, `adaptive_tmle_trial` and
`continuous_survival_variance`; mentions of HAL and `glmstar` (none left); the refute parameters `seed_spread`, `noise_nodes`,
`sampling=`, `checkpoint=`, `negative_control_floor` (all documented).

Not checked: the 600 KB `validation-methods.md` was read by section, not line by line, so a stale
number inside a long derivation can remain. The Fix-9 MTP tail PR is not merged, so its pages were
out of scope.
