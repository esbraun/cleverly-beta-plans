# Design review: `mediation-static` (row X5), declared at 8d49f7a

**Verdict: redesign, then queue.** The redesign is narrow: the learners for h and r, the scale of
the ratio rows, and a new pilot. Two blockers would make the run red for reasons that have nothing
to do with the robustness claims, and one of them changes the declared estimator. The sizing code
implements plan 5.1 faithfully, apart from one gap in the extended-share wiring. The laws, truths
and efficient SDs check out independently.

Counts: 2 blockers, 5 should-fix, 4 nits.

Probe scripts are in this directory: `indep.py`, `vspline.py`, `sizing_check.py`, `n500*.py` and
`n2000*.py`. Every probe was single-process and small.

## Gated cells

Pass probabilities are computed by `sizing_check.py` unless marked "pilot". Control power is
P(discriminated) at R = 2,000 (or the harness's equivalent for the controls). "Smallest size" is
the fewest rows in a fold or arm that a fit sees.

| cell / family | rows | pass probability | control power | smallest size |
| --- | --- | --- | --- | --- |
| interval_calibration, R = 4,000 | 27 | per row 0.9990 and family 0.972 at SE ratio 1, c = 0.572 (A.4 reproduced). **As built: about 0** (B1, B2). Per row at SE ratio 0.97 / 0.98 / 1.02 / 1.03: 0.78 / 0.95 / 0.95 / 0.78. Coverage rule at 0.94: 0.992 | shrunken-SE (×0.70) and noise (+1 eff SD, ratio about 0.71): about 1 each | 200 validation rows a fold; A = a* arm of about 850 training rows |
| mediation_robustness, consistent | 105 | pilot-dependent. On the plan's R_p = 400 means through the shipped `family_pass`: 0.9886 at R = 2,000, s = 0.003, and 0.921 at s = 0.005. The same means read at R_p = 1,000 enter the fixed path: 3 drivers (S h2 iie, S0 g1 nie, S q3 iie), R = 3,600 at s = 0.003; at 0.005, R = 4,000 with S h2 iie read | n/a | as calibration |
| mediation_robustness, must fail | 12 | each ≥ 0.99984 at the plan's prediction and at the bound an R_p = 1,000 pilot would give; family 1.0000 | the lowest is S h2+b3 iie, 0.99984 at bound 0.388; every other is 1.00000 | Lemma-1 arm: the A = a', Z = z group, about 300 training rows |
| root_n_and_efficiency, n = 2000 and 8000 (positive) | 6 | **at risk as built** (B2): SE / own SD on S iie reads about 1.13 against the sanity band (0.80, 1.20). After the fix: about 1 | n/a | n = 2000 as above |
| root_n_and_efficiency, n = 500 (control) | 3 | about 1 (resolves on either side) | n/a | 50 validation, 450 training rows; h and r have 40 to 42 parameters |
| root_n_rate (reported_se slope) | 3 | **about 0 as built** (B2): implied slopes −0.80 / −0.88 / −0.64 (ide / iie / ite) against −0.5 ± 0.125 | n/a | the ladder |
| root_n_rate (empirical_sd slope) | 3 | high (empirical SD/eff at n = 500 is 1.0 / 0.77 / 1.1 on 60 draws) | n/a | the ladder |
| type_i_error, R = 1,000 | 2 | 0.9997 at size 0.05, 0.978 at 0.06, 0.755 at 0.07; unpiloted | n/a (power is the guard) | as calibration |
| power, R = 1,000 | 4 | about 1 (exact-law power 0.999 to 1.000, reproduced) | n/a | as calibration |
| targeting_necessity | 4 pairs | targeted arm: that of the b3 consistent rows; untargeted plug-in bias 2.6 to 5.8 eff SD, displacement about 1 | about 1 | as calibration |

Family false-red probability by design, after B1 and B2 are fixed: about 1 − 0.972 × 0.989 × 0.9994
≈ 0.04 on the plan's pilot means. It is at most about 0.08 when the consistent family sits at its
0.95 floor. **As built it is about 1.**

## Independent recomputations (check 1)

- **Truths.** A Monte Carlo of θ(a', a*) uses 3,000,000 draws per block, drawn from the closed
  forms by a separate route (`indep.py`). It agrees with the quadrature within 2 MC SE (about 1e-4)
  on S, S0, null-iie and null-ide. Example on S: 0.76677, 0.65657 and 0.50132, against declared
  0.76679, 0.65659 and 0.50148.
- **Efficient SDs.** My own EIF on the grid uses plan 2.2's formula, closed-form g, q, h, r and b,
  and exact group means for u and v; it does not use the engine. It gives S (0.03030, 0.01867,
  0.02332) and S0 (0.02449, 0.01294, 0.02271), equal to 5.2 to five decimals. The P D of each block
  equals the truth to 1e-6.
- **Positivity.** True g lies in [0.17, 0.83], and g1 in [0.083, 0.973] against the bound 0.0147
  (the design test checks this). The perturbations keep q, r and b inside (0, 1) by construction.
- **Pseudo-regressions.** Additive per-arm splines misspecify v by an RMS of 1e-3 to 8e-3, and u by
  1e-3 to 4e-3, on the S and S0 grids (`vspline.py`). Against a per-row EIF SD of 0.6 to 1.4, the
  first-order (v1 − v)(g − ĝ) term is negligible. The implementer's v-by-least-squares decision is
  sound on this evidence.

## Blockers

### B1. The three ratio rows mix scales, so they fail calibration whatever the estimator does

`mediation_static_properties._row` writes `estimate = psi`, which is on the ratio scale. It also
writes `std_error = plugin_std_error`, which for a `scale="ratio"` estimate is on the **log**
scale.

Probe: one S fit gives psi 1.2023 and SE 0.05457. The ratio-scale delta-method SE is 0.06559,
which is 1.2023 × 0.05457.

`EFFICIENCY_BOUNDS["S_*_rr"]` holds the ratio-scale delta-method curve
(`test_mediation_static_design.py:121-125`). So the SE-ratio statistic, mean(SE) / SD(estimate),
reads about 1/ψ, which is 0.76 for ide_rr (ψ = 1.309), 0.86 for iie_rr (1.168) and 0.65 for ite_rr
(1.529). All three positives are red with probability about 1. Both controls also "fail" partly
for this reason, so they pass for the wrong reason.

The pilot's `_calibration_row` has the same mix, so its ratio-row `c` and coverage are wrong too.
The sibling `adaptive_iptw_properties.py:199-201` writes `estimate.inference_value` and
`log(truth)`.

**Fix.** For a key in `law.RATIOS`, write `estimate = log_psi` and `truth = log(ratio)`. Declare
the three bounds on the log scale: the curve over ψ, giving 2.991 / 1.309 and so on. Make the same
change in `_calibration_row`. Add a design-test assertion that a ratio row's SE and estimate share
a scale.

- Declaration: changes (row construction and three constants).
- Pilot: not invalidated. The raw JSONL keeps psi and the SE, so the summary can recompute
  log(psi).

### B2. The study's spline h and r inflate the reported SE about 10 to 20% at n = 2000, and 2 to 3× at n = 500

The truth-cell learners for h and r are `SplineLogistic`: 5 quantile knots, every term interacted
with M1, about 40 parameters, and C = 1e4, which is effectively unpenalized. Their cross-fitted
density-ratio weights are noisy. The IC-based variance picks up E[(Ĥ − H)²], but the estimator
does not, because b is a correct parametric GLM. Measured mean SE over efficient SD, with ± MC SE:

| law, arm (n = 2000) | direct | indirect | total |
| --- | --- | --- | --- |
| S, study learners (R = 30, and R = 80 on fresh draws) | 1.153 ± 0.039 (1.151) | 1.213 ± 0.068 (1.205) | 1.066 ± 0.005 (1.070) |
| S, oracle h | 1.003 | 0.931 | 1.066 |
| S, oracle r | 1.091 | 1.164 | 1.015 |
| S, h and r at C = 1 | 0.972 | 0.917 | 1.016 |
| S0, study learners | 1.098 ± 0.012 | 1.225 ± 0.027 | 1.009 |
| S0, oracle h | 0.998 | 1.005 | 1.009 |

On the 80 S draws the empirical SD over efficient SD is 0.974 / 1.063 / 0.948. The SE ratio (mean
SE over empirical SD) is 1.18 / 1.13 / 1.13, and coverage is 0.94 / 0.94 / 0.96. The SE is about
15 to 20% above efficient while the spread is near efficient. So the S and S0 direct and indirect
calibration rows, and very likely the Sv and S_cont rows and the θ(1,0) blocks, have a true SE
ratio near 1.10 to 1.2. Their per-row pass at R = 4,000 is below 0.05, so the calibration family
is red with probability about 1.

At n = 500 (60 draws) mean SE over efficient SD is 2.40 / 3.04 / 1.52, with maxima 10 and 16,
while the empirical SD is 1.0 / 0.77 / 1.1. The `root_n_rate` reported-SE slopes would then be
about −0.8 to −0.9 against −0.5 ± 0.125 (red). The n = 2000 rung's SE-ratio sanity band (0.8, 1.2)
is borderline for iie.

This is a design defect, not a finite-sample red. The 99% interval of the SE ratio would exclude
1, and the guide reads that as a defect suspect, so the run would have to be repeated. Neither the
plan's own-SD pilots (nuisances at their limits) nor the smoke could see it. The engine pilot now
running will show it in `mediation_static_pilot_calibration.csv`, but `classify` never reads
`se_ratio` (S2).

**Fix.** Regularize the h and r learners under a rule fixed in advance, for example a fixed C
selected on a held-out smoke law, `LogisticRegressionCV`, or fewer knots; plan 5.3 fixes only
"additive cubic-spline logistic with M1 interactions". C = 1 removes the inflation on both laws,
but on S iie it may undershoot (0.917 ± 0.022), so choose by the pilot's SE ratio, not by eye.
Before re-piloting, run a truth-cell check with at least 200 draws per law at n = 500, 2000 and
8000.

- Declaration: changes (the study's h and r learners, and every cell that uses them).
- Pilot: **this invalidates the running pilot for the declaration.** Its robustness rows (own SD,
  bias, differences, refused shares) describe the current learners, so `CONSISTENT_REPLICATES`,
  `PILOT_READINGS` and `PILOT_DEMOTED` cannot be set from it. Its truth-cell calibration table is
  still useful as the confirming diagnosis.

## Should-fix

- **S1. `classify` never passes `extended_share`.** Plan 5.1 says that step 3 and the final R use
  the share after the extended pilots, each read alone over its 4,000 fits. `classify` calls
  `size_family(..., extended_means=means)` without `extended_share`, so `later = share`, and
  extended-pilot refusals are ignored. `summarize_extended` already counts `refused`.
  - Fix: `extended_share = share_of({**refused, **extended refusals})`.
  - Declaration: no. Pilot: not invalidated.
- **S2. Nothing reads the pilot's SE ratio or coverage before declaration.** The pilot writes
  `se_ratio`, its bootstrap SD and `coverage` per calibration row, but `classify` uses only `c`.
  The guide asks to read calibration cells at the declared size before queuing. At R_p = 1,000 the
  SE ratio's predictive SD is 0.024, well inside the 0.07 band, so the guide's arm-pooled
  predictive rule applies. B2 shows that the miss is real.
  - Fix: in `classify`, flag any calibration row whose pilot 99% SE-ratio interval excludes 1, or
    whose predictive pass at the declared R is below 0.90. Diagnose such a row before declaration;
    the R rule of 5.1 stays as declared. Assert this in `test_the_declared_counts_are_the_pilot_s`.
  - Declaration: adds a pre-declaration check. Pilot: not invalidated.
- **S3. The q3 cell's study refusal share exceeds what the pilot measures for it.** In
  `_replication` a Lemma-1 arm whose tilts are unsolved raises `DataError`, which removes the q3
  consistent rows for that replicate as well. In the pilot the two are recorded separately
  (`_lemma1` catches its own error), so the q3 cell's measured share excludes the L1u failures. The
  study's share for the q3 cell is the union, up to twice s.
  - Fix: either record an L1u failure as a failed L1u row without dropping q3's rows, or count the
    union for q3 in `classify`. The same applies to the b3 plug-in arm.
  - Declaration: no (code only). Pilot: not invalidated (the raw lines hold both).
- **S4. A must-fail control can pass in the wrong direction.** `bias_discriminated` and
  `must_fail_holds` read |bias| only, so a control whose sign is opposite to its limit (an engine
  sign or mask defect) passes. The controls are meant to fail in their direction.
  - Fix: in `must_fail_holds`, require sign(pilot mean) = sign(limit), and add the same check when
    reading the run, so that a wrong-sign control is diagnosed rather than counted.
  - Declaration: adds a rule. Pilot: not invalidated.
- **S5. The red-cell reading is incomplete.** The module docstring and plan 5.6 cover calibration,
  robustness, must-fail and reading cells. They leave out:
  - the guide's finite-sample-red criterion for calibration (the 99% SE-ratio interval contains 1,
    coverage is consistent with 0.95, and no defect is found, which leads to `reporting` with an
    owner row);
  - what a red `root_n_rate`, `root_n_and_efficiency`, `type_i_error`, `power` or
    `targeting_necessity` row means.

  The guide wants this declared before the run.
  - Fix: add these to the docstring and plan 5.6.
  - Declaration: yes (text only). Pilot: not invalidated.

## Nits

- **N1. Driver tie-break uses lexicographic order, not declaration order.** It sorts by `r.key`,
  where the plan says "law, cell and effect-row order". Exact float ties are improbable, but the
  key could be `(LAWS order, CELLS[name].index(cell), effects.index(effect))`.
- **N2. The pilot's `c` is the maximum over 27 noisy estimates.** At R_p = 1,000 one row's ĉ has SD
  about 0.047. With a true c near 0.51, P(ĉ > 0.572) is about 0.10 per row, so the maximum very
  likely exceeds 0.572. That moves calibration to R = 4,400 (+1,600 fits) on noise alone, and
  `test_the_declared_counts_are_the_pilot_s` will then demand it. This is conservative and allowed
  by 5.1; a pooled or upper-bound c would be more defensible.
- **N3. The b3 necessity arm stays gated if the b3 cell becomes a reading.** If b3's ide or iie row
  lands in `PILOT_READINGS`, its `targeting_necessity` targeted arm remains a gated positive on the
  same rows. Make the necessity label follow the row's role.
- **N4. `STREAMS["controls"]` is declared and never drawn from.** The progress note documents
  this. Drop it, or name it in the docstring as reserved, so that a reader does not look for its
  draws.

## Rules and fixed path (check of code against plan 5.1)

These match the plan:

- the thresholds: FLAG 0.123, must-fail 0.377 with 1.645/√R_p, margin 0.25, z 2.5758;
- s = max(0.003, the per-pilot shares, each read alone), with the 0.005 limit, and refusals above
  that limit reported;
- R_max 4,000, steps of 400 from a floor of 2,000;
- the failure leg ⌈sR⌉ · 3.5 / R, and the allowance Binomial(R, s) ≤ ⌊0.01R⌋ per consistent cell
  (35 cells);
- the predictive integral beyond 3 MC SE;
- the b_u rule;
- the drivers ranked by P(equivalent) at R_max and s = 0.005, added until the rest passes;
- the extended pilot on `x5s-extpilot` at 4,000 draws, re-reading only the drivers;
- readings in driver order, followed by the smallest R.

The departures are S1 (the extended share) and N1 (the tie-break).

The pilot measures what the rules need: own SD; the bias and its 99% interval; the paired
truth-cell difference on shared draws and folds, which is a sound decision; refused shares
(subject to S3); and c (subject to B1).

The other implementer decisions are sound on merit, and none needs a change:

- exact IRLS GLMs, which make h1 = g and so let the rank cutoff drop those columns exactly;
- `target_static(targeted=False)` for the plug-in;
- the L1u and necessity arms taking their parent's R (this only adds power);
- a primary phase of S and S0 at R = 1,200 (at or above the guide's 1,000);
- medoutcon declared pending;
- the controls stream drawing nothing (see N4).

On the plan's own means, the static family reaches the fixed path once they are read at R_p =
1,000, because more rows pass 3 MC SE and are read predictively. The plan's "2,000 at s = 0.003"
rests on reading them at R_p = 400. Budget for the extended pilots (about 3 cells × 4,000 fits).
This is a forecast, not a finding.

## Remediation (2026-11-29, commit eab8eed)

| item | resolution | where |
| --- | --- | --- |
| B1 ratio scale | adopted. A ratio row is `log psi` against `log truth`, with the log-scale SE, as `adaptive_iptw_properties` does. The pilot's calibration summary reads it the same way. Log-scale bounds are `sqrt(E[(D_i/θ_i − D_j/θ_j)^2])`: S ide_rr 2.284617, iie_rr 1.299923, ite_rr 1.807720, recomputed in the design test | `mediation_static_properties.calibration_row`, `mediation_static.EFFICIENCY_BOUNDS`, `mediation_static_pilot.summarize`; test `test_a_ratio_calibration_row_reads_its_log_on_the_scale_of_its_se` |
| B2 h/r learners | adopted: a fixed ridge penalty, `SPLINE_C = 1`, chosen before any pilot. The learner is still additive cubic splines with M1 interactions. Selection on S, 60 draws, arms C = 10^4 / 1 / 0.3 / 5-fold CV over logspace(−2, 2, 9). At n = 500, SE/eff was 1.90/2.32/1.40, then 0.97/0.91/1.06, then 0.86/0.74/1.01, then 0.88/0.78/1.02. CV matched C = 1 within MC error at 7× its cost (it picks C ≈ 0.3); C = 0.3 undershoots iie. Truth-cell check through the study pipeline: S and S0 at 400 draws, S_cont at 200, n = 500/2000/8000. Every SE ratio is within 2.1 MC SE of 1 (range 0.94-1.08, MC SE 0.035 or 0.05), with no refusals and coverage 0.90-0.96. SD slopes: S −0.52/−0.50/−0.53, S0 −0.55/−0.54/−0.54, S_cont −0.49/−0.48/−0.49. Population limits are unchanged: the penalty is on the summed log-loss and vanishes relative to n, so the learner's limit is the same, and the grid limits use the truth for h and r. The design test passes (86 tests) | `_mediation_static_law.SPLINE_C`; scratch `b2/secheck2.py` |
| S1 extended share | adopted. `extended_share` is `share_of({**refused, **extended refused})` | `mediation_static_pilot.classify` |
| S2 calibration check | adopted, with two changes from the review's wording. (1) The per-row interval and coverage tests are family-wise 99% (Bonferroni over 27 rows, z = 3.56); at 99% per row a clean pilot is refused about 24% of the time. (2) The predictive pass at the declared R is read on the law-pooled SE ratio: within a law the rows are taken as fully correlated, and the laws as independent. On one row it is not usable: at bootstrap SD 0.024, a row with a true ratio of exactly 1 predicts 0.856 at R = 4,000, against 0.979 pooled. `ready()` refuses declaration on any flag, on refusals above 0.005, or on owed extended pilots; `test_the_declared_counts_are_the_pilot_s` calls it. A flagged consistent row does not refuse, because the family rule sizes or reads it | `mediation_static_sizing.calibration_flags`, `mediation_static_pilot.ready` |
| S3 union refusal | adopted, union branch. The pilot's `refused_union` counts a draw as refused for q3 when q3 or q3+L1u fails, and for b3 when b3 or its plug-in fails. `classify` sizes from it | `mediation_static_pilot.summarize` / `classify` |
| S4 wrong-sign control | adopted. `must_fail_holds` requires sign(mean) = sign(limit), and the run's verdict (`signed_robustness_verdicts`) requires the bias interval beyond the margin on the limit's side | `mediation_static_sizing`, `mediation_static_properties.PROPERTY_RULES` |
| S5 red-cell reading | adopted. The module docstring now gives the diagnose-then-route table, the finite-sample-red criterion for calibration (`reporting` with an owner row), and the reading of red rate, efficiency, type-I, power and necessity rows | `mediation_static` docstring; plan 5.6 to follow on the next plan revision |
| N1 tie-break | adopted. Ties break by declaration rank (law, cell, effect) | `size_family(rank=)`, `pilot._rank` |
| N2 noisy max c | adopted. `pooled_c`: the mean of the rows' c, at least C_PLAN = 0.572. A dispersed row is caught by S2 | `mediation_static_sizing.pooled_c` |
| N3 necessity role | adopted. `necessity_effects` drops an effect whose b3 row is in PILOT_READINGS | `mediation_static.necessity_effects` |
| N4 controls stream | adopted. The stream was dropped, and the docstring says why `x5s-controls` is not drawn | `mediation_static.STREAMS` |

Notes for the next review:

- **S iie runs below the 5.2 efficient SD.** SE/eff is 0.92, 0.92 and 0.94 at n = 500, 2000 and 8000, with SD/eff 0.91-0.98. The spline h/r class may not contain the true h and r, so the estimator's variance is not the EIF's. The family has no efficiency band, the sanity band is (0.8, 1.2), and the SE ratio is about 1.
- **The check cannot settle calibration at R = 4,000.** Per row, calibration passes only for a true SE ratio within about ±0.02 of 1. The 400-draw check cannot resolve that: at n = 8000, S and S0 read 1.03-1.08. The pilot's S2 gate (bootstrap SD 0.024, pooled 0.012) is what decides.
- **Pilot cost at the new learners.** S takes 15.1 s per draw (34 fits) and S0 4.1 s (20 fits); the Sv and S_cont truth cells take 0.6 and 0.5 s. That totals about 20,300 CPU-s, or 5.6 CPU-h for 56,000 fits (7.6 before).
