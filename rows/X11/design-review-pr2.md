# X11 PR 2: design review of `learned-rule-optimal-compositions` (before any declared run)

Reviewed: worktree `/home/user/x11-pr2`, branch `x11-pr2`, commit `95145c1` on top of the PR 2
implementation commits. Probes used `PYTHONPATH=/home/user/x11-pr2/src:/home/user/x11-pr2` with the
`cleverly-tmle` venv. `cleverly.__file__` resolved to the worktree. The declared study and the full
suite were not run. Scratch scripts are under the session scratchpad (`truths.py`).

**Verdict: amend.** There is no blocker. The truths are right, the gates are read by code, the
controls have power, and seeds and files are in order. Three majors should be fixed before the
declared run. All three are cheap, and none of them changes a truth.

## Answers to the six checks

### 1. Truths

I recomputed every truth independently with `scipy.integrate.quad` (adaptive, with breakpoints at
the rule boundary and the weight jump), separately from the study's trapezoid code:

| label | declared | independent | note |
| --- | --- | --- | --- |
| weighted | 0.630774 | 0.630764 | +1.0e-5 trapezoid error at the weight jump (minor m1) |
| strata_all / in_sample | 0.577115 | 0.5771149 | |
| strata_s0 | 0.610609 | 0.6106087 | |
| strata_s1 | 0.543621 | 0.5436212 | |
| contrast_1 | 0.045499 | 0.0454991 | |
| contrast_0 | 0.064936 | 0.0649359 | |
| intermediate_z0 | 0.577115 | 0.5771149 | |
| intermediate_z1 | 0.597071 | 0.5970714 | |

The bounds also agree: weighted 0.704881 against 0.704874, strata 0.925806 and 0.950968, and
contrasts 0.650760 and 0.708934 against 0.650857 and 0.708845. These differences are about 1e-4
relative, and the bounds only size the noise controls. The weighted gap is 0.053649, which is
3.404 SE at n = 2,000.

- **Weighted.** The weight `1 + 1.5·1{W1>0}` depends on W only. So `Qbar_w = Qbar0`,
  `d0^w = d0` and `g_w = g0`. The plan's target `Psi^w_{d0^w}` therefore equals
  `E[w Qbar0(d0)]/E[w]`, which is what the code computes. This is right, but see M3 for what
  this choice cannot detect.
- **Intermediate z = 0 equal to the marginal truth is correct by construction.** At z = 0 the
  intermediate law's outcome regression `logit Qbar0(a,0,W) = 0.2 + 0.5W1 − 0.3W2 + a(0.1+W1)`
  is RM30's `non_exceptional` regression exactly, because `Z_MAIN·0 = BLIP_SHIFT·0 = 0`
  (`_learned_rule_intermediate_law.py:20-25, 127-133`). W has RM30's marginal law, and the
  controlled-direct-effect target `E_W Qbar0(d0^z(W), z, W)` integrates over that marginal law.
  The bound differs (1.1209 against 0.6644) through `1/q0(0|a,W)`. For comparison, ignoring Z
  entirely gives the total-effect optimum 0.58801, and the level-blind rule has values 0.57035
  and 0.59281 at the two levels.
- **In sample.** The reported parameter is `ey_optimal_rule`, so the gate's target is the fixed
  optimal value `Psi_{d0}` = 0.577115. That is the right truth for the gate (JCI Thm 5 under C5a
  with the parametric learner). The data-adaptive `Psi_{d_n}` (the value of the one rule learned
  on all rows) is published as `rule_value_standardized_bias`. It is the plan's in-sample lean,
  reported with no verdict. The pilot reads +0.138 SD against `Psi_{d0}` and +0.225 against
  `Psi_{d_n}`, both inside the 0.25 bias margin at the declared counts.
- **Pilot corroboration.** The pilot coverage against these truths is 0.9415 to 0.9565 for every
  label (`learned_rule_optimal_compositions_pilot.csv`). That rules out a sign or level-labelling
  error in the contrasts, strata or levels.

### 2. Gates and controls

