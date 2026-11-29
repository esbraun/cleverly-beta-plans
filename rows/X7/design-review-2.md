# X7 studies S1 and S2: design review 2

Counts: 0 blockers, 0 should-fix, 7 nits. One open decision is settled: the design-II witness
on `ey1` becomes reported-only. That change is mechanical and needs no re-review.

**Verdict: run pilots.** Apply the decision before the pilots start: flip
`OWN_WEIGHTS_GATED["ey1"]` and update its test. The nits can land with it, and none of them needs
a re-review.

Reviewed: cleverly-tmle `claude/project-thread-w0dhq8` at e6a927a9. The remediation is in
f67cab91 and e6a927a9, on top of d466e2af and d52af06d. I also read:

- design review 1 and its Remediation table;
- the updated `studies-design.md`;
- the uncommitted plan Section 5 subsection, "Deviations at the declaration (design review 1)";
- `guide/studies.md`, and the `guide/process.md` sections it points to.

This review is narrow. It checks each fix and what the fixes touched, and does not re-review
unchanged work.

Checks I ran. None is a pilot, and none drew from a declared stream:

- `pytest` on both design tests, `test_study_provenance` and `test_canonical_runner_parity`:
  609 passed, 14 skipped (the skips are the pilot checks and the unrun txshift runner).
- A 2-replicate smoke of the gated S1 runner (`tests.canonical.two_phase_tmle.regenerate
  --replicates 2`), with all five thread variables set to 1.
- An independent S2 quadrature script that imports nothing from `tests/`. It uses
  `scipy.integrate.quad` per band of M for gamma, the truths and q0(1 | m), and 400-node
  Gauss-Legendre per band for the moments.
- An S2 Monte Carlo check of the approximate arm SD: 600 design-II samples at n1 = 2,000, seeds
  73,100,000 to 73,100,599, three arms each. It took 56 s of wall time on 4 cores.
- The S1 tilt probe: 20 case-cohort draws at n = 4,000 (seeds 9101 to 9120). I fitted the
  augmented-declared arm and, because it is cheap and had the most bound hits in review 1, the
  augmented-booster arm. I also ran 10 draws at n = 1,000 (seeds 9201 to 9210). I wrapped
  `two_phase.sampling_tilt` to read pi* row by row.

Everything under `/tmp/claude-0/x7design2/` is removed with the worktree.

## Gated cells (what changed since review 1)

R = 3,600, and the primaries run 1,200 draws per cell. A calibrated cell passes with probability
`cell_pass(1, 3600, C_FIT)` = 0.9971. That gives a family product of 0.977 for S1 (8 cells) and
0.966 for S2 (12 cells).

| cell | pass at target | control power at R = 3,600 | note |
| --- | --- | --- | --- |
| S1, 8 positives | 0.997 each, 0.977 family | n/a | unchanged |
| S1 controls (shrunken, noise, parametric inflated SE, complete case) | n/a | about 1 | unchanged |
| S2, 12 positives (new law) | 0.997 each, 0.966 family | n/a | the MC check gives a design-II SE ratio of 1.015 to 1.034 at 600 draws (MC SD about 0.031) |
| S2 `iid_rows` ey1, J = 1 / 3 (1.559, 1.730) | n/a | about 1 | |
| S2 `iid_rows` ey0, J = 1 / 3 (1.135, 1.144) | n/a | 0.976 / 0.995 | weaker than under the old law (1.186, 1.188); see N7 |
| S2 `own_weights_iid` ey1 (1.126) | n/a | 0.919 | **becomes reported** (decision below) |
| S2 unweighted x 8 | n/a | 1 (18 SD or more) | |
| S2 `design_i_weights` x 4 | n/a | about 1 (1.47 to 1.56 SD, measured 1.42 to 1.56) | S-1 fixed |

Chance of at least one false red, or of a control that does not fail, assuming every cell is
calibrated:

- S2 as declared: about 14%, which is 1 − 0.966 × 0.976 × 0.995 × 0.919.
- S2 with the witness reported: about 6%.
- S1: unchanged, about 3%.

## Fix-by-fix

