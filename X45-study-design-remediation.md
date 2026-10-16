# X45 `parametric-gformula`: remediation of the pre-queue design review

Worktree `/home/claude/cleverly-tmle`, branch `claude/project-thread-0ivfrf`. Review:
`X45-study-design-review.md`. Pilots and probes of this remediation:
`reviews/x45/design-remediation/` (the review probes moved to
`reviews/x45/design-pilot/review-probes/`, L5). No run was started. Project rule applied: the
option with the better statistical evidence wins, never the cheaper one.

## Dispositions

| finding | disposition |
| --- | --- |
| H1 gated `mc_removed` | `GATED_DIRECTIONS` removed. Every `mc_removed` cell reports (G2, G4). Predictive power with the base-ratio uncertainty counted is 0.62, 0.15, 0.03, 0.00 (G2 all, G2 none, G4 shift, G4 dose), so no cell can gate. The design test pins `MC_CATCH` and `MC_EVIDENCE` (table below). `ACCOUNTING_REPLICATES["G2"]` 6,400 to 2,400: its `n_draws_1` cells pass at 0.973 and 0.958 |
| H1 evidence for the term | G2 (both levels) and the new G5 accounting set (3 levels) catch a curve without the simulation term at 0.97 to 1.00. G4 shift (0.86) and G4 dose (0.63) are positive calibration cells at `n_draws` 1 and are declared non-evidence. The review's 0.985 for G4 shift ignored the base-ratio uncertainty |
| H2 binary covariate | New law `G5`. Share 0.256 in `nice_g5_contrast` (floor 0.076, catch 1.00). Former best was 0.050 (G2 contrast) |
| H2 tilt score | `nice_g5_odds_x2`: treatment/binary share 0.119 (floor 0.076, catch 0.9998). Former best 0.005 |
| H2 natural dose (MTP) | The review's 0.040 was a plan-level curve. The label `nice_g4_contrast` already carries 0.109 (floor 0.080, catch 0.998). No new law needed. See "term shares" below |
| M2 categorical covariate | `G5` has a three-level `S_t` (outcome effects 0, 1.5, 0.3 on codes 0, 1, 2: non-monotone). New kind `covariate/multi`: share 0.199 in `nice_g5_contrast`, 0.184 in `nice_g5_treat_all` (floor 0.076, catch 1.00). The exact-support fit recovers every G5 coefficient to 1e-6 |
| witness-only kinds | None remain. `WITNESS_ONLY` is empty |
| H3 rule-set dose | `rule_dose` plan on G4: `A_t = 0.5 + 0.5 L_t`, truth by `linear_means` with a `("rule", (b, c, column))` node (1.945625). Label `nice_g4_rule_dose` (ratio 1.024), `_check_dose_reliance` extended to the support rows of `dose_half` and `rule_dose` at nodes 1 to 3. A forward simulation checks the truth |
| M1 G1 accounting | `accounting_g1` dropped (MC share 1.1% to 1.2%, catch 0.03) |
| M3 red-cell reading | Declared in the study module and the comparator README. Expected finite-sample reds under perfect calibration 1.07 over 72 gated cells, chance of at least one 0.66. The design test recomputes both. No replicate count rose to hide it |
| M4 clause bindings | The `se ratio below band` clause no longer exists, so no row is missing. Every remaining accounting clause has a row (checked by the clause-binding tests) |
| L1 MLE probe | Docstring says the NICE book only. A second pinned probe covers the fit sets with baselines: `shared_g1` 20 of 3,000 (LTMLE only; NICE 0, IPSI 0), `paired_g1` 0 of 3,000, `shared_g2` 0 of 800, `paired_g2` 0 of 200. `shared_g1` is all diagnostic rows, so no gated cell is scored. A status mismatch of an `LTMLE`/`IPSI` arm is now a recordable `DataError`; the NICE arm still stops the run |
| L2 streams | Primary `random_state` now comes from `stream_seed(STUDY, "primary_simulation", scenario, replicate)` |
| L3 counts | Docstring counts fixed (labels are computed, not listed) |
| L4 | Left optional: the page reads each arm's bias interval from the summary |
| L5 | Probes moved to `reviews/x45/design-pilot/review-probes/` |

## New labels

All are calibration labels at n = 2,000, R = 2,400, correctly specified for the estimator's
design (exact-support fit; `G5` also by the 8-model count). Pilot: 1,200 replicates on the
`design_pilot` stream.

