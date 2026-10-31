# X11 PR C study design review: `learned-rule-learners`

Reviewed: `X11-C-study-design.md` against `X11-plan.md` rev 2.1 sections 2.3 and 3 and decision 4,
the PR C implementation review ("Study design inputs"), and the PR A and PR B design reviews as
precedent. Code: worktree `/home/user/x11-pr-c`, branch `x11-pr-c` at 3ee6b2e (declaration) on the
PR C code (`git diff dcbf262..HEAD`): `tests/studies/_learned_rule_learners_law.py`,
`learned_rule_learners.py`, `learned_rule_learners_properties.py`, the `_learned_rule_law.py`
changes (`fold_rule`, `validation_rule`, `split_seeds`), `property_verdicts.COVERAGE_CONTROLS`,
`learned_rule_run.py`, and the design, harness, evidence-framework and method-evidence tests.
Reviewer: Opus, 2026-10-31.

No study was run. I re-read the pilot rows the record cites (`pilot/<loss>.parquet`,
`<loss>_n4000.parquet`), recomputed every pilot statistic and the sizing, checked the seeds and
the module list, and ran two throwaway pilots of my own to judge D1 (label 20263297, which no
declared stream and no earlier pilot reads; declared fit plus the paired plug-in fit, no control):
3,000 draws per loss at n = 1,000, and 2,000 more `blip` draws at n = 4,000. Rows are in the
session scratchpad under `review_c/`. The worktree is unmodified.

## Verdict: APPROVE WITH CHANGES

The design is sound, every gated verdict is powered, and D1 is a legitimate design choice, not
gaming, on the conditions in finding 1. Finding 1 must be fixed in the design record before the
run: the record's rationale overstates what the pilot shows, and the red-cell route at
n = 4,000 must be declared now so that the calibration size cannot move a second time. Finding 3
must be decided before the run, because one option adds a row column. Finding 2 (what the support
row and page may claim) and the rest land before registration and do not touch the run.

## What I checked and found correct

**Positives and controls.** Each `<loss>__declared` cell reads the 99% SE-ratio interval against
[0.93, 1.07] and the exact coverage interval against [0.92, 0.98] on the error `estimate - truth`
with the per-replication truth. The derived controls are the shared ones; the noise scale (the
limit-rule row-curve SD, 0.6632 and 0.6629, reproduced by quadrature) is the right one: the
pilot's sqrt(n) error SD at n = 4,000 is within 1% of it, so both derived controls land near 0.70.

**Pilot statistics.** I reproduce the record's table: SE ratio (mean SE / error SD) 0.9544 and
0.9708 at n = 2,000 (4,000 draws), 1.0094 and 0.9925 at n = 4,000 (2,000 draws), oracle ratios
0.951, 0.967, 1.007, 0.990, coverage 0.942, 0.944, 0.953, 0.951, control SE ratios 1.05, 1.05,
1.04, 0.99 and control coverage 0.11 to 0.27. No failure, no mismatch, two solver warnings, the
smallest fitted outer g 0.285. Errors are close to normal (excess kurtosis below 0.08), and the
reported SE has a coefficient of variation of 1% to 1.5%, so no outlier draw or SE instability
explains the n = 2,000 deficit.

**Limits.** The quadrature limits, thresholds, disagreement shares and efficiency bounds
reproduce (plug-in 0.554749 SD 0.66635, blip 0.560187 SD 0.66318, classification 0.560249 SD
0.66291, optimal 0.560251). The classification limit is integrated over (W, A, Y) under
(Qbar*, g0), as impl review item 2 asks, with a nonzero witness (Qbar0 in place of Qbar* moves its
threshold and leaves the blip limit fixed to 1e-12). C3: each limit score crosses once per W2 and
the near-threshold share scales with epsilon (ratio 9.7 and 10.3 per decade). g0 lies in
[0.3775, 0.5744], more than 25 times the `auto` bound at either size, so the truncation does not
bind in the limit; it does not bind in the pilot either.