| finding | resolved? | evidence |
| --- | --- | --- |
| B-1 | yes | The smoke starts, fits 2 draws × 2 families × 4 arms, writes the artifacts and the harness, and then refuses at the performance gates, as any gated record does at 2 replicates. Its manifest's `comparator` block is `status: pending` and carries `declared_sources_sha256` for `txshift/Dockerfile`, `txshift/run_txshift.R` and `study_harness.R`. `reference_sha256` is `{}`. This matches the shape of the committed `mtp_pricing_censored/manifest.json`. No test gates the declared digests while the comparator is pending (`manifest.py:336-338`, `test_canonical_runner_parity.py:313`), so S3 can adapt the placeholder freely. |
| B-1 placeholder honesty | yes (nit N2) | See "B-1 placeholder" below. |
| S-1 | yes | The law and every constant are re-derived below, and all match to the printed digits. All four design-II targets are gated, at 1.47 to 1.56 of the arm's SD. The Monte Carlo agrees. |
| S-2 | yes | `confirmation_z(16)` = 3.42 and `confirmation_z(24)` = 3.53, as declared. The pilots default to `--last 1999`, and `se_ratio_first` is reported only. `bias_departures` confirms a cell only when \|b\| − z_B/√2000 > 0.128. Every exit is declared, and none raises R. |
| S-3 | yes | There are six rows (`support_rows()`, `two_phase_tmle.py:274-310`), each pinning `{"sampling": route class, "phase_one": Pipeline}` with route-specific limits. The test covers every route plus the two mismatching-learner negatives, and it passes. |
| S-4 | yes (nit N3) | The harness columns are present. In the smoke, `bound_share` is 0, `tilt_steps` runs 4 to 23, and `tilt_score` is at most 2.6e-7. Both pilots catch a failed arm per arm. The failure-rate test exists, as does the monkeypatched capture test. |
| N1 to N6 | yes | N6 has a process problem; see nit N5. |

## S2 constants, re-derived independently

My script and the module agree to every printed digit:

| constant | mine | declared |
| --- | --- | --- |
| gamma | -3.7774692177 | -3.7774692177 |
| ey1, ey0, ate, rr | 0.1350138744, 0.0518183493, 0.0831955251, 2.6055224871 | same |
| q0(1 \| m) | 0.0165408964, 0.0629902844, 0.2293917397 | same |
| q̄(m) | 5.9456, 1.4875, 0.3359 | 5.946, 1.488, 0.336 |
| set SD, design I J = 1 (ey1, ey0, ate, log rr) | 0.135096, 0.138036, 0.258791, 3.512528 | same |
| set SD, design I J = 3 | 0.093477, 0.108838, 0.191407, 2.680575 | same |
| set SD, design II J = 2 | 0.187230, 0.122064, 0.209664, 2.571961 | same |
| i.i.d.-row ratio, J = 1 | 1.5590, 1.1351, 1.0556, 1.0022 | same |
| i.i.d.-row ratio, J = 3 | 1.7297, 1.1442, 1.0673, 1.0025 | same |
| design-II witness ratio | **1.1264**, 1.0597, 1.0368, 1.0046 | same |
| unweighted bias, J = 1 | 0.444175, 0.307972, 0.136203, -0.481527 | same |
| unweighted bias, J = 3 | 0.179412, 0.098789, 0.080623, -0.221560 | same |
| design-I-weights bias | +0.003463, -0.003436, +0.006899, +0.093931 | same |
| design-I-weights bias, ey1, by review 1's closed form | +0.00346332 | (agrees) |
| design-I-weights SD (approximate) | 0.104384, 0.104257, 0.197871, 2.794055 | same |
| standardized design-II bias | 1.484, -1.474, 1.559, 1.503 | 1.48, -1.47, 1.56, 1.50 |

The design-I-weighted density p·f integrates to 1.000000000000, and f0(m) = 0.151, 0.605, 2.679.

**Does the witness formula describe what the library reports?** On the 600 Monte Carlo samples,
the witness's mean SE over the primary's is 0.21127 / 0.18733 = **1.128** for ey1. The other
targets give 1.060, 1.037 and 1.005. These match the exact 1.1264, 1.0597, 1.0368 and 1.0046,
so the library's i.i.d.-row SE at `w_own` is what the formula assumes.

## The approximate design-II arm SD (scope 4): acceptable