- `PROPERTY_RULES` covers both families (design test line 147). Positives use the shared
  calibration rule: the SE-ratio interval inside [0.93, 1.07] and the coverage interval inside
  [0.92, 0.98]. The target control is read by `target_verdicts`
  (`properties.py:270-280`, `coverage_ci_upper < 0.92`), and its failure clause is `TARGET_RULE`.
- Shrunken SE ×0.80 puts the SE ratio at about 0.805, far outside the band, so it fails with
  certainty at 8,400. The noise control puts the SE ratio at about 0.71 (the siblings measured
  0.71) and fails with certainty.
- `weighted_target_control` has a per-draw miss rate of about 0.90 to 0.92. At the worst SE in
  the band (×1.07) and with the pilot's −0.14 SD bias toward the unweighted value, coverage is
  about 0.12, so power at 1,200 draws is effectively 1. It fails, as it should, if the weights
  are dropped (the estimate then centres on 0.577). Its truth gap is nonzero (3.40 SE), so it is
  not blind at the truth.
- Blind spots, each acknowledged and each carried by a witness rather than a cell. The weighted
  cell cannot see a rule learned without weights (M3). The intermediate cell cannot see a fit
  that ignores Z: 0.44 and 0.46 SE (m4). The strata cell has no `unnormalised_curve_control` as
  `learned-rule-strata` does (m4).

### 3. Sizing (recomputed from the committed pilot CSV)

- `replicates_from_pilot`: all nine labels screened, pooled mean 1.0061, tau 0.0131, R = 8,400,
  per cell 0.9948, family-wise 0.9552. That matches the declaration.
- The coverage legs are left out of that family-wise product. At 8,400 the coverage legs'
  product is 0.9893 (contrast_0, with pilot coverage 0.9415, gives 0.991). The joint SE-and-
  coverage family is 0.945, below the declared 0.95 (M2). The joint family reaches 0.9518 at
  8,800 and 0.9576 at 9,200.
- The per-arm rule (`per_arm_replicates`) finds no R up to R_MAX. Its family-wise product is
  0.940 there, because strata_s1 (pilot SE ratio 1.028) saturates at 0.971. If strata_s1's true
  ratio were one pilot SD higher (1.045), its pass probability at 8,400 would be 0.68.
- Primary: product of the bias and floor legs = 0.9569 at 3,200 and 0.935 at 2,800. Verified.
- Draws: 5 × (3,200 + 8,400) + 1,200 = 59,200. Verified. CPU from the pilot's per-draw seconds
  (process time, harness included): 3.8 CPU-hours, against the declared 3.6 (m3). The
  difference is immaterial.

### 4. Seeds

Every property draw has its own stream:
`stream_seed(record, "property_sample", family, label, r)`. The labels are the five setting
names and `weighted_control`, the target control in its own family. Fold seeds use a separate
`fold_partition` stream. The primary uses `SEED` and the property draws use `RESAMPLING_SEED`.
The design tests check distinctness within the study (59,200 distinct sample seeds), against
every other X11 study, the RM30 boundary and optimal-value studies and the pilot, and against
the record seeds of every registered study. The smoke record avoids all of them. Control cases
sit in their own cells. All of these tests pass.

### 5. Files, driver, support keys

- The declared run uses the shared declared-run form (`tests/canonical/declared_run.py`): an
  empty scratch `--output`, a clean pushed tree, thread variables set to 1, and checkpoints that
  are resumable from a new empty output. The fits are deterministic (lbfgs logistic models, fold
  seeds from streams). The run writes the shared artifact set plus `harness.csv.gz`
  (`extra_artifacts`). `README.md`, `regenerate.py` and `__init__.py` are committed, and the run
  copies the rest in.
- Support keys: I built each `SUPPORT_ROWS` entry as a `point_row` and compared it with the
  fitted key. weighted, strata, known_regimes and intermediate (both levels) match exactly.
  **in_sample does not match: `differing_axes == ('options',)`** (M1).

### 6. Risks of an uninformative run or a rerun

M2 means about a 5.5% chance of a family miss from sizing alone. A strata_s1 red would land as a
"defect suspect" under the declared red-cell reading (its SE-ratio interval would exclude 1) and
block the strata row. No full smoke run through the driver is recorded (m5).

## Findings

### Blockers

None.

### Major

