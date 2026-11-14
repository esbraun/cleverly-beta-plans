# X35 study declaration: `known-score-att`

Declared before any run, under plan rev 2.2 section 5 (with the Rev 2 and Rev 2.1 tables).
Code: `cleverly-tmle` branch `claude/project-thread-hutgbn`, commit 5f34589 (declaration only;
no artifact, not in `registered()`, no support rows, no docs page).

## Files

| file | role |
| --- | --- |
| `tests/studies/known_score_att_law.py` | Laws S, S0, B (2 and 3 arms); quadrature truths (200 Legendre nodes); exact SDs of D_KS and D_AM; the 4x4 exact curve correlation matrix; control bias; learners; settings |
| `tests/studies/known_score_att.py` | `StudyRecord` (slug `known-score-att`, SEED 20263501, RESAMPLING_SEED 20263502, policy `reporting`, `efficiency_bounds` at SD D_KS, `calibration_efficiency_ratio=True`), primary phase |
| `tests/studies/known_score_att_properties.py` | four families, the sizes, the paired gate `paired_sd_ratio_below_boundary` |
| `tests/studies/known_score_att_pilot.py`, `known_score_att_pilot.csv` | pilot script (PILOT_SEED 20263599) and committed summary |
| `tests/unit/test_known_score_att_design.py` | 59 tests that recompute every size, probability and the red-cell reading from the pilot |
| `tests/canonical/known_score_att/{__init__.py,README.md,regenerate.py}` | scaffold; `regenerate.py` carries the declared red-cell reading |
| edits | `descriptions.py` (arms, cells), `clause-bindings.csv` (18 of 18 clauses bound), `property_differential.py` `SYNTHETIC_MODULES`, `test_method_evidence.py` `UNCOMMITTED_MODULES` |

## Laws and truths

Law S: W1 ~ U(-sqrt3, sqrt3), W2 ~ Bern(0.5), g0 = expit(-0.3 + W1 + 0.5 W2),
Y = W1 + 0.5 W2 + A tau(W) + eps, tau = 1 + 1.5 W1, eps ~ U(-sqrt3, sqrt3).
p1 = 0.489987; ATT 1.663141, ATC 0.362897; g in [0.1159, 0.8735]; Y in [-5.062, 7.562].
SD(D_AM) 3.188869 / 3.192232, SD(D_KS) 2.874545 / 2.898891 (ATT / ATC): exact ratios
0.9014 / 0.9081. Law S0 (tau = 1): SD 2.541461 / 2.566857, the forms coincide.
Law B (`known_mechanism_law.py`): two-arm ATT 0.268120, ATC 0.203926; three-arm
ATT[1] 0.244583, ATC[1] 0.258135, ATT[2] 0.051697, ATC[2] 0.013422 (Monte Carlo checked).
Control: constant mechanism 0.49 declared on Law S, exact bias -0.663141 (10.8 SD).

## Cells, seeds and sizes

Each sample stream is `stream_seed(STUDY, "property_sample", <stream>, r)`; paired cells share
draws inside a stream, and different kinds never share a stream.

| family | cells | stream | R | n | gate | pass prob. |
| --- | --- | --- | --- | --- | --- | --- |
| `interval_calibration` | KS ATT/ATC in sample, KS ATT/ATC stacked (5 folds, q_bounds (-8, 8)), AM ATT/ATC in sample; each with `shrunken_se_control`, `noise_control` | `calibration` | 4,800 | 2,000 | calibration rule, efficiency band (0.90, 1.10) on each positive | 0.985 (family, controls included) |
| `efficiency_gain` | `att`, `atc` (KS over AM, calibration draws); `att_zero_gain`, `atc_zero_gain` (Law S0) | `calibration`, `zero_gain` | 4,800 | 2,000 | 99% upper bound of the paired SD ratio < 0.98 (positives); >= 0.98 (controls) | > 0.9999 |
| `known_score_accuracy` | `s_att/atc__q_wrong`, `b2_att/atc__q_wrong`, `b3_att_1/att_2/atc_1/atc_2__q_wrong`; control `s_att__declared_constant` | `accuracy_s`, `accuracy_b2`, `accuracy_b3`, `control` | 1,400 | 2,000 | `accuracy_rule` (bias margin, coverage floor, SE sanity) | 0.995; control power about 1 |
| `root_n_and_efficiency` + `root_n_rate` | `n_500`, `n_2000`, `n_8000`; slopes `empirical_sd`, `reported_se` | `rate_n_<n>` | 1,600 | rung | shared root-n rule | 0.994 |
| primary | S, `s_known_score`, ATT and ATC | primary seed | 2,400 | 2,000 | shared primary truth rows | about 1 |

Sizes follow the study-wide allocation of `tests/studies/repeated_sizing.py` (failure 0.05 in
all): calibration passes with at least `SIZED_SHARE` = 0.9837, and each of the two property
families (accuracy, root-n) with at least `family_share(2)` = 0.9918. Calibration size: 3,200
at target (six cells, product), raised to 4,800 by the arm-pooled predictive rule at the
8,000-draw pilot. The designed chance that any of the 36 gated cells or the primary rows reads
red with the estimator correct is 0.025.

## Pilot (seed 20263599)