The approximation uses the misweighted law's own P_f(A | W). It leaves out the first-order term
that the logistic treatment model's misfit adds, through the Q-estimation term. The point limit
stays exact, because Q stays correct.

On 600 samples (the MC SE of an SD is about 2.9%):

| target | approximate SD | measured SD | ratio | measured standardized bias |
| --- | --- | --- | --- | --- |
| ey1 | 0.10438 | 0.10072 | 0.965 | 1.53 |
| ey0 | 0.10426 | 0.10342 | 0.992 | -1.42 |
| ate | 0.19787 | 0.19300 | 0.975 | 1.56 |
| log rr | 2.79406 | 2.74224 | 0.981 | 1.49 |

- **Agreement.** The approximation is within about 1 MC SE on every target, and on the
  conservative side: the true SD is a little smaller, so the true standardized bias is a little
  larger.
- **Means.** The arm's means match the exact limits within 1.6 MC SEs. For example, ey1 is
  0.138449 against 0.138477.
- **Margin.** The gate needs 0.31, and the pilot floor is 0.45. The approximation would have to
  be off by a factor of about 4.7 before the rule moved.
- **Coverage by the pilot.** The pilot re-reads the gate at its measured SD anyway
  (`test_the_design_ii_controls_meet_the_pilot_rule`).

Keeping it labelled approximate is right, and nothing else is needed.

## Decision: the design-II witness on ey1 becomes reported-only

**Choice:** make `own_weights_iid` ey1 a reported diagnostic, like ey0, ate and rr, with its
exact ratio 1.126 stated in the reading. Do not gate it at 3,600. Gating it at 6,000 is possible,
but it is not worth what it adds. Make the change before the pilot runs, so that no pilot reading
informs it.

**Why gating at 3,600 is fragile.** The witness's estimate is the primary's estimate, so its SE
ratio is a fixed multiple of the primary's:

- The library reports about 1.126 times the primary's SE on every sample (1.128 measured).
- So the witness's reading is 1.126 times the positive's own ratio estimate.
- The witness "fails" exactly when the positive's ratio estimate lands above about 0.985.

That gives the control very little room:

- **Slack.** Power 0.90 at 3,600 needs a true ratio of 1.1247. The witness has 1.1264, which is
  0.0017 of slack, about one eighth of one σ_R.
- **The spread constant.** Power falls to 0.90 at a spread constant of c = 1.10, and to 0.83 at
  c = 1.20.
- **The primary's position in its band.** Power falls to 0.74 if the primary's true ratio is 0.99
  and to 0.44 at 0.98. Both values pass the primary's own band easily.
- **No re-read.** No pilot check re-reads this power at the measured c.