**M1. The in-sample support row as declared matches no fit, and the design test cannot see it.**
`tests/studies/learned_rule_optimal_compositions.py:149-153` declares `splitting=("in_sample",)`,
`families=("P12",)` and `qualifiers=("known_mechanism",)` with no options. The in-sample fit's key
carries `("outcome_learner_family", "parametric")` and `("treatment_learner_family", "known")`
(`_support.py:569`, `in_sample_learned_rule_learners`). `SupportKey.is_covered_by` requires the
options to be equal (`_support.py:381-411`). Failure scenario: the registering change copies
`SUPPORT_ROWS` into `_support_rows.py`, the in-sample row covers nothing, and every in-sample
optimal fit still reads experimental after a passing run. If the implementer instead adds the
options at registration, the row's scope was not declared before the run.
`tests/unit/test_learned_rule_optimal_compositions_design.py:131-144` passes regardless. It
compares only splitting, family, a subset of the qualifiers (`<=`, line 140), weighting and
missing. It never compares options, and it reads only level z = 0 of the intermediate fit.
Fix: declare `options={"outcome_learner_family": "parametric", "treatment_learner_family":
"known"}` on the in-sample row, as T43 declares `SUPPORT_OPTIONS`. Then rewrite the test to build
each row with `point_row(...)` and assert `key.is_covered_by(row.key)` for every fitted key,
both intermediate levels included.

**M2. The calibration count does not meet the declared family-wise 0.95 once the coverage legs
are included.** `tests/studies/learned_rule_optimal_compositions_properties.py:70-80` and the
design tests at lines 219-235 apply the arm-pooled SE-ratio rule for the family, then check each
coverage leg alone (at least 0.90). The positive verdict needs both legs. On the pilot the joint
family at 8,400 is 0.9552 × 0.9893 = 0.945. Sibling T46 multiplied the two legs
(`test_learned_rule_optimal_value_design.py:505-527`, `calibration_pass`) and added a stress test
at one adverse pilot SE. The per-arm rule finds no R at all, because strata_s1 sits at 1.028.
Failure scenario: a contrast_0 coverage or strata_s1 SE-ratio miss, about 1 in 18 on the pilot,
turns a row red. The red-cell rule then calls it a defect suspect or reporting, and the support
row is lost or a rerun follows. Fix: set the count to the smallest multiple of 400 at which the
joint product is at least 0.95, which is 8,800 (0.952) or 9,200 for margin (0.958). Assert the
product in the design test. The cost is +2,000 to +4,000 draws, about 0.13 to 0.26 CPU-hours.

**M3. The weighted cell cannot detect a rule learned without the weights, and the declared row
would cover that case.** `_learned_rule_optimal_compositions_law.py:9-11, 133-135`: the weight
depends on W alone, so `d0^w = d0` and `g_w = g0`, and the cell is blind by construction to
(a) an outcome or rule fit that ignores the weights, and (b) a known mechanism that should be
`g_w`. The support row (`learned_rule_optimal_compositions.py:133-138`) keys only
`weighting=fixed` plus `known_mechanism`, and the key cannot see how the weight depends on (A, Y).
Failure scenario: a user passes `weights=` with a weight in (A, Y) and `treatment_probabilities=`
set to g0. The row reads "supported" on evidence that never exercised `d0^w ≠ d0` or
`g_w ≠ g0`. The only checks are the one-n unit test m1 (estimated g, `1 + AY`) and the M1
documentation contract. Fix, either way before the run: (i) declare in the row a limits sentence
saying the cell measures a weight in W alone, that the key does not see the weight's dependence,
and that `d0^w ≠ d0` rests on W-f3w and `test_the_fit_lands_on_the_weighted_optimal_value` at
one n; or (ii), stronger, use a weight `1 + c·A·Y` with known `g_w = g0(a|W)(1 + c·a·Qbar0(a,W)) /
Σ_a g0(a|W)(1 + c·a·Qbar0(a,W))` passed as `treatment_probabilities`. Then the cell measures the
weighted rule and the tilted mechanism, and the target control reads against `Psi^w_{d0}`
(0.6624 for c = 1, from impl-notes m1). Option (i) is enough to proceed. Option (ii) closes the
gap, at the cost of re-piloting one setting.

### Minor

