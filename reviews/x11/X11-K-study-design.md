# X11 PR K study design: `learned-regimen-ltmle`

Each section carries the time it was written; every sizing rule and choice was fixed before the
pilot reading it applies to. Section 8 of `X11-wave2-plan.md` is the specification, and note 8 of
`X11-K-impl-review.md` the truth template (this study integrates exactly instead of augmenting
with Monte Carlo units).

## Sizing rules (fixed before the pilot, 2026-11-02 03:12 UTC)

Every fit is at n = 2,000 on the one law of `tests/studies/_learned_regimen_law.py`, with ten
outer folds. Draw labels and their cells:

| draw | family | cells | arms per draw |
| --- | --- | --- | --- |
| primary `two_node` | primary | the declared fit | 1 fit |
| `declared` | `interval_calibration` | `declared__declared`, `declared__shrunken_se_control` (SE x 0.80), `declared__noise_control` (one bound unit) | 1 fit |
| `misspecified` | `conservative_coverage` | `misspecified__declared` (bias leg, exact coverage lower bound at or above 0.92, SE ratio published and read by no verdict), `misspecified__shrunken_se_control` (SE x 0.80, coverage interval wholly below 0.92) | 1 fit |
| `misspecified` | `targeting_necessity` | `misspecified__targeted` against `misspecified__untargeted` (the mean of the stitched node-1 initial values) | 1 fit |
| `declared` | `fold_locality` | `declared__fold_local` against `declared__validation_rows` (each fold's rules learned on its validation rows) | 2 fits |

Rules:

- **Counts.** Every count is the smallest multiple of 400, at least 1,200 (the floor of 1,000 as a
  multiple of 400), whose predictive probability that every verdict leg of its family that can
  fail passes is at least 0.95. The predictive law of each reading adds the pilot's own error
  once and the run's error once. No second pilot error is added; a conditional stress test reads
  the readings as known.
- **Primary.** The bias leg (99% interval of the standardized bias inside +/-0.25) times the
  coverage floor (exact 99% lower bound at or above 0.90).
- **`interval_calibration`.** The one positive: the SE-ratio leg by the per-cell (per-arm) model,
  `per_arm_pass` of `tests/studies/mtp_study_tools.py`, times the coverage leg (exact interval
  inside [0.92, 0.98]). The controls must each lie wholly below the SE-ratio band at the declared
  count with probability at least 0.999 on the pilot; a control that does not is a design defect
  to diagnose, not a reason to raise a count.
- **`conservative_coverage`.** The positive's bias leg times its coverage floor (exact lower bound
  at or above 0.92) times the control's coverage ceiling (exact upper bound below 0.92).
- **`targeting_necessity`** and **`fold_locality`.** The positive's bias leg (inside +/-0.25), the
  control's discrimination leg (outside +/-0.25) and the displacement at least 0.5 positive SDs,
  read as normal with the pilot's SE; the product over the legs.
- **Pilot.** Label 20271401 (refused before any draw if a sample seed meets a declared one). Three
  pilot cells of 4,000 draws each: `declared` (the declared fit; it reads the primary, the
  calibration cell and the positive arm of `fold_locality`), `validation_rows` (the
  `fold_locality` mutation on the same samples and fold seeds as `declared`), and
  `misspecified` (it reads `conservative_coverage` and `targeting_necessity`). The declared run
  draws every family from its own seeds.