**Truth harness.** For a rule learner `fold_rule` refits through `fit_fold_rule` with the
recorded inner seed and `result.config.g_bounds`, and checks the recorded seed against
`inner_seed(split_seed, fold)`. The record says correctly that this reproduces the record through
the package's code and that the construction rests on W-g2 and W-g4. The harness tests rebuild
the control's rules from scikit-learn directly and cross the two sources both ways
(`HarnessMismatch`).

**D3 (one-class validation fold).** `validation_rule` mirrors `fit_fold_rule`'s convention
(labels among rows with nonzero `|D|`, constant rule of the one held label), and the unit test
shows the scikit-learn error it replaces. For the registered RM30 and PR B studies the plug-in
branches of `validation_rule` and `fold_rule` call `fit_on_rows` with the same arguments the old
inline code passed, so D3 and the harness refactor are result-neutral for them. The
`split_view` additions in PR B's law module are read only by the rule-learner branch.

**Value gain and fold identity.** `measured` fits the plug-in and the control on the same sample
and fold seed and refuses a pair whose outer folds differ (unit-witnessed mutation). Descriptive
only is right: the population gap (0.0054) is about half an SE at n = 4,000. Pilot gain 0.0037 and
0.0039 at n = 2,000, 0.0046 and 0.0048 at n = 4,000, below the population gap and rising with n,
as expected.

**Sizing.** I reproduce `per_arm_replicates((1.0094, 0.9925), 2000)`: R = 7,200, per cell 0.974
and 0.979, family-wise 0.953; 6,800 gives 0.948. At n = 2,000, `per_arm_replicates((0.9544,
0.9708), 4000)` returns no R (blip plateaus at 0.879). With my extra 2,000 blip draws, the pooled
4,000-draw blip ratio at n = 4,000 is 1.001 (99% bootstrap [0.972, 1.029]), and the per-arm rule
would give R = 4,400; keep 7,200, which is now conservative (per cell 0.998 and 0.979). Coverage
is not binding. Primary at 2,000 draws: coverage lower bound about 0.93 against 0.90, SE ratio
interval about [0.92, 0.99] inside 0.80 to 1.20, bias equivalence power above 0.999.