| label | truth | SE ratio (pilot) | relative SD of SE | sqrt(n) SD | pass chance at R = 2,400 |
| --- | --- | --- | --- | --- | --- |
| `nice_g5_treat_all` | 8.2835 | 1.0170 | 0.0245 | 2.281 | 0.96+ |
| `nice_g5_treat_none` | 3.5184 | 1.0196 | 0.0228 | 3.175 | 0.96+ |
| `nice_g5_odds_x2` | 7.1457 | 1.0126 | 0.0177 | 2.509 | 0.96+ |
| `nice_g5_contrast` | 4.7651 | 1.0087 | 0.0220 | 3.873 | 0.96+ |
| `nice_g4_rule_dose` | 1.9456 | 1.0242 | 0.0192 | 2.491 | 0.96+ |

`n_draws` 1 cells for G5 (1,200 draws): treat_all 0.980, treat_none 1.015, odds_x2 0.978. MC share
0.239, 0.185, 0.382.

## Term shares (SE share of a kind in a calibration label, 40 draws, contrasts included)

| kind | best label | share | floor of that label | catch if dropped |
| --- | --- | --- | --- | --- |
| covariate/binary | `nice_g5_contrast` | 0.256 | 0.076 | 1.000 |
| covariate/multi | `nice_g5_contrast` | 0.199 | 0.076 | 1.000 |
| covariate/normal | `nice_g2_contrast` | 0.491 | 0.067 | 1.000 |
| treatment/binary (tilt) | `nice_g5_odds_x2` | 0.119 | 0.076 | 0.9998 |
| treatment/normal (MTP draw) | `nice_g4_contrast` | 0.109 | 0.080 | 0.998 |
| outcome | `nice_g1_contrast` | 0.798 | 0.080 | 1.000 |
| hazard | `nice_g3_death_h4` | 0.937 | 0.074 | 1.000 |
| plug-in | `nice_g4_shift` | 0.451 | 0.076 | 1.000 |

The floor is computed in the design test, not typed: the smallest share `s` for which the
SE-ratio leg of the calibration rule fails with chance 0.95 when the curve is scaled by `1 - s`,
at the label's R, with the sampling SD of the pilot's base ratio integrated (21-point
quadrature). It lies between 0.067 and 0.080 (the review's 0.061 treated the base as known). The
old 0.03 floor is caught at 0.39.

## Sizing

Calibration R stays 2,400 for all five laws. With the larger label set the pooled empirical-Bayes
spread leaves R = 2,000 passing at 0.905 to 0.935 and R = 2,400 at 0.958 or better, so the design
test now requires 0.95 at the declared R (the brief's floor is 0.90). `ACCOUNTING_REPLICATES` =
2,400 for G2, G4, G5 (pass 0.958 to 0.975).

## Expected finite-sample reds (perfect calibration)

72 gated cells: 21 calibration labels, 7 `n_draws_1` cells, 3 gated ICE labels, 20 ladder/rate
cells and 21 primary rows (the last two at 0.99 each, an overstatement). Expected reds 1.07;
P(at least one) 0.66. A red calibration row is finite-sample only if its 99% SE-ratio interval
contains 1, coverage is consistent with 0.95 and diagnosis finds no defect.

## Budget

Four workers, best 50-replicate chunks. 3.88 hours wall (15.5 CPU-hours), against 6.0 before.
The drop is mostly three changes: G2 accounting 6,400 to 2,400 (-1.4 h at 1.23 s), G1 accounting
removed (-0.4 h), and the primary phase re-measured at 1.71 s per replicate of the five scenarios
(60 replicates of `draw_and_fit`; the old figure was 3.9 s). With the old primary figure the
total would be 4.5 h. Added: G5 calibration (0.076 s x 2,400), G5 `n_draws` 1 set (0.07 s x
2,400, no `m'` fit because its `mc_removed` cell would carry no verdict, 2.2 s per replicate),
G4 slower by the rule-set plan (accounting 1.316 s, ladder +20%).

## Verification

- `tests/unit/test_parametric_gformula_design.py`: 56 passed (about 170 s at `-n 2`).
- `tests/unit/test_parametric_gformula.py`: 105 passed.
- ruff format and check over the tree: clean. mypy: no error in the four touched modules (the
  remaining errors are in unrelated study modules).
- Selection `-k "study or property or clause or provenance or method_evidence or runner"` at
  `-n 2`: 6,808 passed, 393 skipped, 1 failed (53 min). The one failure is
  `test_method_evidence.py::TestDeclaredRules::test_every_verdict_writer_is_read_by_a_property_module`,
  which flags the uncommitted `parametric_gformula_properties`. `UNCOMMITTED_MODULES` untouched.
- Commit `8be4ed2`, pushed to `origin/claude/project-thread-0ivfrf`.
