# X239 plan: limit composite TMLE support to measured targets
Rev 4, 2026-12-22

Code is cited at cleverly-tmle main `4940e26b` unless a branch is named.

## 0. Sources read

- [scope.md](scope.md) and EFA-056, with `D-new-targets-results.md` (D-017) and its challenge.
- `tests/studies/canonical_composite_drtmle.py`: `TMLE_NAMES`, `fit_cleverly`, `cleverly_rows`. The
  guarded fit scores every target. The `guard=()` fit scores `tmle_ate` and `tmle_ate_mid` only.
- `tests/studies/composite_drtmle_properties.py` (`ordinary_targeting`): the same two contrasts, a regime
  mean and an MSM slope, at n = 2,000.
- `docs/technical-reference/point-treatment-tmle.md:271-292`, the composite TMLE contract.
- The branches this row builds on: X221 (`claude/project-thread-q1n3cw` @ 16e88466), which adds
  `SupportRow.targets`, `MeasuredTarget`, `Target`, `qualify_target` and `Support.row_record`; and X217
  (PR #1259, `audit/x217` @ 7c274e0354b), which passes `estimand=` into `support_for` from
  `stamp_inference` and `_sparse_support`. The two merge without a conflict.
- No paper is needed. The estimator, its influence curve and its conditions do not change.

**The finding on current main** (`pilot/labels.py`, 20 draws a size, oracle nuisances). At the study's
n = 2,000 every estimate now reads experimental, because the smallest effective arm count is about 120
to 144, under the floor of 160 (F44). From n = 3,000 up, all 5 binary and all 9 three-arm estimates
read supported, and so do `ratio()` and `contrast()`. Two of the 14 were ever scored. So the
over-claim is live, and no scored fit of the ordinary estimator lies where the label applies.

**Facts the design uses** (`pilot/why.py`, `pilot/equiv.py`):

- Requesting one target or all of them gives identical estimates and standard errors.
- `ratio()` equals the direct `rr` and `or` bit for bit, interval included. A `contrast()` that rebuilds
  the ATE agrees to 1e-12.
- Changing `reference=` leaves the levels identical. The reversed ratio is the exact inverse, interval
  included.
- Renaming the arms changes nothing beyond solver tolerance (2e-8).

## 1. Scope

**Ships, in one PR:**

1. A point row can declare its measured targets, through X221's mechanism.
2. `D10.tmle_outcome_treatment` and `D10.tmle_three_arm` declare theirs. An estimate of any other target
   is experimental, with a reason that names what was measured.
3. The guarded rows `D10.outcome`, `D10.outcome_treatment` and `D10.three_arm` declare theirs, from their own
   evidence. A guarded three-arm fit at `reference="mid"` reports `low vs mid`, which no cell scored and
   which reads supported today.
4. A new Python study, `composite-tmle-targets`, scores every arm functional of the ordinary fit where the
   label applies, and the guarded `low vs mid` pair. The rows declare what it passes.

**Why the study is in this row.** The label must rest on evidence, and the missing evidence costs about 4.5
CPU-hours. Relabelling alone would also leave a label that depends on the alphabet: with only `mid vs
high` declared, renaming the arms moves support between two estimates that are equal up to solver
tolerance. Scoring all three pairs removes that. The declarations state only what passed, whatever the
outcome.

**One PR, not two.** The rules hold a library PR until its Python studies pass, and an intermediate
release with the alphabet-dependent label would be worse than either end state.

**Changed output outside D10.** `G11.nodes4` measured the risk and survival ratios of always against never at
visit 4. Their reversals become supported (section 3.1). Withheld stacked arm means on `T53` become
experimental (section 3.5).

**Out of scope.** The high-arm statement of `D10.three_arm` is X235. An arbitrary `contrast()` on rows without
targets is X271. D08 is separate evidence work. Case-control (X240), derivative C-TMLE (X273), bootstrap
(X287) and bands (X288) can declare `targets` once this lands. Estimates, standard errors and intervals do
not change anywhere. No refusal is added.

## 2. Theory

For arm $a$ the fit solves the score of $C_a/g_{c,a}$ and reports $\psi_a$ with curve $D_a$. A difference
reads $D_a - D_b$. The log risk ratio reads $D_a/\psi_a - D_b/\psi_b$, and the log odds ratio
$D_a/\{\psi_a(1-\psi_a)\} - D_b/\{\psi_b(1-\psi_b)\}$. These are delta-method steps, already
shipped. The remainder of each arm is the ordinary product
$E[(g_{c,a}-\hat g_{c,a})(Q_a-\hat Q_a)/\hat g_{c,a}]$. There is no reduced regression, so **the remainder
is not of the linear-remainder form**, and intervals ship under the existing rate condition.

Evidence for one functional does not carry to another. An error common to both arms cancels in the
difference and stays in each level and in both ratios. Two calibrated levels do not calibrate the
difference, because its variance reads their covariance.

A reversed difference flips the sign of the estimate and of the curve. A reversed ratio does the same
on the log scale. Both are the same evidence.

## 3. Code

Base the branch on main once #1260, #1259 and X221's PR A are in. Until then, develop on a merge of both
branches, and open no PR.

1. **Point targets** (`src/cleverly/_support.py`). `Target.visit` and `MeasuredTarget.visits` accept
   `None`, for a point fit. `None` matches only `None`. `MeasuredTarget.covers` accepts a reversed ratio
   as it accepts a reversed difference, for every row, because the reversal only flips the sign of the log
   ratio and of its curve. X221's declarations keep their form. Its one effect there is `G11.nodes4`.
2. **Names to targets.** A new helper `arm_targets(data, reference_arm)` returns `{reported name: Target}`
   for the arm axis: levels, differences, risk ratios and odds ratios, with arm codes as descriptors. It
   builds each name forward with `arm_alias` and `parameter_name`, as `_ratio_name`
   (`estimators/base.py`) does, and never parses one. `ey1`, `ey0` and `ey[<label>]` are one level.
   ATT, ATC, stratum and other names are absent, so they map to no target. The helper also returns
   the label of each code, for the reason.
3. **Where the check runs.** `classify_point_fit` puts the map and the labels on a new field of
   `Classification`, filled only when the matched row declares targets. The check is part of `support_for`,
   which X217 already gives the `estimand`. `support_for` first builds the record as today, from the row, the
   conditions and the status. **The check runs only when the matched row is a point row** (`row.key.kind ==
   "point"`): the longitudinal builders call `support_for` without a name, and X221 checks them later. When such a
   row declares targets and the estimate's target is not among them, it
   returns that record with the target reason placed first among its reasons, the label experimental, and the
   first record as `row_record`, **whatever that record's label is**. So a sparse or score-restamped estimate
   shows both reasons, and X217's pinned sparse reason survives. `qualify_target` keeps its early return on the
   longitudinal path, whose order X221 fixed; the two share the matching and the sentence.
   - The interval is `"point"` when the status withholds it, else the interval of the kind.
   - A missing or unknown name on a declaring row reads experimental, so an unthreaded caller fails closed. The
     five callers that pass no name today (`estimators/tmle.py:4969`, `:5692`, `:5780`, `:8927` and
     `inference/results.py:2197`) are given it, so that the next row to declare targets is read correctly. The
     first four sit in `support_of=` callbacks, so the name also goes through `inference/replicate.py` and
     `inference/cluster_jackknife.py`; the longitudinal callers of those callbacks ignore it.
   - The joint kinds `band` and `bootstrap_band` skip the check: a band's evidence is joint (X288).
   - `_sparse_support` (`_arm_leverage.py:787`) appends its note to `row_record` too, as X221's `_noted` does.
4. **Derived estimates** (`estimators/base.py`, `contrast` and `ratio`). `ratio()` passes `own_target=True`
   and composes its target from the level targets of its two inputs, as X221's `_ratio_target` does, never from
   the result's name: `ratio("ey0", "ey1")` and a custom `name=` have names outside the map. It does so on the
   single-draw and the median paths. `contrast()` is experimental on a row that declares targets, since an
   arbitrary function was never scored. This matches X221. The reason tells the user to request the ATE directly.
   On the point path the target reason is added to a derived record that is already experimental too, so a ratio of
   sparse levels shows both reasons. `combine_support` returns such a record with `row=None`, so the declaring row is
   read from the input records before they are combined, and the sentence is added only when it is absent:
   `test_derived_intervals[binary_stacked]` requires it exactly once.
5. **One mechanism.** Replace X217's `SupportRow.wald_estimands` by `targets` on the two stacked `T53` rows
   (the difference of codes 1 and 0), and delete the field. Labels of shown intervals do not change. A
   withheld interval of a stacked arm mean becomes experimental too, because an error common to both arms
   is a fault of the point estimate. `ratio()` on `T53` is already experimental, since the row licenses no
   `derived`.
6. **The reason.** Extend X221's sentence to points: 'Row D10.tmle_three_arm measured only the difference
   between arms "mid" and "high", not this estimate.' It quotes the fit's own labels and mentions no visit.
   `_summary/_estimates.py` strips anything shaped like a row id, which would delete arms named `A1` or `B12`, so
   the strip must skip quoted text. `_summary` already groups this reason kind.
7. **Rows** (`_support_rows.py:2234-2280`). All five rows keep `families=("P1", "P2")`, so a joint request still
   matches the row, and the check acts per estimate. With arm codes high 0, low 1, mid 2:
   - First commit, from committed evidence. Ordinary: the difference (1, 0) on two arms and (2, 0) on three.
     Guarded: both levels, the difference and both ratios on two arms; the three levels, and the pairs (1, 0)
     and (2, 0) in all three statistics, on three. The red `ey[high]` stays declared, because the row already
     states that shortfall.
   - After the study: add what passed, with `composite-tmle-targets` in `evidence` and its cells in `cells`.
     Expected end state: every level and every pair's difference and ratios, on every row, so no label depends
     on how the arms are named. Add a limit that names the nuisances and the laws.

## 4. Tests

New module `tests/unit/test_point_measured_targets.py` (add it to its CI tier and to `tests/docs_map.py`).
Fits use the study's laws at n = 4,000, above the floor.

1. **Every reported name**, in both designs, with and without the guard, requested alone and jointly.
   Check label, reason, row, limits and evidence. Before the study commit, only `ate` and
   `ate[mid vs high]` are supported on the ordinary fits. After it, the declared set is.
   Guarded labels equal those of main, except `low vs mid` before the study.
2. **The mechanism, on patched rows**, so that these tests keep their force once the rows declare
   everything. Patch the three-arm row to the single target (2, 0). Then `ate[low vs high]`, every level,
   every ratio, `ratio()` and `contrast()` are experimental, and `ate[mid vs high]` is supported in the
   same result. With `reference="mid"`, `ate[high vs mid]` is supported and `ate[low vs mid]` is not.
   Renaming the labels moves the label with the code.
3. **Paths.** `retarget`; a sparse fit and a score-restamped fit (each shows both reasons, and `ratio()`
   regains no support); a withheld status; `ratio()` reversed and with a custom `name=`; arms named `A1` and `B12`
   in `support.reason` and `summary()`; `to_frame()`; the exported table; a plot; the E-value from an ATE, which
   combines the ATE's and the ratio's records; save and load. A repeated fit, a CV report and a band reach no
   declaring row, so those tests patch a matching row, and first assert that the unpatched label is supported.
   `support_for` without a name returns today's record on a declaring longitudinal row.
   `G11.nodes4`: the reversed risk and survival ratios are supported, the odds ratio is not.
4. **Identity.** Estimates, standard errors, intervals and curves equal main's, bit for bit.
5. **Inventory.** Extend `test_measured_target_inventory.py` to point rows that declare targets. A target is
   declared exactly when a study of the row scored it and all its gated cells pass. The one exception is pinned: a
   red target whose shortfall the row states, `ey[high]` of `D10.three_arm`, as X221's `RED` map does. A target
   with any other red cell must be undeclared. Pin the point rows that declare (`D10.*`, `T53.stacked.*`).
6. **Independent arithmetic.** On the exact-law frame, a test-side solver of the armwise score reproduces
   the levels, all differences and both ratios with their curves to 1e-8. A wrong outcome regression
   gives a nonzero update, so a dropped fluctuation fails.
7. **Mutations, each of which must fail a test:** ignore the statistic; ignore the arm pair; compare labels
   instead of codes; accept an unknown name; drop the target reason when a condition or a shown
   status exists; look a ratio up by its name; skip `ratio()`; drop the point-row
   condition; let `contrast()` read
   `row_record`; apply the check to a band; drop the reversal; match `None` visits to a longitudinal
   target.

Existing assertions that change, each listed in the PR: `test_option_outcome_by_arm_witness.py:268` (the
sentence), `:402` (the field), `:414-417` (a withheld record with no name) and its hand-built `Classification`;
`test_measured_target_inventory.py:865` (no row outside the longitudinal table declares targets). Line 427, the
sparse reason, keeps its meaning and takes the new sentence.

## 5. Study: `composite-tmle-targets`

**Question.** Are the intervals of every arm functional of the ordinary composite TMLE, and of the guarded
`low vs mid` pair, calibrated where the label applies?

- **Laws.** The two missing-treatment laws of `composite-missing-drtmle`, unchanged.
- **n = 3,000**, just above the arm floor. About 94% or more of the pilot fits read supported there. Every fit is
  scored, whatever its label, because conditioning on the label would select draws.
- **Targets.** 17: `ey0`, `ey1`, `ate`, `rr`, `or`; three levels, and three pairs each as a difference, a risk
  ratio and an odds ratio. Three arms are fitted at `reference="high"` and `"mid"`. Ratios are read on the log scale.

**Arms.** W has three levels, so a saturated outcome regression solves the arm scores before targeting, and a
study built on it alone would pass with the fluctuation deleted. Two of the three ordinary arms therefore make
targeting move the estimate.

| arm | nuisances | what it shows | median \|targeted - plug-in\| / SE |
| --- | --- | --- | --- |
| `tables` | the law's tables, as in the parent study | the interval of the targeted fit with fixed, correct nuisances | 0.65 to 0.69 |
| `drift` | outcome regression 0.5 everywhere, true mechanisms | targeting removes a large bias, and the interval stays valid because the mechanism is true | 1.5 to 7.5 |
| `saturated` | saturated logistic regressions fitted on the sample | the same with nuisances a user would estimate | about 0 |
| `guarded` | tables, `DRTMLE(guard=("Q", "g"))`, `low vs mid` in three statistics | the unscored guarded pair | 0.7 |

The saturated pipeline declares `cleverly_learner_family = "donsker"`: a logistic regression on a fixed,
finite-dimensional basis is a Donsker class. Without the marker the fit reads experimental for its learner.

- **Primaries.** Truth gate for each target on the `tables` and `guarded` arms, 2,000 replications a law.
- **Calibration.** `interval_calibration/<arm>__<law>__<target>__correctly_specified`, R = 10,000 per arm and law, on
  seed streams of their own: 54 cells. Bands are the registry's: SE ratio in [0.93, 1.07] and coverage in
  [0.92, 0.98], each by its 99% interval. A target is declared only if it passes in every arm.
  (`drift` is not a correctly specified fit; its cells take the suffix `__outcome_drift`.)
- **Bias.** `calibration_verdicts` reads no bias, so a family of its own, `target_bias`, reads it on the same draws for
  the same 54 cells, through `bias_role_verdicts`: the 99% interval of the bias lies within 0.25 SD.
- **Guarded pair with a wrong nuisance.** `corrected_mar_inference` for `low vs mid` in three statistics, as the parent
  study has for the other two pairs: `outcome_drift` and `mechanism_drift` as positives and `both_wrong` as the control,
  with the parent's shared drift tables, n = 3,000 and R = 1,600 per configuration. `robustness_verdicts` reads the bias, and its
  SE-ratio band is only 0.1 to 10. So the positives must also meet the parent's `ordinary_targeting` rule: the 99% lower
  limit of coverage at or above 0.90, and the SE ratio in [0.80, 1.20]. It needs
  no drift of its own: the shared one moves this pair by 2.3 to 2.6 SD, and the one-wrong pilots read a bias of at most 0.03 SD
  and an SE ratio of 1.05 to 1.11 (300 draws each).
- **Controls**, on the calibration draws.
  - `untargeted`: the plug-in of the same fit, for all 17 targets. They show what the
    positives would read without targeting. On `tables` it is a standard-error control read with the targeted standard error, a new kind
    `untargeted_control` in `SE_CONTROL_SIDES` with side `above`: its SE-ratio interval must lie above 1.07 (pilot 5.1
    to 11.4). On `drift` it is a control of `target_bias`. There the plug-in is a constant, so its own SD is 0 and any
    bias would count; its bias is therefore read against 0.25 of the **targeted** SD
    (`standardized_bias_verdict(scale=...)`). `bias_role_verdicts` takes no scale, so `summarize_properties` first
    overwrites `bias_margin`, `standardized_bias`, `bias_equivalent` and `bias_discriminated` on these controls. The smallest is `ey[mid]`, 0.040 against a margin of 0.0064.
  - A standard error shrunk by 0.70, and normal noise with the SD of the targeted estimate (SE ratio near
    0.71), for one level and one ratio a law.
  - An illustration, not a gate: one SD added to both arm levels leaves the difference untouched and takes each
    level's coverage to 0.83. That is why evidence on the difference could not support the levels.
- **Design test.** The median |targeted - plug-in| / SE exceeds 0.3 on `tables` and 1 on `drift` for every target.
  A constant plug-in with a bias of 0.1 targeted SD does not pass as a control,
  read through `summarize_properties`.
- **Pilot** ([results](pilot/results.txt), `pilot/pilot_arms.py`), 2,400 draws per arm and law at n = 3,000:

  | arm | coverage | SE ratio |
  | --- | --- | --- |
  | `tables` | 0.945 to 0.953 | 0.984 to 1.013 |
  | `drift` | 0.944 to 0.956 | 0.974 to 1.015 |
  | `saturated` | 0.947 to 0.956 | 0.987 to 1.013 |
  | `guarded` | 0.953 to 0.957 | 0.991 |

- **Pass probability** ([sizing](pilot/sizing.txt)): all calibration cells jointly, resampling the pilot's
  replicates with their correlation. At R = 6,000 it is 1.00 for a calibrated method and 0.995 at the pilot's own
  values. At R = 4,000 the ordinary arms alone reach 0.98 and 0.93. The reviewer's
  fresh draws of `tables` and `drift` give 1.00 and 0.955. The bias family adds nothing: the largest pilot bias is 0.08 SD
  against 0.25, with a half-width of 0.033 SD at R = 6,000. The design test recomputes it with the
  primaries, the controls and the nine guarded wrong-nuisance cells included, and must reach 0.90.
  **Raised to R = 10,000 before the run (2026-12-22).** The pilot that the design test reads is a new one on the study's
  own code (seed 20267853, 2,400 draws a setting). By the union bound at its plug-in values the study passes with
  probability 0.71 at R = 6,000, 0.93 at 8,000 and 0.97 at 10,000. Under calibration it is above 0.999 at 6,000. The low
  SE ratios are the `tables` cells of `mid` (0.968 to 0.969, about 2.2 Monte Carlo SDs below 1, on shared draws).
  The first pilot read 0.984 to 1.013 on that setting, so this reads as noise and not as a shortfall.
- **Comparator.** None. R `drtmle`'s `out$tmle` already agrees with this fit on both scored contrasts, and its
  fluctuation is armwise. Section 4 test 6 checks levels and ratios independently. An R phase for the levels can
  follow through the local queue and never blocks.
- **Declared reading.** The docstring of `tests/canonical/composite_tmle_targets/regenerate.py` is the declared reading and
  wins over this summary. It adds the primary rows, the failure accounting and the robustness reading.
- **Red-cell reading** (`publication_policy="reporting"`, and guide/studies.md, "Red cells"). Every red cell is
  diagnosed first. A defect is fixed and the study rerun under a fresh declaration. A calibration cell is a
  finite-sample red only when the 99% interval of its SE ratio contains 1, its upper coverage limit is at or above
  0.95, and the diagnosis finds no defect; only then does it get an owner row. Any red target stays undeclared, so
  it reads experimental. No threshold, seed or size moves after the run. A control row with
  `passed=False` means that the instrument missed a known fault, and nothing is declared until that is diagnosed.
- **Budget.** About 6.5 CPU-hours: 0.85 CPU-seconds a guarded fit (1.55 with a wrong nuisance), 0.03 to 0.09 a replicate and law elsewhere. It runs in a run-only session.

The recorded study `composite-missing-drtmle` is not rerun or edited.

## 6. Plots and assessment

No result class, method, engine, family, estimand, option or support-key value is added, so `KINDS`
and the plot matrix do not change. Every plot and every refutation, validation and sensitivity operation
reads the same numbers. Those that show or combine support read the corrected record. The E-value derived
from an ATE retargets a risk ratio, and its label needs both records supported (test 3).

## 7. Docs

- `docs/technical-reference/point-treatment-tmle.md`, "A missing treatment": what is measured, and that
  a custom contrast is experimental.
- `method-evidence/observational-missing-data-dr-tmle.md`: say which estimator each scored name belongs to, and
  link the new page. New page `method-evidence/composite-tmle-targets.md`, with its index entry.
- `method-evidence/validation-grid.md` (a TMLE row), `evidence.md:385`, `scope-and-refusals.md:1323`,
  `docs/technical-reference/index.md`.
- `docs/user-guide/reading-output.md` and `data-design.md:322`: a label belongs to one estimate, and two
  estimates of one fit can differ.
- `method-evidence/option-outcome-by-arm.md` where it quotes X217's sentence, and `scope-and-refusals.md:448`, the
  T53 cell, for withheld arm means.
- `docs/technical-reference/dr-tmle/supported-estimands.md:94`: which composite functionals are measured.
- X221's text on `docs/technical-reference/longitudinal-tmle.md` ("Which estimates a support row covers") and
  `reading-output.md`: point rows can state targets too, and a ratio also matches in either direction.
- `docs/roadmap.md` has no entry for this row.

## 8. Order of work

1. Merge the X221 and X217 branches into the row's branch. Failing tests first.
2. Steps 1 to 6 of section 3, with the committed evidence declared. Push.
3. Declare the study, with its design test. Study design review. Smoke. Brief for a run-only session.
4. Read the study, declare what passed, docs, implementation review, docs review.
5. PR when #1260, #1259 and X221's PR A are in main.

X235 edits neighbouring lines of the D10 rows. Whichever lands second merges.

## 9. Open questions

None.