8,000 draws per calibration cell (extended from the planned 400: at 400 the ATT SE ratios read
about 0.975, which gives a plug-in pass probability near 0.81 under the 0.90 floor, so the
guide's extension rule applied). SE ratios: KS in sample 0.990 / 0.992, stacked 0.992 / 0.994,
AM 0.985 / 0.997 (ATT / ATC); coverage 0.946 to 0.950. Paired ratio 0.896 / 0.913, correlation
0.905 / 0.909 (exact 0.9014 / 0.9081). The 400-draw readings were KS 0.976 / 1.015, stacked
0.977 / 1.018, AM 0.975 / 1.000.
Zero gain (2,000): ratios 1.0004 / 0.9992, correlation 0.99985.
Accuracy (2,000 each): |bias/SD| <= 0.02, SE ratios 0.981 to 1.009, coverage 0.944 to 0.954.
Control (2,000): bias -0.662, bias/SD -10.85, SE ratio 0.915, coverage 0.
Rate (2,000 each): n = 500 SE ratio 0.977, coverage 0.940; n = 8,000 SE ratio 1.037, coverage
0.962; slope -0.520.

## Budget and command

About 0.2 CPU-hours of fits (calibration 0.052 s per key, zero gain 0.025 s, accuracy and rate
0.014 to 0.025 s, primary 0.024 s) plus under 0.1 CPU-hours of summaries: about 10 minutes wall
at `--jobs 4`. No container.

```
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 \
  python tests/canonical/known_score_att/regenerate.py --output <empty dir outside repo> --jobs "$(nproc --all)"
```

## Red-cell reading

Verbatim in `tests/canonical/known_score_att/regenerate.py` and applied mechanically by the
design test (`gating_findings`). Summary: a red calibration positive is a finite-sample red only
when its SE-ratio 99% interval contains 1, its coverage interval contains 0.95 and the diagnosis
finds no defect (then `reporting` plus an owner row); every other calibration red, any efficiency
gain red, any accuracy red, any rung or slope red is a defect suspect that blocks the row. A
derived control that stays in band is a red of the study. A zero-gain control that reads red or a
declared-constant control that fails to fail means a re-design, not a re-run. Nothing moves
after a verdict; at most the affected cell re-runs, after a paired-arm diagnosis on fresh seeds
points at a code defect.

## Deviations from the plan, with reasons

1. **Gain boundary 0.98, not 1 (stronger reading).** On Law S0 the KS and AM estimates
   correlate at 0.99985, so the paired interval resolves an O(1/n) gap: the pilot ATC
   zero-gain ratio was 0.9992, and with boundary 1 the control would pass about 45% of the
   time. With 0.98 the control holds and the positives pass, each with probability above
   0.9999, and a positive needs a gain of at least 2%. A design test shows that boundary 1
   leaves the control to chance. The function is `paired_sd_ratio_below_boundary`.
2. **Two zero-gain controls** (ATT and ATC), where the plan had one.
3. **Efficiency band (0.90, 1.10) gated** on each calibration positive (registry standard).
4. **Every root-n rung is a positive** (no control rung), the stronger reading.
5. **Pilot extended** from 400 to 8,000 draws per calibration cell, and to 2,000 per rate
   rung, under the guide's rule (above).
6. **Sizes at the study-wide allocation** (design review). The first draft sized each family
   to 0.95 on its own, which gave a designed red chance of 0.094 against the 0.05 study-wide
   allocation; the sizes now follow the allocation (4,800 / 1,400 / 1,600; red 0.025).
7. **Scope of the claim.** On Law B the variance gain is about 1% of Var(D), so the Law B
   cells license bias and coverage only; efficiency and calibration are claimed on Law S.
8. **No registration yet.** Support rows need a registered slug
   (`test_every_evidence_slug_is_a_registered_study`), and a registered study needs artifacts,
   so the registry entry and support rows wait for the registration commit after the run, as
   prior declarations did (9f31b55). `_support_rows.py` is unedited.

## Support rows for the registration commit

Next free T number is T55. Add `_x35_known_score_rows()` beside `_x76_adjustment_rows()` and list
it in `POINT_ROWS`:

- `T55.in_sample`: slug `known-score-att`, family P3, qualifier `known_mechanism`, options
  `{"conditional_form": "known_score"}`, estimands ATT and ATC, binary treatment and three arms,
  continuous outcome. Cells: `interval_calibration/att_known_score_in_sample__correctly_specified`,
  `interval_calibration/atc_known_score_in_sample__correctly_specified`, `efficiency_gain/att__known_score`,
  `efficiency_gain/atc__known_score`, the eight `known_score_accuracy/*__q_wrong` cells, and
  `root_n_and_efficiency/n_{500,2000,8000}`.
- `T55.stacked`: as above, `splitting=("stacked",)`, cells
  `interval_calibration/{att,atc}_known_score_stacked__correctly_specified`.
- Limit sentence (both rows): "Measured with the treatment mechanism declared by column and
  equal to the law's; a declared mechanism that is wrong biases the estimate whatever the outcome
  regression (cell s_att__declared_constant: bias -0.66, 10.8 SD). The stacked cells were
  measured with declared q_bounds; the three-arm cells were measured with a misspecified
  outcome regression only. Efficiency and interval calibration were measured on the two-arm
  continuous law only."
  Adjust the numbers to the measured ones.