- **m1. The weighted truth carries a 1.0e-5 trapezoid error.** At
  `_learned_rule_optimal_compositions_law.py:142-144, 197-198`, `weight(base.GRID)` gives the
  weight 1 at the grid node W1 = 0. The trapezoid then smears the jump, and the truth reads
  0.630774 against the exact 0.630764 (setting the node to 1.75 reproduces 0.630764). That is
  0.0006 SE, so no gate can move. Either note it beside `LIMITS`, or set the jump node to the
  mean of the two sides. The contrast bounds are off by about 1.5e-4 relative for the same kind
  of reason (rule kink at −0.1); the noise controls only.
- **m2. `initial_estimate` is NaN for strata and contrasts.** At
  `_learned_rule_optimal_compositions_law.py:466-476`, `_learned_rule_contrast_law.untargeted(
  result, tag)` already reads the contrast's untargeted plug-in. Pandas `max` and `median` skip
  NaN, so the displacement headlines are computed on the weighted, in-sample and intermediate
  rows only. Either use the contrast reader, or state in `CONFIGURATION` that these headlines
  cover three of the five settings.
- **m3. The budget is 3.8 CPU-hours, not 3.6,** from the pilot's per-draw seconds
  (`impl-notes-pr2.md` "Budget"). Immaterial.
- **m4. Two blind spots rest on witnesses, and the record should say so.** A fit that ignores Z
  (total-effect value 0.588) is 0.44 and 0.46 SE from the level truths, and the level-blind rule
  is 0.27 and 0.22 SE away, so the intermediate cell cannot detect either. The strata cell has
  no stratum-normalisation control (`learned-rule-strata` and `fold-evaluated-strata` have
  `unnormalised_curve_control`). Both rest on W-f3-id (bit-for-bit identity with the learned-rule
  fit, whose studies carry those controls) and on W-f3z. Name these dependencies in the record
  docstring and the README (`learned_rule_optimal_compositions.py:24-28`).
- **m5. No full smoke through the driver is recorded.** The harness tests exercise `_primary`
  and the property path with cap = 2, but not the primary summary, the performance tests,
  `extra_artifacts`, the manifest or the failure accounting. Run
  `python -m tests.canonical.learned_rule_optimal_compositions.regenerate --replicates 4 --jobs 2
  --allow-failures --output <scratch> --property-harness-check 3` before the declared run, as the
  siblings' READMEs document. The README's "Running" line also omits `--jobs` and `-u`.
- **m6. `test_each_labels_limit_is_the_declared_one` is not independent.** At design test lines
  41-45 it recomputes through the same `label_limits`. Add one independent `quad` check of
  weighted, the strata and z = 1 (the values above). It is cheap, and it catches a shared-grid
  error.
- **m7. The arm-pooled rule pools labels with different SE constructions.** It pools stratum
  curves, contrasts, in-sample and intermediate labels into one "arm" population, which is
  optimistic when the constructions differ (strata 1.021 and 1.028 against contrast 0.980). The
  M2 fix plus a T46-style adverse-pilot stress test covers this.

## What is right and should stay

- Every truth is a fixed quadrature parameter for its label's estimand, verified independently.
- One draw serves every label of its setting. The controls are derived from the positives. The
  target control has its own family, cell and stream.
- Rule L4 stops the run on a harness mismatch, an unexpected estimand set, a different key
  qualifier, or a non-finite estimate.
- The sizing pilot is committed, and its arithmetic is reproduced by tests.
- The record seed search is documented. All 54 design and harness tests pass
  (`-n 4`, 34 s).

## Delta check: 95145c1..5efda37 (rebased as ced10cd, identical study files)

**Verdict: approve.** The run can be declared. `git diff 5efda37 ced10cd` is empty for every
study, design, harness and canonical file, and for the two sibling tests. The 66 design and
harness tests pass, including the ltmle first-candidate test (`-n 4`, 56 s).

### M3, as built (weight 1 + A·Y with the weighted mechanism g_w)

