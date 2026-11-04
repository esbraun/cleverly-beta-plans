# X11 PR I study design: `learned-rule-optimal-value`

Declared on the cleverly-tmle worktree `/home/user/x11-pr-i`, branch `x11-pr-i`, in commit ece38ef
"Declare the learned-rule-optimal-value study (X11 PR I)", on top of 4bff04b ("Fix the
optimal-rule-value implementation review findings"). No declared run was made.

Modules:
- `tests/studies/_learned_rule_optimal_law.py`: the three blips, the draw (same RNG order as
  RM30's `base.draw`), the known treatment probabilities, the learners (RM30's six products, and
  the hinge learner), the quadrature helpers moved from `tests/unit/test_learned_rule_optimal.py`
  (`rule_moments`, `limit_blip`, `optimal_rule`, `target_gap`, `law_limit`), and the harness
  (fold-rule refit with rule L4, `psi~0n`, regret, `rule_disagreement`). The W-f2 unit witness
  now calls `wrong_limit_qbar` and `target_gap` from it, so the witness and the study share one
  quadrature.
- `tests/studies/learned_rule_optimal_value.py`: the record, the gate (`LIMITS`, `gated`), the
  primary runner, `SUPPORT_ROWS`.
- `tests/studies/learned_rule_optimal_value_properties.py`: the property families, verdicts,
  summary columns and `PROPERTY_RULES`.
- `tests/canonical/learned_rule_optimal_value/{__init__,regenerate}.py` and its README.

`tests/canonical/learned_rule_run.py` unions this study's seeds into `declared_sample_seeds()`
(result-neutral; new hash `0b444e9a...` in the `provenance-revisions.md` row, with a sentence
naming PR I). The other X11 design tests and `test_learned_rule_study_harness` add this study to
their seed unions (+18,400 seeds after the design review; 30,400 as declared) and to the smoke loop.

Unit tests:
- `tests/unit/test_learned_rule_optimal_value_design.py` (29): limits by quadrature and a
  `n = 10^6` Monte Carlo cross-check, the gate and its mutations, the efficiency bound (against
  PR G's `TAG_BOUNDS` and `base.rule_value` on the same `d0`), the control's `n`, the hinge law,
  the cells, settings, manifest and module list, the support row, docstring numbers, the seeds
  (including the pilot labels) and the sizing from pinned pilot readings.
- `tests/unit/test_learned_rule_optimal_value_harness.py` (35): draws, Monte Carlo value and
  variance, learners and their limits, fits and support key, a known-g mutation (dropping the
  probabilities must drop the `known_mechanism` qualifier), truth, regret and rule-L4
  mutations, primary rows, the property path, the control verdict, report columns, the rules
  reproducing the verdicts, and lost-fit accounting.

## Subject

`TMLE(learned_rule=LearnedRule(), estimands=["ey_optimal_rule"], n_folds=10,
cv_evaluation=True, targeting_scheme="pooled", g_bounds="auto")`, reporting
`ey_optimal_rule[learned rule]`. The truth is the fixed `Psi_d0 = E Qbar0(d0(W), W)`, so
`truth_varies_by_replicate=False`. Known `g` is passed as `treatment_probabilities`; the support
key then reads family P12, splitting `("fold_evaluated",)`, qualifiers `{"known_mechanism"}`.

## Laws

RM30's covariates and `logit g0 = 0.3 W1 - 0.2 W2`,
`logit Qbar0(a, W) = 0.2 + 0.5 W1 - 0.3 W2 + a b(W)`.

| law | blip `b` | learner | truth `Psi_d0` | bound | treated by `d0` | tie mass | disagreement | margin | limit value |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `non_exceptional` | `0.1 + W1` | RM30 six products | 0.577115 | 0.664438 | 0.549875 | 0 | 0 | 4.07 | 0.577115 |
| `wrong_limit` | `3 (W1^2 - 0.5)` | RM30 six products | 0.557421 | 0.691165 | 0.29275 | 0 | 0.29275 | 1.965 | 0.512179 |
| `partially_exceptional` | `(W1 - 0.2)_+` | six products + `A (W1 - 0.2)_+` | 0.547362 | 0.669159 | 0.399875 | 0.600125 | 0 | 2.0775 | 0.547362 |

All by the trapezoid rule on 4,001 points of `W1` for each level of `W2`. The hinge learner adds
the one feature that makes it a correct model of `partially_exceptional`, so C3f holds there and
the cell isolates C7.

## Gate (read by code)

`gated(law)` reads `LIMITS`: tie mass 0 (C7), disagreement of the learner's limit with `d0` off
the tie set at most 0.001 (C3f), and `max_t P(0 < |b0| <= t) / t <= 10` for
`t in (0.005, 0.01, 0.02, 0.05)` (C8 with margin exponent 1). Only `non_exceptional` gates.

## Cells

| family | law | g | n | R | role |
| --- | --- | --- | --- | --- | --- |
| primary | `non_exceptional` | known | 2,000 | 1,600 | gated |
| `interval_calibration` | `non_exceptional` | known | 2,000 | 13,200 | positive + shrunken SE (×0.80) + noise (one bound unit) |
| `optimal_target_control` | `wrong_limit` | known | 2,500 | 1,200 | control: passes iff the exact 99% coverage CI lies wholly below 0.92 |
| `estimated_g_report` | `non_exceptional` | estimated | 2,000 | 1,200 | diagnostic, no verdict |
| `exceptional_law_report` | `partially_exceptional` | known | 2,000 | 1,200 | diagnostic, no verdict |

Total 18,400 draws (30,400 as first declared; see "Design review changes"). Descriptive columns
on every row: `rule_value` (`psi~0n`, the fit's own fold rules refit with rule L4 and integrated
by the same quadrature), `regret = Psi_d0 - psi~0n`, `rule_disagreement`. Each cell's summary
publishes mean regret, mean/min/max disagreement, and the standardized bias, coverage and SE
ratio of `estimate - psi~0n` (`rule_value_standardized_bias`, `rule_value_coverage`,
`rule_value_se_ratio`). No verdict reads them.

The "one n" issue: property rows carry their own `n` and the primary carries `scenario_n`, so
`record.n = 2,000` is the primary's and the control runs at 2,500. Condition for 2,500 (W-f2's):
the smallest multiple of 500 at which the limit gap 0.0452 is at least three SEs of the limit
rule's curve (2,085 needed; 2,000 gives 2.94; 2,500 gives 3.29). It is set by quadrature, not
by a pilot.

## Pilot (label 20269193, 4 jobs, n as declared)

Draws: known 4,000, wrong_limit 4,000, estimated 1,000, partial 1,000. About 0.2 core-s per fit; no failed fit, no solver warning, rule L4 held on every row.

| cell | SE ratio | std. bias | coverage | disagreement mean (min, max) |
| --- | --- | --- | --- | --- |
| known `non_exceptional` vs `Psi_d0` | 0.9714 | -0.1041 | 0.9360 | 0.0774 (0.0265, 0.3045) |
| same vs `psi~0n` (descriptive) | 0.9794 | -0.0099 | 0.9415 | |
| `wrong_limit` | 1.0130 | -3.2946 | 0.0922 | 0.0068 (0, 0.2688) |
| estimated g | 0.9807 | -0.1191 | 0.9370 | 0.0773 (0.0295, 0.2145) |
| `partially_exceptional` | 0.8824 | -0.0238 | 0.9080 | 0.2856 (0, 0.7095) |

Mean regret 0.001445 (0.094 estimate SDs). Calibration controls on the gated pilot: shrunken
(0.7771, 0.8698), noise (0.6971, 0.8297), both well outside the bands (0.93, 1.07) and
(0.92, 0.98).

Probe (label 20269211, gated cell, 4,000 draws; rule fixed before it ran: each count is the
larger of the declared rule's counts on the first pilot and on the pooled 8,000):
probe (0.9976, -0.1046, 0.9495), pooled (0.9843, -0.1044, 0.9428); vs `psi~0n` (1.0067,
-0.0112, 0.9497); regret 0.001396 (0.0935 SD); shrunken (0.7981, 0.8832); noise (0.6999,
0.8300).

## Sizing

Smallest multiple of 400, at least 1,000, with predictive family-wise pass >= 0.95
(`tests/studies/mtp_study_tools`).

- Primary (bias leg × coverage floor 0.90): pilot 1,600 (0.987; 1,200 gives 0.9435); pooled
  1,200. Declared 1,600.
- Calibration (per-arm SE-ratio leg × coverage inside the band): pilot 13,200 (0.9525; the SE
  leg alone gives 11,200); pooled 4,400; probe alone 3,200. Declared 13,200.
- Control: coverage 0.092 against the 0.92 ceiling passes with probability about 1; the floor
  gives 1,200.
- Reports by rule: both at the floor (1,200). The estimated-g report was first declared at the
  calibration count (13,200); the design review cut it (see "Design review changes").

Robustness without double-counting pilot error: the calibration stress test takes one adverse
pilot SE on each of the SE ratio and the coverage and gives 0.969 at 13,200.

## Seeds

Record `SEED = 20269151`, `RESAMPLING_SEED = 20269152`, with rule L3 suffixes per family. The
first candidate, 20269121/22, shared 5 sample seeds with other X11 studies, including an
identical RM30 `non_exceptional` n = 2,000 dataset (calibration r632 = RM30 root_n n_2000 r3902)
and a shared (W, A) draw (exceptional r232 = RM30 calibration r3212). Candidates stepping by 10
were checked in order before any draw: 20269131 shared 2, 20269141 shared 4, 20269151 shared
none. Result-blind. Pilot labels 20269177 and 20269187 hit declared sample seeds and were refused
by the script before any draw; 20269193 and 20269211 share none. The design test pins this.

## Runtime and run

18,400 fits at about 0.20 to 0.22 core-s each: about 3,800 core-s, roughly 16 min of fitting at
4 jobs (30,400 fits, about 26 min, as first declared).
Timed locally (Python 3.13.17, numpy 2.5.4), not in the rule-L7 environment.

```bash
python -u -m tests.canonical.learned_rule_optimal_value.regenerate --jobs 4 --output <empty scratch directory>
```

Smoke (`--replicates 4 --jobs 2 --allow-failures --property-harness-check 3`): exit 0, seven
artefacts and a manifest; the harness check fitted 18 rows, rule agreement 1 and no solver
warning in all six cells. The divide-by-zero warning in the SE-ratio bootstrap is a 4-draw
artefact (a resample of identical draws).

## Support row (declared before the run)

One row: P12, splitting `fold_evaluated`, qualifier `known_mechanism`. Added iff the primary
(bias leg, coverage floor, SE sanity), every `interval_calibration` verdict and the
`optimal_target_control` verdict pass as declared. No row for estimated g or for an exceptional
law. A red cell is diagnosed first; with no defect found it publishes red under `reporting`
with an owner row and the row is not added.

## What registration must state

- The bias leg reads the regret: about -0.10 SD against `Psi_d0`, about -0.01 against
  `psi~0n`. One n, so no rate is shown; quote the published mean regret and the published
  readings against `psi~0n`.
- The primary bias interval is expected to exclude zero because of the regret, and the SE ratio
  against `Psi_d0` carries the regret's spread (about 0.9% at n = 2,000).
- Known g, a correct learner, a blip with bounded density at 0.
- Estimated-g bias, SE ratio and coverage as a reading for decision E2, not a claim.
- The partially exceptional cell shows behaviour where C7 fails; no claim.
- One law per cell, ten folds, no weights, two arms, plug-in rule, `repeats=1`.

## Deviations and choices

- Pilot-driven: every gated count; running the probe. The family-wise rule requires every leg
  that can fail. The coverage floor (primary) and the coverage band (calibration) can fail at a
  coverage of 0.936, so leaving them out of the first sizing was incomplete, not a choice.
  Adding them after pilot 1 was required and could only raise the counts.
- Not pilot-driven: the estimated-g count (the floor rule, set by the cell's role; see "Design
  review changes").
- Not pilot-driven: the laws, learners, n = 2,000 and 2,500, c = 3, the ×0.80 factor, the noise
  unit, the 0.92 control ceiling, the gate thresholds.
- The implementation review said `(W1 - 0.2)_+` has 40% zero-blip mass; it is 0.600 (40% would
  be `(W1 + 0.2)_+`). The plan's blip was kept; the docs quote 0.6.
- The hinge learner exists so C3f holds on the exceptional law.

## Open questions

1. Resolved by the design review: the estimated-g cell is cut to 1,200 draws.
2. Registration chores outside this PR: `descriptions.py`, the no-verdict family list,
   clause bindings, `property_differential`.
3. `tests/unit/test_method_evidence.py::test_every_verdict_writer_is_read_by_a_property_module`
   fails until registration, as for G and H.
4. Resolved by the design review (finding 3); what the pilots show at n = 2,000:
   - **Bias.** The mean regret is 0.00142, or -0.104 estimate SDs. The 99% interval of the
     primary bias at 1,600 draws will sit near [-0.17, -0.04]. It excludes zero, and it passes
     the ±0.25 leg (pass probability 0.997 on that leg). The published primary will therefore
     show a "significant" bias, and it is the regret.
   - **Coverage.** A bias of 0.104 SD costs about 0.0012 of coverage at an SE ratio of 1
     (0.9488 against 0.95). The gap from 0.95 is mostly the SE ratio.
   - **SE ratio: the 0.971 versus 0.998 reading.** In both pilots the mean reported SE is
     0.01489, and it equals the oracle SE. Only the empirical SD differs, 0.01532 against
     0.01492: 1.5 combined pilot SDs, sampling error in the SD. Against `psi~0n` the pooled
     ratio is 0.993; against `Psi_d0` the regret's own spread (SD 0.0015) widens the error's SD
     by 0.86%, so the pooled ratio is 0.984. Both effects of the regret are of order n^{-1/2}
     relative to the SE, under C8 with a parametric outcome model. The coverages differ by 2.6
     combined SEs (0.9360 against 0.9495), about a 1% event that moves with the same SD draw;
     the probe was declared before it ran. Neither reading points to a defect.
5. Merged into 4.

## Design review changes

Applied before any run, from `X11-I-study-design-review.md` (findings 1 to 4). No law,
threshold, gate, n, seed rule or gated count changed.

1. **Readings against `psi~0n` (finding 1).** `OPTIMAL_SUMMARY` gains
   `rule_value_standardized_bias`, `rule_value_coverage` and `rule_value_se_ratio`, computed in
   every cell from `estimate - rule_value` (`rule_value_readings`): the mean over the SD, the
   share with `|error| <= CRITICAL * std_error`, and the mean SE over the SD. The derived
   controls carry the positive's `rule_value`. No verdict reads them. Reason: registration is to
   quote the gated cell's centring against `psi~0n` and the control's coverage of its own
   target, and the page may quote only numbers in the artifacts. Adding them after the run would
   change a summary the fast tier recomputes. A harness test pins them on a fixed frame, with a
   mutation that reads the truth instead. `rule_value` is already a numeric row column, so the
   property differential's extra-column perturbations reach it once the study is parametrized
   there at registration.
2. **Estimated-g report cut from 13,200 to 1,200 draws (finding 2).** `ESTIMATED_REPLICATES =
   1_200`, the study's floor of 1,000 as a multiple of 400, as for the exceptional report. The
   reason is a stated condition, not a reading: the cell has no verdict, it can never become
   gated evidence (a support row for estimated `g` needs a gated cell with its own positive and
   controls, declared before its run), and the study's floor rule is 1,200. The run falls from
   30,400 to 18,400 draws. The new seeds are a subset of the old ones, so no seed collision can
   appear. `TOTAL_SEEDS` in the design test, the reporting-count test (now
   `ESTIMATED_REPLICATES == EXCEPTIONAL_REPLICATES == 1_200`) and the X11 seed union in
   `test_learned_rule_study_harness.py` (+18,400) follow. `learned_rule_run.py`'s text does not
   change, so its ledger hash `0b444e9a...` stands and its row needs no edit.
3. **What the regret does to each verdict (finding 3).** Recorded in the comments of
   `PRIMARY_REPLICATES`, `CALIBRATION_REPLICATES`, `TARGET_REPLICATES` and the two reports, in a
   README section and "What registration must state", and in open question 4 above. The
   pilot-driven deviation is rephrased: the coverage legs were required by the family-wise rule.
4. **Stale names (finding 4).** `tests.studies.learned_rule_optimal` becomes
   `tests.studies.learned_rule_optimal_value`, and `test_learned_rule_optimal_design` becomes
   `test_learned_rule_optimal_value_design`, in the three study modules. `MAX_DISAGREEMENT`'s
   comment now reads "eight grid-point masses of the quadrature, far below the control's 0.293"
   (one grid point carries 1.25e-4). `CONFIGURATION["variance"]` now reads "of the raw fold
   curves, uncentred within each fold (JCI App B)", not "of the stored curve".