- **Probe rule.** If a positive's rule gives no count up to 40,000, or if the counts together
  exceed the budget (75 minutes of fitting at 4 jobs on the pilot's timings), I diagnose the
  reading before any further draw. With no defect found, a second throwaway pilot of that cell
  alone (label 20271413, 4,000 draws) is drawn, and its counts read the pooled 8,000 draws. If
  the pooled reading still gives no count within the budget, the cell is declared at the
  remaining budget and published as a known risk, not resized.

## First pilot readings (label 20271401, read 2026-11-02 04:05 to 04:34 UTC)

Three cells of 4,000 draws at n = 2,000, written to `/home/user/x11-K-pilot/` (sha256 below). No
fit failed, no solver warning, rule L4 held on every row of every draw and the exactness gate on
every draw. Mean seconds per draw (fit and harness, 4 jobs, machine shared at load about 8 on
4 cores): 1.51, 1.49, 1.63.

| cell | SE ratio | coverage (99% exact) | std bias | other |
| --- | --- | --- | --- | --- |
| `declared` | 0.9745 | 0.9407 [0.9305, 0.9500] | +0.015 | oracle/sd 0.958; truth sd 0.0037; untargeted std bias +0.85 (own SD) |
| `declared`, SE x 0.80 | 0.7796 | 0.8740 | | |
| `declared`, noise | 0.7019 | 0.8235 | | |
| `validation_rows` | 0.9936 | 0.0100 | +4.29 (own SD) | paired displacement +4.24 positive SDs |
| `misspecified` (node 1 on `W2` alone) | 0.8400 | 0.8980 [0.8851, 0.9100] | -0.023 | oracle/sd 0.80; truth sd 0.018; SE x 0.80 coverage 0.814; untargeted +1.95 (own SD), displacement +2.06 |

Sizing on these readings under the fixed rules:

- primary 1,200 (0.992 at 1,200);
- `interval_calibration` 9,200 (per-cell rule; 0.149 at 1,200, 0.768 at 4,000); both
  controls fail with probability above 0.9999 at 1,200;
- `fold_locality` 1,200 (pass above 0.9999);
- `targeting_necessity` on `misspecified`: 1,200 (below);
- `conservative_coverage` on `misspecified`: no count. Its coverage interval lies wholly below
  the 0.92 floor.

**Probe rule triggered, diagnosis.** Two readings trigger it.

1. `conservative_coverage` has no count. Diagnosis: a design defect of the cell, not of the
   estimator path. The `W2`-only node-1 learner's limit contrast between the two node-1 arms is
   0.0266 at `W2 = 0` and 0.0145 at `W2 = 1` (quadrature, `misspecified_limit`'s branch means).
   Each fold's estimate of that contrast rests on about 450 rows per arm and level, with an SE
   of the same order. So the learned node-1 rule flips between "treat all" and "treat none" from
   fold to fold and draw to draw (truth SD 0.018, five times the declared cell's), and even the
   oracle SE at the fold rules reads 0.80 of the spread. This is the weak-margin regime (F27) for
   this learner. The plan's law requires a margin at each boundary, and I checked the margins
   only at the declared learner's limit. The cell fails the plan's condition, so it cannot test
   the claim it was meant to test (validity with node 1 misspecified and g correct).
2. The counts together exceed the budget: 9,200 + 1,200 + 2,400 + 1,200 + at least 1,200 fits
   at 1.5 s each over 4 jobs is about 95 minutes, against 75. Diagnosis of the calibration
   reading: no defect. The two halves read 0.981 and 0.968, the bootstrap SD of the ratio is
   0.011, the error kurtosis is 2.96, and the count is driven by the pilot's own error on a
   ratio 4 SDs inside the band. Part of the time excess is the shared machine.

## Choices driven by the first pilot (fixed 2026-11-02 04:35 UTC, before any further draw)

- **`conservative_coverage` gets a new learner** (pilot-driven, disclosed). I compared candidate
  misspecified node-1 learners by quadrature at their limits before any draw:

  | learner | limit rule value | plug-in bias (SEs at n = 2,000) | node-1 treated | rows with arm gap < 0.01 |
  | --- | --- | --- | --- | --- |
  | `(W1, W2)` linear | 0.5579 | -0.09 | 0.343 | 0.050 |
  | `W1` linear | 0.5577 | -0.09 | 0.346 | 0.050 |
  | `W2` only (first pilot) | 0.4695 | +2.65 | 1.0 | 0 (but a gap of 0.015 to 0.027 everywhere) |
  | `(W1^2, W2)` linear | 0.5046 | +2.17 | 0.497 | 0.078 |
  | `(abs W1, W2)` linear | 0.4993 | +2.47 | 0.578 | 0.077 |

  The linear learners are misspecified in form but learn a near-optimal rule. I take
  `squared_w1`, least squares on `(W1^2, W2)`. It is misspecified in a way that matters (limit
  value 0.053 below the optimum, plug-in bias 2.17 SEs), and its node-1 boundary is a threshold
  in `|W1|` crossed with a nonzero slope, so it has a margin. The treatment and censoring models
  stay correct.
- **`targeting_necessity` keeps the `W2`-only learner**, renamed `drop_w1`. Its verdict reads
  only the bias legs and the displacement, and the first pilot reads them at 1,200 draws with
  pass probability 0.999 or more. The cell's under-coverage is disclosed and read by no verdict.
- **A redesign pilot** of `squared_w1` alone: label 20271437, 4,000 draws, seed index 0,
  written to `/home/user/x11-K-pilot/redesign/`. Its count follows the same rule as before:
  the positive's bias leg times its coverage floor (0.92) times the control's coverage ceiling.
  If it gives no count up to 40,000, or if its coverage reading is below 0.92, the cell is not
  redesigned again. It is declared at 1,200 and published as a known risk with the reason, and
  the support row's condition still reads its verdict.
- **The probe of the declared calibration cell**: label 20271413, 4,000 draws, seed index 0,
  written to `/home/user/x11-K-pilot/probe/`. The calibration count reads the 8,000 draws
  pooled with the first pilot, under the per-cell rule with `pilot = 8,000`. If the pooled count
  plus the other counts still exceeds the budget on the pooled timings, the calibration cell is
  declared at the largest multiple of 400 that fits the budget, and published as a known risk.

## Redesign pilot (label 20271437, read 2026-11-02 05:05 UTC)

`squared_w1`, 4,000 draws at n = 2,000, in `/home/user/x11-K-pilot/redesign/`. No fit failed,
no solver warning, rule L4 and the exactness gate held on every draw; 1.73 s per draw.

| reading | value |
| --- | --- |
| SE ratio | 0.9953 (read by no verdict) |
| coverage | 0.9455 [0.9356, 0.9543] |
| std bias | -0.024 |
| oracle/sd | 0.932; truth mean 0.4995, SD 0.0091 |
| SE x 0.80 control coverage | 0.8833 [0.8696, 0.8960] |
| untargeted | std bias +2.57 (own SD), displacement +2.65 |

`conservative_coverage` count under the fixed rule: 2,400 (0.972; 2,000 gives 0.938). The
`targeting_necessity` count on the `drop_w1` cell of the first pilot (positive -0.023, control
+1.95 in its own SD, displacement +2.06): 1,200 (above 0.9999).

## Probe of the declared cell (label 20271413, read 2026-11-02 05:32 UTC)

`declared`, 4,000 draws, in `/home/user/x11-K-pilot/probe/`. No failure, no solver warning,
rule L4 and the exactness gate on every draw; 1.58 s per draw. SE ratio 0.9646, std bias
-0.005, coverage 0.9433. Pooled with the first pilot (8,000 draws): SE ratio 0.9695, std bias
+0.005, coverage 0.9420.

The per-cell rule gives 9,200 on the pooled draws (and 22,000 on the probe alone). The budget
on the pooled timings (1.589 s per draw, mean over the five pilot cells) is
`75 * 60 * 4 / 1.589 = 11,327` fits. The other counts take 7,200 fits (primary 1,200,
coverage 2,400, necessity 1,200, fold locality 2 x 1,200). So the probe rule's fallback sets
`interval_calibration` at the largest multiple of 400 left, **4,000**, published as a known
risk: its pooled predictive pass is 0.720, and 0.767 with the pooled readings taken as known.
Both controls fail at 4,000 with probability above 0.999 (shrunken SE ratio 0.780, noise
0.702 on the first pilot).

# The declaration (commit `c826dfd6` on `x11-pr-k`)

## Law and truths

One law, `two_node` (`tests/studies/_learned_regimen_law.py`):

- `W1 ~ U(-1, 1)`, `W2 ~ Bernoulli(0.5)`; `logit g1 = 0.8 W1 - 0.3 W2`;
  `logit P(C1 = 1) = 2.5 + 0.3 W1`;
- `L2 ~ N(0.5 W1 + 0.2 W2 - 0.8 A1, 1)`; `logit g2 = -0.2 + 0.3 L2 + 0.4 A1`;
  `logit P(C2 = 1) = 2.5 - 0.2 L2`;
- `logit Qbar0 = -0.2 + 0.6 W1 - 0.2 W2 + 0.3 L2 + a2 (-0.1 + 1.2 L2 - 0.6 a1) + a1 (0.3 + 1.2 W1)`.

| quantity | value |
| --- | --- |
| optimal pair value | 0.557923 (Monte Carlo of the intervened law agrees within 4 SE, harness test) |
| efficiency bound at the optimal pair | 0.894934 |
| node-1 treated / node-2 treated | 0.360 / 0.341 |
| node-2 threshold | `L2 > 0.083` at `a1 = 0`, `L2 > 0.583` at `a1 = 1` |
| static regimens (0,0), (0,1), (1,0), (1,1) | 0.4371, 0.4586, 0.4600, 0.2635 |
| weak-margin diagnostic | node 2: 5.6% within 0.1 logit; node 1: 4.0% with a value gap below 0.01 |
| `squared_w1` limit | rule value 0.504591, 50% treated at node 1, plug-in bias 2.17 SEs, 7.8% within 0.01 of its crossing |
| `drop_w1` limit | rule value 0.469496 (treats all), plug-in 0.529063, bias 0.0596 (2.65 SEs), arm contrast 0.0266 and 0.0145 |
| quadrature accuracy | 1,001 points and 24 nodes against 16,001 and 64: under 3e-5 (harness test) |

Each row's truth is the stacked value `sum_v (n_v / n) Psi(d_v)` of the fit's own fold rule
pairs (`truth_varies_by_replicate`). The pilot truth means: 0.5524 (SD 0.0037) for `declared`,
0.4995 (SD 0.0091) for `squared_w1`, 0.4874 (SD 0.018) for `drop_w1`, 0.5151 for the
validation-row control's own rules.

## Cells

| family | cell | n | R |
| --- | --- | --- | --- |
| primary | `two_node` | 2,000 | 1,200 |
| `interval_calibration` | `two_node__declared`, `__shrunken_se_control` (x0.80), `__noise_control` (one bound unit) | 2,000 | 4,000 |
| `conservative_coverage` | `squared_w1__declared`, `__shrunken_coverage_control` (x0.80) | 2,000 | 2,400 |
| `targeting_necessity` | `drop_w1__targeted`, `__untargeted` | 2,000 | 1,200 |
| `fold_locality` | `two_node__fold_local`, `__validation_rows` (2 fits per draw) | 2,000 | 1,200 |

Verdicts: the framework defaults on `estimate - truth`; `calibration_rule` without an efficiency
band; `learned-rule-contrast`'s `coverage_verdicts` and `COVERAGE_RULE`, copied; the necessity
rules for `TARGETING_NECESSITY` and `FOLD_LOCALITY` (displacement at least 0.5).

The controls the coordinator required: rules learned on validation rows (`fold_locality`,
control arm; first pilot std bias +4.29 in its own SD, coverage 0.010), SE x 0.8 (the
calibration and coverage controls), and the untargeted plug-in (`targeting_necessity`).

## Support row and registration conditions

`G47 = long_row("G47", ["learned-regimen-ltmle"], regimens=("learned",), splitting=("cross_fitted",))`,
licensing `point` and `wald`. The design test builds it and checks that its key equals a fit's
`support_key` and that no existing row has it. It is added if and only if every declared
verdict passes: the primary (bias leg, coverage floor, SE sanity), `interval_calibration`
(positive and both controls), `conservative_coverage` (positive and control),
`targeting_necessity` and `fold_locality`. A red cell is diagnosed before a route is chosen;
with no defect found it is published red under `reporting` with an owner row and the row is not
added. The row would not cover `q_bounds=`, node bounds, `ratio_trim=`, stopping rules, known
mechanisms or a misspecified treatment or censoring model.

## Gates read by code

- Rule L4: `law.harness` refits every fold's Q-learning with scikit-learn and raises
  `HarnessMismatch` on any row whose rule pair differs; the driver's
  `--property-harness-check` prints the rule agreement by cell.
- Exactness: `law.harness` rebuilds the stacked curve's variance from the stored node steps and
  raises beyond a relative `EXACTNESS_TOLERANCE = 1e-8`.
- `law.measured` raises on a non-finite estimate or SE, on another reported parameter, and on a
  key without the `learned` regimen kind.
- Mutation witnesses in `tests/unit/test_learned_regimen_ltmle_harness.py`: refitting with the
  wrong node-1 learner is refused; a variance moved by 1e-6 is refused; the validation-row rules
  differ from the fold-local ones and are refused without `mutation=True`; the swap of
  `learn_fold_rules` is restored on an exception.

## Seeds

- Record `SEED = 20271431`, `RESAMPLING_SEED = 20271432`: the first candidate from 20271421 in
  steps of 10 whose 10,000 declared sample seeds meet no RM30 or X11 study's and no pilot seed.
  20271421 drew one seed of another X11 study (pinned in the design test).
- Rule L3 adds no suffix to any property draw.
- Pilot labels 20271401 (indices 0 and 2), 20271413 and 20271437 (index 0), each refused by the
  script before any draw had it met a declared seed. The design test re-checks them against the
  final union.
- `declared_sample_seeds()` in `tests/canonical/learned_rule_run.py` now unions K's seeds and
  names the study; the `learned-rule-strata` row of `provenance-revisions.md` records the new
  hash `39a9b221...` with the result-neutral judgement. The seven other X11 design tests and
  `test_learned_rule_study_harness` (count +10,000) include K.

## Cost and run

11,200 fits: about 17,800 core-seconds on the pilot timings (taken on a machine shared at load
8 on 4 cores), or about 74 minutes at 4 jobs; the uncontended prototype timing (0.75 s per draw)
gives about 35 minutes.

```bash
cd /home/user/x11-pr-k
python -u -m tests.canonical.learned_regimen_ltmle.regenerate --jobs 4 --output <empty scratch directory>
```

The smoke run (`--replicates 4 --jobs 2 --allow-failures --property-harness-check 3`) wrote its
artefacts; rule agreement was 1 on every row of every cell and there were no solver warnings.

## Pilot rows (keep until the design review is done)

| file | sha256 |
| --- | --- |
| `/home/user/x11-K-pilot/declared.parquet` | `87905da0d9c70828732a8106ba010e997267b97a29138ef7450e675f0fde71df` |
| `/home/user/x11-K-pilot/validation_rows.parquet` | `3f1ed41682af69a1f1ffe94810876099668319d85471624733ee02a253a9a0f5` |
| `/home/user/x11-K-pilot/misspecified.parquet` (`drop_w1`) | `1172aff4a3239aa72f59db3a114a31c2dd2cf3fc95eb9b1797021092f28e0bed` |
| `/home/user/x11-K-pilot/probe/declared.parquet` | `3c116cf3ed2eca9b830d38f2887d8fed67f610b7b8cfa2cef138a0755b000257` |
| `/home/user/x11-K-pilot/redesign/squared_w1.parquet` | `520414e4dc86e10b4caf1eef61a53ff57148b9c86ad8978fa291fc3e7c393a41` |

The script is `reviews/x11/scripts/X11-K-calibration-pilot.py`; its `misspecified` cell now
names the learner `drop_w1`, the name the law module gave the unchanged learner after the first
pilot.

## Pilot-driven choices (all disclosed)

1. `conservative_coverage` moved from `drop_w1` to `squared_w1` after the first pilot showed no
   count (weak-margin limit of `drop_w1`), with a redesign pilot.
2. `targeting_necessity` kept `drop_w1`; the learner was renamed from `misspecified`.
3. The calibration count was set by the probe rule's budget fallback (4,000) rather than the
   per-cell rule (9,200).
4. The record seeds moved from 20271421 to 20271431 (a seed clash, a rule fixed before the
   pilot, not a reading).

## Open questions

- **Calibration at 4,000 is a 28% risk of a red cell.** The budget rule read pilot timings
  taken on a shared machine. On an idle machine 9,200 calibration draws (16,400 fits) would take
  about 51 minutes at 4 jobs (0.75 s per draw). The rule as fixed gives 4,000. Raising it is the reviewer's call
  and would need a recorded exception to the rule, not a silent change.
- **`drop_w1` under-covers** (0.898; SE ratio 0.84) because its limit arm contrast is small.
  Its family reads no coverage, but a reviewer may prefer `squared_w1` (untargeted displacement
  +2.65 on the redesign pilot) for `targeting_necessity` too, which would remove the weak-margin
  learner from the study. That needs no new pilot reading.
- **Merge with J.** J's branch also edits `declared_sample_seeds()`, the same provenance row
  and the same design-test lists. Whichever merges second must union both studies and recompute
  the driver hash.
- The plan's untargeted plug-in control is read under `targeting_necessity` on `drop_w1` only.
  The declared learners' plug-in is also biased (+0.85 in its own SD, displacement +0.77 on the
  first pilot), so a second necessity label on `two_node` would likely pass at 1,200 from the
  calibration draws' own fits at no extra fitting cost. It is not declared; the reviewer may ask
  for it.

# Design review changes (commit `d41fde5a` on `x11-pr-k`, 2026-11-02)

The review (`X11-K-study-design-review.md`, APPROVE WITH CHANGES) required findings 1, 2, 4, 5,
7, 11, 12 and 13 before the run. Finding 10 (the merge with J) is deferred: J merges to main
first, then main is merged into K and the seeds are unioned there. No law, threshold, margin or
gate changed beyond what the review specifies. The pilot rows are kept, unchanged.

## Exception to the probe rule's budget fallback (finding 1)

`interval_calibration` is declared at **9,200**, the per-cell rule's own count on the pooled
8,000 pilot draws, in place of the fallback's 4,000. The condition for the exception:

- The per-cell rule was fixed at 03:12, before any pilot, and both the first pilot and the
  pooled draws give 9,200 under it. No run row exists, and the run draws fresh seeds.
- The budget clause is an operational cap, and its input was mismeasured relative to the run
  host. The pilot timings (1.589 s per fit) were taken with 4 jobs on 4 cores at load about 8,
  about twice the uncontended cost (the review measured 0.84 s at load 4; the prototype 0.75 s).
- Raising a count cannot make the claim easier to pass falsely. A true ratio below 0.93 passes
  with probability below 0.005 at any count. The direction test of the J review applies: a
  fallback may raise a count, and lowering one after a favourable reading is what is refused.

| predictive reading | 4,000 | 9,200 |
| --- | --- | --- |
| per-cell model, pooled 8,000, pilot error once (governing) | 0.720 | 0.952 |
| pooled readings taken as known | 0.767 | 0.993 |
| pooled, with the pilot's bootstrap SD | 0.820 | 0.981 |
| first pilot alone | 0.768 | 0.953 |
| probe alone | 0.584 | 0.841 |

**Run-host timing condition** (written here before any timing is taken). On the run host and
the L7 runtime, the L7 smoke's `--property-harness-check 3` prints its wall time. If its mean
core-seconds per fit, times the declared 17,600 fits, over 4 jobs is at most 75 minutes (at most
about 1.02 s per fit), the count stays 9,200. Otherwise it is the largest multiple of 400 that
fits, published as a known risk with its predicted pass. The measured timing is recorded here
before the declared run. The design test pins the 1.023 s ceiling, the 17,600 fits and the
fallback's 4,000 (0.720) as a statement of what it would have given.

## The learners are not correct models of the estimator's regressions (finding 2)

The node-2 learner is a correct model of each stratum `(A1, A2)` in the Q-learning that learns
the rules (rule L4 pins that Q-learning). The estimator's own outcome regressions pool the
followers of the stitched pair over the strata, with no treatment column, so there the true
regression is the stratum logits glued at the learned thresholds. The main-terms logistic and
the cubic are approximations there. The treatment and censoring models are correct in every
cell, and coverage rests on them (JCI Cor 3: the curve omits `D_g` and is conservative). The
review's n = 100,000 fits put the asymptotic SE ratio between 1.00 and about 1.02. The text
changed in the law module docstring, the study docstring, `CONFIGURATION["learners"]` and
`["law"]`, the README's learners row and its registration bullets, and here. The statement in
"Law and truths" and the cells above that call the learners correct is superseded by this one.

## `targeting_necessity` moves to `squared_w1` (finding 4)

The plan's law requires a margin at each boundary, and `drop_w1`'s limit arm gap (0.015 to 0.027
everywhere) fails that condition on the whole support. `targeting_necessity` now reads
`squared_w1`, with its own 1,200 draws under the label `squared_w1`. Its pilot reading is the
redesign pilot's: positive -0.023974, control +2.571193 (own SD), displacement +2.646166; the
predicted pass at 1,200 is above 0.9999. The move cannot help a verdict, because `drop_w1` also
passes above 0.999 (pinned). No cell reads `drop_w1` now; the law module keeps the learner and
its limit as the reason for both moves. Pilot-driven choice 2 above becomes: "targeting_necessity
moved to `squared_w1` for the plan's margin condition (design review)".

## The untargeted plug-in on the declared learners (finding 5)

A second `targeting_necessity` label, `two_node`, on the declared learners, with arms `targeted`
and `untargeted` under the same `Necessity` declaration (the minimum displacement over the two
labels), and its own 1,200 draws. Its pilot reading is the 8,000 pooled `declared` draws:
positive +0.004671, control +0.839936, displacement +0.764960; predicted pass above 0.9999 at
1,200 (read with the pooled pilot's error). The bias it resolves is a finite-sample bias at
n = 2,000 whose limit is about 0, not a confounding bias. It joins G47's condition.

## Which plug-in each bias number describes (finding 7)

`node1_limit`'s `plug_in` is the Q-learning's branch plug-in (each arm's projection at the chosen
arm). The study's untargeted control is the mean of the estimator's node-1 initial values, one
regression over the followers of the stitched pair. So 2.17 SEs (`squared_w1`) and 2.65 SEs
(`drop_w1`) are the Q-learning plug-in's limit biases. For `squared_w1` the untargeted control's
bias is measured, not pinned; the review's projection puts its limit at 0.04736 (2.23 SEs). The
law docstring, `node1_limit`'s docstring, the study docstring and the README say so.

## G47's text (finding 11)

A stopping rule does not key apart: it has G47's key and reads experimental through its fit
condition. The `SUPPORT_ROWS` comment and the README now say "admitted experimental and keyed
apart" for node bounds, `ratio_trim`, an uncensored panel and a known mechanism, and "made
experimental by its fit condition" for a stopping rule. Neither `n` nor the fold count is in the
key, so the limits name ten folds and n = 2,000.

## Runtime, run form and L7 (finding 12)

- **The pilots and both smokes ran on the venv, not on L7.** The venv is Python 3.13.17,
  numpy 2.5.4, scipy 1.18.1, pandas 3.1.0, scikit-learn 1.9.1 and joblib 1.6.0; rule L7 pins
  3.13.7, 2.4.6, 1.18.0, 3.0.5, 1.9.0 and 1.5.3. That is acceptable for sizing. A smoke never
  calls `runtime_refusals`, so the smoke must run again on L7 before the declared run, and it
  provides the timing for finding 1.
- The README's run block now sets the five thread variables and `PYTHONPATH` to the tree's
  `src`, runs the L7 smoke first, then the declared run into an empty directory outside the
  repository. A declared run also needs a clean tree and `HEAD` equal to its upstream; `x11-pr-k`
  has no upstream, and I was told not to push, so setting one is left to the coordinator.
- Runtime: 17,600 fits at 0.75 to 0.84 s take 55 to 62 minutes at 4 jobs; allow 70 to 80 with
  the summary bootstraps, with nothing else on the host.
- Not done here: the Clopper-Pearson scan in L7 scipy 1.18.0. No L7 interpreter is in this
  environment. It belongs with the L7 smoke.

## Design-test details (finding 13)

`PILOT["misspecified"]` is renamed `PILOT["squared_w1"]`. The stress test now reads the
readings as known (`pilot=None` throughout, with `bias_pass` accepting it). `primary_pass` says
it omits the SE sanity leg, which cannot fail at 0.97 with the band (0.80, 1.20).

## New totals

| family | cell | n | R |
| --- | --- | --- | --- |
| primary | `two_node` | 2,000 | 1,200 |
| `interval_calibration` | `two_node__declared`, `__shrunken_se_control`, `__noise_control` | 2,000 | 9,200 |
| `conservative_coverage` | `squared_w1__declared`, `__shrunken_coverage_control` | 2,000 | 2,400 |
| `targeting_necessity` | `squared_w1__targeted`/`__untargeted`; `two_node__targeted`/`__untargeted` | 2,000 | 1,200 each |
| `fold_locality` | `two_node__fold_local`, `__validation_rows` (2 fits per draw) | 2,000 | 1,200 |

16,400 sample seeds and 17,600 fits. The record seeds stay 20271431 and 20271432: re-applying
the seed rule to the new draws, 20271421 meets 2 seeds of the other X11 studies on this branch
(pinned), and 20271431 meets none and no pilot seed. No rule-L3 suffix arises.
`test_learned_rule_study_harness` counts K at +16,400. G47's joint predicted pass is about 0.92.

The open questions above are answered: 1 (calibration at 9,200, finding 1), 2 (`squared_w1`,
finding 4) and 4 (the declared label, finding 5). Question 3 (merge with J) is finding 10,
deferred.

## Run outcome and registration (2026-11-04)

The declared run passed every cell. Its artefacts are at `1f21f157` on `x11-pr-k`, committed on
`9057840a` (the K merge with main after #551, K0, merged). The run log records commit `9057840a`
equal to its upstream, a clean tree, L7 (Python 3.13.7, numpy 2.4.6, scipy 1.18.0, pandas 3.0.5,
scikit-learn 1.9.0), one thread per library, 4 cores, and exit code 0.

| verdict | reading |
| --- | --- |
| primary `two_node` (1,200) | coverage 0.954 (99% CP 0.936 to 0.968), SE ratio 1.017 (0.969 to 1.069), standardized bias 0.011: pass |
| `interval_calibration` positive (9,200) | coverage 0.9386 (0.932 to 0.945), SE ratio 0.979 (0.960 to 0.998): pass |
| `interval_calibration` controls | shrunken-SE SE ratio 0.783, noise 0.702, both wholly below 0.93: pass |
| `conservative_coverage` `squared_w1` (2,400) | positive coverage 0.940 (lower end 0.926, floor 0.92); control 0.865 (upper end 0.882): pass |
| `targeting_necessity` (1,200 each) | untargeted bias 0.060 (`squared_w1`) and 0.0157 (`two_node`); smaller displacement 0.768: pass |
| `fold_locality` (1,200) | control bias 0.090; displacement 4.27: pass |
| failures and warnings | 0 failed fits, 0 solver warnings, rule refit agreed on every row of every draw |

Timing. The L7 smoke's `--property-harness-check 3` fitted 33 rows in 3.5 s wall at 4 jobs,
about 0.42 s per row. That is an estimate: the harness prints no per-fit time. It is well under
the condition of finding 1 (at most about 1.02 s per fit), so calibration ran at 9,200. The
declared run took 3,243.5 s (54 min) wall, itself under the 75-minute budget.

Process note. The runner launched the full run detached once, killed it about a minute in, before
any output was written, and relaunched it on the same commit with a clean tree. The committed
artefacts are the second launch's. Nothing from the first launch reached the output directory.

Registration. G47 is registered as declared (`long_row("G47", ["learned-regimen-ltmle"],
regimens=("learned",), splitting=("cross_fitted",))`, `point` and `wald`), with the limits that
"What registration must state" lists. The clause-binding search bound 12 of 13 clauses; the
13th, `conservative_coverage` "bias equivalent", carries the reason "implied by: coverage at or
above the calibration floor", which `implied_by` verified (no refuting row): the coverage floor
of 0.92 is the stricter clause, so the bias leg never fails alone at this count.