**Why that matters.** The declared reading treats "a control that does not fail" as a design
defect. So the witness carries a designed chance of at least 8% of forcing a redeclaration and
rerun. That is more than double S2's whole false-red budget, which drops from about 14% to about
6% without it. Once the run is declared, the only ways out are buying replications or
relabelling the cell, and `guide/studies.md`, "Red cells", calls both gaming ("Never game: ...
buying replications, ... dropping or relabelling cells").

**Why reporting loses no evidence.** The witness detects one defect: a set variance that drops
the within-set covariances. The gated design-II ey1 positive already detects that defect, with
the same power. Its SE ratio would sit at 1.126 and its interval would clear 1.07. The
covariance term does not vanish at the truth, so the cleverly `CLAUDE.md` rule on exact-law
blindness ("Scientific changes", first rule) does not call for a separate witness.

**Supporting rules:**

- `guide/studies.md`, "Red cells": "Be choosy about reruns ... state the designed chance of a red
  row". The choice has to be made now, because after the run relabelling the cell would be
  gaming.
- `guide/step-prompts.md` Section 7, check 2: a control must fail "by a margin its replications
  can detect". A margin of 0.0017 above the power-0.90 line does not meet that.
- The power floor in "Sizing" ("reach the declared floor before the declaration commit") is met
  only at c = C_FIT with a primary at exactly 1, which is too thin a basis for a gate.

**Gating at 6,000 instead** gives power 0.995 at C_FIT, and the floor holds up to c of about
1.42. But it still depends on the primary's position in its band: power is 0.94 at a primary of
0.99 and 0.72 at 0.98. It would also need a per-design count in `_payloads`, or the whole S2
family at 6,000. That is cheap, about 0.3 to 0.8 CPU-h, but it buys a control that duplicates
the positive.

**The change:**

- `OWN_WEIGHTS_GATED = {t: False for t in TARGETS}`, and the cell becomes `__reported`.
- `test_the_iid_control_is_gated_only_where_its_ratio_leaves_the_band` asserts that no witness
  target is gated.
- `test_the_controls_have_power` drops the 0.919 assertion.
- The reading states the paired SE multiple, 1.126 predicted, as the witness's quantity.
- Update the note, the S2 README and the plan's deviation bullet ("1.126 (`ey1`, gated)").
- No other cell, count or seed moves.

## B-1 placeholder (scope 6): follows the precedent, claims no pairing

- **The precedent.** The gated `regenerate.py` declares `REFERENCE` with the same fields and
  shape as `mtp_pricing_censored/regenerate.py` and `adaptive_iptw/regenerate.py`. The record
  keeps `pending_reference="txshift"` and `comparison="matching implementation"`, as both
  precedents do.
- **No false claim.** `pending_reason` says S3 "is its own pairing study ... and lands in a
  later change". It does not claim that a comparison ran.
- **`PAIRED_ELSEWHERE`.** It is correctly left without `two-phase-tmle`. Adding it now would
  assert that the pairing ran, and `test_each_comparator_paired_elsewhere_ran_there` requires a
  registered target whose `reference` is `"txshift"`. S3 must register `reference="txshift"`
  when it adds the entry.
- **The small record.** It sets `pending_reference=None` and `comparison=None`, and its
  docstring names the gated record as the one pointer to S3.
- **One wording slip** (N2): the placeholder runner fits the dose density with HAL, against the
  "GLM nuisances" it describes.

## S1 tilt behaviour (scope 5): no threat to the gated n = 4,000 cells; no pre-pilot refusal rate needed

### At n = 4,000 (lower bound 0.00953), 20 draws per arm

| arm | draws with a bound hit | draws at the 25-step cap | largest score / tolerance | **sampled** rows at the bound | max weight 1/pi* |
| --- | --- | --- | --- | --- | --- |
| augmented declared | 8 / 20 (up to 28 rows, 0.8%) | 5 / 20 | 1.7e-3 | **0** | 56 |
| augmented booster | 10 / 20 (up to 68 rows, 2.0%) | 9 / 20 | 4.3e-2 | **0** | 67 |

**Every bound hit sat on an unsampled free row** (a control with C = 0). The pi* of such a row
enters nothing:

- the second pass weights it by C/pi* = 0;
- its augmented curve term is (C/pi* − 1)G = −G;
- its tilt score term is (C − pi*)/pi* = −1.

So these hits are inert. They do explain the step cap. The clipped rows stay in the Newton
Hessian through x = (1, G)/pi, which slows the steps, so the "settled" test (a step moving the
scores by at most 1e-6 of tolerance) fails while the scores are already far inside tolerance. A
fit at the cap returns when it is "solved", and the worst one ended 24 times inside tolerance.

On sampled controls, pi*/pi stayed within [0.43, 3.7] for the declared arm and [0.21, 3.4] for
the booster.

### At n = 1,000 (bound 0.0229), the reporting record, 10 draws

The bound now sits above the smallest true control pi, which is about 0.01 to 0.02, so the
initial clip already moves some sampled weights:

- 1 of 10 booster fits refused (`CapabilityError`, score 2.17 times tolerance after 25 steps);
- 1 declared fit ended at 0.85 of tolerance;
- sampled rows reached the bound in 2 fits (one declared, one booster).

This is the condition in which the "floor under the scores" from the code comment can cross
tolerance. It does not arise at n = 4,000 in 40 fits.

### Reading

- **Gated cells.** Refusal at n = 4,000 needs a sampled control driven to the bound, and none
  was in 40 fits. The pilot already measures this risk on 2,000 draws per family through
  `failure_rate`, which is tested below `FAILURE_BOUND` = 0.01. A failure rate at the bound has a
  declared exit: diagnose before the declaration. A separate pre-pilot refusal rate would add
  nothing.
- **The harness diagnostic needs one more count** (N3). `bound_share` counts all free rows, so it
  is dominated by inert ones and cannot tell the harmless case from the floor case that a red
  case-cohort cell would need diagnosing on.
- **The 20-draw SE ratio is not informative.** SD / mean SE is 0.81 for the declared arm; at 20
  draws its 95% chi-square interval spans about 0.76 to 1.46 times that, so the SE-ratio interval
  includes 1. It is no finding, and the pilot reads it.

## Nits (none needs a re-review)

- **N1. The measured floor's stated reason is stale.** `DESIGN_II_MEASURED_FLOOR` = 0.45 is
  justified as "0.31 plus 2.6 MC SEs of a 400-draw pilot" (`case_control_known_prevalence_properties.py:81-83`,
  and the test at `test_case_control_known_prevalence_design.py:304-310` uses
  `pilot.PILOT_DRAWS`). But `test_the_design_ii_controls_meet_the_pilot_rule` reads the
  2,000-draw table, where 2.6 MC SEs is 0.058. The floor is still conservative, since the
  measured values are 1.42 to 1.56. Keep 0.45, and state the reason against the draws it is read
  on.
- **N2. The txshift placeholder is inconsistent with its own header.** `run_txshift.R` fits
  `g_exp_fit_args = list(fit_type = "hal")`, while its header, the record's `pending_reason` and
  the plan say "GLM nuisances on both sides". Set `fit_type = "glm"`, or say in the header that
  S3 sets every nuisance argument. Either way the declared digests are ungated.
- **N3. Record the sampled rows at the bound.** Add a harness column, and a pilot summary
  column, for the free phase-two rows at the lower bound. Compute it, for example, as the count
  of `result.data.weights` at or above `1 / sampling_bounds[0]` among the free rows; I checked
  that `result.data.weights` carries C/pi*. Without it, `bound_share` reads mostly inert rows.
  The change touches the harness schema but no gate.
- **N4. The n = 1,000 record should expect refusals.** The record inherits `failure_bound` 0.01,
  and its case-cohort augmented arms will probably breach it (1 refusal in 10 booster draws in
  the probe). It is reporting-only, so nothing is blocked. State before the run, in its reading,
  that refusals are expected there and reported with their rate, because the default bound
  5 / (√n log n) = 0.0229 sits above the smallest true control pi. That result belongs on the
  evidence page as a finding about the default bound.
- **N5. The plan revision breaks "Revising a plan" in `guide/process.md`.** The new subsection,
  "Deviations at the declaration (design review 1)", overrides paragraphs that Section 5 still
  states: Monte Carlo at 10^7 (line 510), "booster settings chosen from the pilot" (527),
  "expected R = 2,400 to 3,200" (537), "no witness is declared there" (556), "expected R =
  2,400" (561), and the S2 law without coefficients. The plan should hold only its current
  revision:
  - fold each change into its own sentence;
  - drop the subsection;
  - bump the header to Rev 6.3;
  - land it on plans `main` with a `X7 plan rev 6.3: ...` commit.

  The pilots do not depend on this, but registration does.
- **N6. Three READMEs list only three thread variables.** The stage-2 commands in
  `two_phase_tmle/README.md`, `two_phase_tmle_small/README.md` and
  `case_control_known_prevalence_small/README.md` set three. The brief sets all five
  (`guide/studies.md`, "Runner briefs"), so list five, as the stage-1 commands already do.
- **N7. State S2's chance of a red or a non-failing control.** The new law moved the design-I
  `iid_rows` ey0 controls from 1.186 and 1.188 to 1.135 and 1.144, with power 0.976 and 0.995.
  Like the witness, each is a fixed multiple of its positive's ratio: the J = 1 control's power
  is 0.89 at a primary of 0.99. That is acceptable at this margin, but the note should give
  S2's chance of at least one false red or non-failing control: about 6% after the decision,
  against review 1's 4%, which counted the controls as about 1.

## Not re-reviewed

These were unchanged by the remediation, or checked in review 1:

- S1's laws, constants, cells, counts and seeds;
- S2's designs, counts and seeds;
- R = 3,600 with the 6,000 ceiling;
- the booster decision;
- the S3 split.