- **The weighted law is right.** `Qbar_w(1,W) = 2Q/(1+Q)` and `Qbar_w(0,W) = Q0`. The W marginal
  is tilted by `E[w|W] = 1 + g0·Q1`. The mechanism is `g_w = g0(1+Q1)/(1+g0·Q1)`, which ranges
  over [0.418, 0.715] on the support, so positivity holds. The treated logit shifts by log 2, so
  the interaction logistic learner stays correct, and the threshold is `−0.1 − log 2 = −0.793`.
- **The truths reproduce.** My own `quad` code gives 0.6901078. A brute-force maximisation over
  thresholds puts the argmax at −0.795, which agrees with −0.793. The weighted value of the
  unweighted rule is 0.6623854 and the unweighted Ψ_d0 is 0.5771149. The curve SD is 0.604640:
  I computed the variance of `w·D_w/E[w]` under P over the four (A, Y) cells and got 0.6046396.
- **Both target controls have power.**
  - `target_gap_control` sits 0.1130 from the truth, which is 8.36 SE.
  - `unweighted_rule_control` sits 0.0277 from the truth, which is 2.05 SE. At the worst SE in
    the band (×1.07), and with a further half-SE bias toward its truth (the pilot shows −0.16 SD),
    coverage is about 0.71. Its exact upper limit at 1,200 draws is about 0.74, well below 0.92,
    so its power is effectively 1.
  - This control now witnesses a rule learned without the weights. The positive cell sees that
    too: coverage would be about 0.46.
- **The row now states its limits.** The support row carries a limits sentence for the Fix-16
  case (design mechanism g0 supplied beside weights in A or Y), and the CONFIGURATION text
  describes g_w. The pilot's weighted label was re-run at SE ratio 0.9825, coverage 0.9415 and
  bias −0.160.

### M2 sizing

These figures were recomputed from the committed CSV.
- Arm-pooled: mean 1.0044, tau 0.0139.
- Joint SE-and-coverage family: 0.9521 at 9,600 and 0.9574 at 10,000. The stress figure of 0.954
  is asserted by the design test.
- Primary: 0.9492 at 4,000 and 0.9601 at 4,400.
- Draws: 5 × (4,400 + 10,000) + 1,200 = 73,200, about 4.6 CPU-hours. The harness test's count
  matches.
- The strata_s1 pooling caveat is now stated in the record and the README.

### M1 support keys

The in-sample row declares `outcome_learner_family=parametric` and
`treatment_learner_family=known`. The new test builds every row with `point_row` and asserts
`is_covered_by` for every fitted key, both intermediate levels included, with options and
qualifiers equal. It also carries a deliberate-mutation check: the bare in-sample row differs on
`('options',)`.

### Stratum `unnormalised_curve_control`

The control is wired correctly:
- It is written by the draw and listed in `draw_cells`, so it matches `cells_of`.
- Its side is `"below"` in `SE_CONTROL_SIDES`.
- Its SE is the stored stratum curve times the fold share, using `fold_evaluated_strata`'s
  `curve_se` and `fold_shares` as the sibling does.

Its SE ratio is about 0.5, so it fails at any count. As the record says, it shows only that the
gate resolves a gross normalisation error. The sibling's `share_dropped` control is not carried
over, and W-f3-id carries that part.

### Seeds

`RESAMPLING_SEED = 20283472` passes every distinctness test: within the study, against every
other X11 study and pilot, against all registered record seeds, and against the smoke record.

### `test_learned_regimen_ltmle_design.py`: `>= 4`, not `== 5`

Keep `>=`. The candidate now clashes with 5 seeds, against the original 4, and the extra one is
this study's, as the new docstring says. The test witnesses a historical fact: the first seed
candidate was refused because it drew other X11 studies' seeds. That count can only grow as
X11 studies are added, so an exact `== 5` would break the ltmle test again with the next X11
study, coupling it to unrelated declarations. `>= 4` still fails if the clash disappears or the
seed set shrinks. Optionally, rename `FIRST_CANDIDATE_CLASHES` to say it is the count at
refusal.

### Residual notes (no action needed before the run)

- The weighted cell has the lowest pilot readings (SE ratio 0.9825, coverage 0.9415, bias −0.16)
  and is the most likely positive to come in near an edge. It is sized for, at 10,000 draws.
- The m5 driver smoke run (`--replicates 4 --allow-failures --property-harness-check 3`) is still
  worth doing first. It takes minutes.