**Seeds.** Record seeds 20263031 and 20263032. The 18,400 sample seeds and 18,400 fold seeds are
disjoint and distinct; the one shared sample seed (classification replicate 732 against
compositions' clustered replicate 2,444) shares only a W1 prefix, and the fold-fold coincidence
shares no data; both pinned. None of the 24,000 pilot seeds (label 20263299) equals a declared
sample seed of any learned-rule study or a fold seed of this one.

**Modules and accounting.** The provenance walk from the runner and properties modules requires
exactly the four `tests/studies` modules the record lists. `_cells_of` names the positive, its
validation-rule control and both derived controls, and the injected-failure test accounts all
four. `COVERAGE_CONTROLS` keeps the wrong-gamma clause name, so no published accounting moves.

**Runtime.** 4,000 primary draws at about 1.25 core-s and 14,400 property draws at about 1.71
core-s give about 29,600 core-s, a little over two hours on 4 cores. My n = 4,000 draws (declared
and plug-in, no control) took 1.54 core-s, consistent with 1.71 with the control. Allow three
hours on the rule-L7 runtime.

## Findings

### 1. MAJOR, fix in the record before the run: D1 is legitimate, but its rationale overstates the pilot, and the route after a red cell must be fixed now

- **Location:** design record "Sizing and deviation D1"; module docstring of
  `learned_rule_learners_properties.py` ("where the rule has settled"); `learned_rule_learners.py`
  docstring; README "scenarios" row.

- **Judgment on gaming.** `method-benchmarking.md` refuses "a change whose effect is to make a
  test less meaningful or easier to pass". Moving the calibration cells from 2,000 to 4,000 does
  make the band easier to meet. It is still legitimate here, for four reasons, and each is a
  condition:
  1. It is decided before any registered run, from a throwaway pilot, by a declared rule (the
     per-arm rule returns no R at 2,000). The `mtp_study_tools` per-arm screen
     (|rho - 1| <= 2.576 sigma_P + 0.01 = 0.041 at P = 4,000) flags the blip arm at 2,000 (0.954)
     as a suspect to diagnose before sizing. D1 is that diagnosis, not a size search.
  2. The asymptotic claim is what the band tests, and the deficit is a finite-sample term with a
     specific source (below), not a defect. The red-cell table routes "no defect, such as a
     finite-sample limit" to publication with an owner, never to silence. D1 publishes it: the
     primary phase at n = 2,000 reports the SE ratio with a 2,000-draw interval.
  3. The codebase already calibrates at sizes above the primary where a finite-sample term needs
     it (`ipsi_repeated_properties` and `ltmle_repeated_properties` at 8,000,
     `ltmle_competing_properties` at 32,000, with declared n rules), and RM30 itself publishes a
     plug-in deficit at n = 500 (0.957) under the sanity band while gating at 2,000.
  4. The claim narrows to match (finding 2).
  Without condition 4, or with a second move after a red verdict, D1 would be gaming.

- **Mechanism.** The oracle SE shows the same deficit as the reported SE, so the variance
  estimator is not at fault: the error spreads more than the fixed-rule variance of the realized
  rules. Within a fold, Var(P_{n,v} D(d_v) | T_v) is exactly the fixed-rule variance the oracle
  uses, so the excess must come from covariance between folds: fold u's rule is fitted on fold
  v's validation rows, and fold v's rule on fold u's. The first-order projection of each fold's
  term on another fold is zero, so the excess is a second-order (degenerate U-statistic) term.
  A heuristic expansion for a parametric rule with a margin gives a relative variance excess of
  order 1/n, with a constant set by how strongly the rule's parameter noise correlates with the
  curve near the threshold. Both carry the IPW residual (2A - 1)(Y - Qbar)/g, so a rule learner
  fitted to the pseudo-outcome has a larger constant than the plug-in rule, whose parameter
  noise is the logistic score. This is the o_P(n^-1/2) cross-fold remainder of Theorem 6, not
  the fixed-rule IC: the record's explanation is right in substance.

- **What the pilot actually shows.** The paired plug-in fit on the same draws separates this
  term from draw noise and from the shared nuisance remainder. The fixed-rule variance ratio of
  the two limit rules is (0.6632/0.6663)^2 = 0.991.

  | n | cell | draws | SE ratio (99% boot.) | oracle ratio | error-variance ratio, rule learner / plug-in | coverage |
  | --- | --- | --- | --- | --- | --- | --- |
  | 1,000 | blip | 3,000 (review) | 0.946 [0.912, 0.979] | 0.940 | 1.051 [0.990, 1.112] | 0.942 |
  | 1,000 | weighted_classification | 3,000 (review) | 0.959 [0.927, 0.990] | 0.951 | 1.051 [0.996, 1.117] | 0.937 |
  | 2,000 | blip | 4,000 | 0.955 [0.928, 0.984] | 0.951 | 1.059 [1.010, 1.111] | 0.942 |
  | 2,000 | weighted_classification | 4,000 | 0.971 [0.944, 1.001] | 0.967 | 1.031 [0.984, 1.074] | 0.944 |
  | 4,000 | blip | 2,000 + 2,000 (review) | 1.001 [0.972, 1.029] | 0.998 | 0.993 [0.948, 1.039] | 0.951 |
  | 4,000 | weighted_classification | 2,000 | 0.993 [0.952, 1.036] | 0.990 | 0.973 [0.915, 1.038] | 0.951 |

  So the rule-learner-specific excess is real at 1,000 and 2,000 (paired ratio about 1.03 to
  1.06 against 0.99) and is within noise of zero at 4,000. The decline from 1,000 to 2,000 is
  small (the pooled excess over the oracle falls from about 12% to 9% of the variance, within
  the noise of about 2 points per estimate), and the fall to 4,000 is larger than a 1/n term
  predicts; a 1/n fit is acceptable (chi-square about 3 on 2 df), a 1/sqrt(n) fit is worse. The
  data support "a finite-sample excess that declines with n and is within 3% of zero at
  n = 4,000". They do not support "the rule has settled" or "it disappears", and they do not pin
  a rate. The reviewer's extra blip draws matter: the declared pilot's 1.009 sat 0.8 pilot SEs
  above the pooled 1.001, so sizing from it was not optimistic by much, but the rationale should
  cite the pooled value.

- **A rate witness.** A unit test cannot resolve a 5% variance effect; it needs thousands of fits.
  The pilot at three sizes is the right instrument, and it now exists. A registered diagnostic
  cell at n = 1,000 is optional (finding 2 says when the page needs one).

- **Fix (before the run):**
  1. Rewrite the D1 section, the properties docstring, the runner docstring and the README row:
     at n = 1,000 and 2,000 the error variance of a rule-learner fit exceeds the fixed-rule
     variance by about 7% to 13% (SE ratio 0.95 to 0.97), through the covariance between folds
     whose rules are fitted on each other's validation rows; the excess declines with n and is
     within about 3% of zero at n = 4,000 (blip pooled 1.001 on 4,000 draws). Drop "settled"
     and "disappears". Cite the paired plug-in comparison and the three-size table, with this
     review's label and row paths.
  2. Declare the route now: `CALIBRATION_N` is fixed at 4,000 for this study. A red
     `__declared` cell is diagnosed under the red-cell table; a finite-sample diagnosis routes to
     `reporting` with an owner row, and the calibration size does not move again.
  3. Keep R = 7,200 (do not lower it to the 4,400 the pooled pilot would allow).
  4. Fix the pilot script's docstring: it says the n = 4,000 check runs `blip` only with offset
     10; both losses ran, with offsets 10 and 11.

### 2. MAJOR, before registration: the support row and the page must carry the size and the learner class

- **Location:** `_support_rows.py` (new T-row for `rule_learner_blip` and
  `rule_learner_weighted_classification`), the evidence page, `technical-reference/index.md` row
  27, `point-treatment-tmle.md` "Learned rules".
- **Problem:** `SupportKey` has no axis for n or for the rule learner's class, so the registered
  row labels "supported" a rule-learner fit at n = 500 and one with a random-forest blip learner.
  The study gates calibration at n = 4,000 with a six-column parametric basis. The mechanism in
  finding 1 grows with the rule learner's variability, so a more flexible learner, or a smaller
  n, will show a larger deficit than this study measured. Neither belongs on the key (the package
  keys no nuisance-learner class, and Theorem 6 covers any rule with a limit), but the row may
  not imply calibration it has not measured.
- **Fix:** add `limits` sentences, for example: "The interval is calibrated at n = 4,000. At
  n = 2,000 the standard error is about 3% to 5% too small (coverage about 0.94), from the
  covariance between folds whose rules are learned on each other's rows; this term shrinks
  with n and grows with the rule learner's variability." and "The study measures a linear or
  logistic rule learner on a quadratic basis of two covariates. A more flexible rule learner
  rests on the theory alone and may need a larger n for the same calibration." Quote the n = 2,000
  ratios from the primary summary and the n = 4,000 ones from `properties.csv`. If the page is to
  state anything below n = 2,000 (the pilot's 0.95 to 0.96 at n = 1,000), it needs an artifact:
  add a diagnostic-role cell at n = 1,000 before the run (about 2 x 2,000 draws, roughly 40
  minutes on 4 cores), or say on the page that sizes below 2,000 were not measured. Either is
  acceptable; if the cell is wanted, it is a before-the-run decision.

### 3. MINOR, decide before the run: record the plug-in fit's SE on every row

- **Location:** `VALUE_GAIN_COLUMNS` in `_learned_rule_learners_law.py`.
- **Problem:** the cleanest evidence that the n = 2,000 deficit is specific to the rule learner is
  the paired plug-in fit on the same draws. The rows carry its estimate and truth but not its
  standard error, so the page can quote the paired error-variance ratio but not the plug-in's own
  SE ratio on those draws. Adding the column after the run needs a rerun.
- **Fix:** add `plug_in_std_error` (one float, already computed in `base.measured`) to the value
  gain columns, descriptive, no verdict. Also, the n = 2,000 value gain lives in
  `harness.csv.gz`, which `claims.py` exposes only through `mean_oracle_se_<scenario>`; at
  registration either add a harness aggregate for the gain (no rerun) or quote only the
  property-level `value_gain_*` at n = 4,000.

### 4. MINOR: say what the fold-locality control shows

- **Location:** properties docstring, README, the page; `clause-bindings.csv` at registration.
- **Problem:** the control is valid and can fail as declared: if the mutation were not wired (a
  rule learned on training rows), its bias would vanish, its coverage would be near 0.95, and the
  control would turn red. Its SE is honest (pilot ratio 0.99 to 1.05), so a coverage rule, not
  the SE-ratio rule, is the right instrument, and D2 generalises the wrong-gamma branch cleanly.
  But with a bias of 2.6 to 3.2 SE it passes by a factor of three, so passing shows that the
  instrument resolves a gross fold-locality violation. It is not evidence about the subtle hazard
  of plan 2.3, pseudo-outcome nuisances read from the outer cross-fitted predictions at rows of
  T_v, whose leak is of order 1/n and invisible to any calibration cell. That hazard rests on the
  W-g3 and W-g4 unit witnesses, and the evidence that the declared fit is fold-local is the
  positive passing.
- **Fix:** word the docstring and the page that way. At registration the new clause
  "validation-rule coverage below band" needs its `clause-bindings.csv` row from the
  `property_differential` search (expected `pair_collapse`, as the wrong-gamma clause).

### 5. NIT: the module list names two of the three source files the fit runs through

`StudyRecord.modules` lists `_rule_learners.py` and `learned.py` but not
`src/cleverly/estimators/tmle.py`, which holds `_inner_rule_nuisances` and `_rule_g_bounds`.
Nothing gates source hashes and the manifest records the commit, so this is consistency only: add
`tmle.py` or list none of the source files.

### 6. NIT: PR B's first-split columns on primary rows (side issue)

`learned-rule-split-mean` writes `FIRST_SPLIT_COLUMNS` on its primary rows, and
`base.harness_artifact` drops them, so they are not published. Nothing is lost: the property rows
carry the same columns on 6,400 draws per positive, `property-replicates.parquet` publishes them,
and the PR B page quotes `first_split_error_sd` from `properties.csv`. Do not fix it in this PR and
do not regenerate PR B: publishing the primary columns would change PR B's artifact schema and
needs a full rerun whose results cannot move. If wanted, a separate cleanup can drop the columns
from PR B's primary rows (`learned_rule_split_mean.draw_and_fit`) or add a comment saying the
property rows carry them. That edit is result-neutral and its module hash is not gated. PR C's
own approach, publishing its value-gain columns through its own `extra_artifacts`, is right.

## Plan items

| item | status |
| --- | --- |
| cells: `misspecified_limit`, main-terms Qbar learner, blip learner with W1^2, weighted classification | present, rows only, pooled, `repeats=1` |
| fold-locality control (`ValidationRowRule`), must under-cover | present; coverage 0.11 to 0.27; finding 4 on what it shows |
| value-gain row versus plug-in, reported | present, paired on folds, descriptive; finding 3 |
| every primary cell n >= 1,000 | n = 2,000 |
| per-replication truth, rule L4 | present; reproduction through the package's code, as declared |
| pilot measures rule-L4 refusals over inner fits | none in 36,000 harness runs |
| declared limits from quadrature, C3, truncation | present and reproduced |
| sized by the arm-pooled rule | per-arm rule (PR A and B precedent); calibration at n = 4,000 (D1, finding 1) |
| distinct named seed streams | present; two pinned coincidences, no shared dataset |
| support row scope (`rule_learner_<loss>`, unweighted, rows, pooled, `repeats=1`) | right key; needs the limits of finding 2 |
| Opus design review before the run | this review |
