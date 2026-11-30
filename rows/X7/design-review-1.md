# X7 studies S1 and S2: design review 1

Counts: 1 blocker, 4 should-fix, 6 nits.

**Verdict: fix then re-review.**

The laws and constants are correct. I re-derived every key constant independently, and each one
matches to the printed digits. The controls fail for the reasons the note gives. The blocker is
mechanical: S1 cannot start a declared run. The should-fix findings are these:

- S2's design-II bias control is weak for a structural reason, and the fix is a law change.
- The pilot gates have no declared exit.
- The support rows do not pin learners, which the plan requires.
- The harness and the pilot cannot diagnose the sampling tilt's lower-bound hits, which I saw on
  the case-cohort family.

Every fix except N1 to N6 changes the declaration, so it needs the repeat review.

Reviewed: cleverly-tmle `claude/project-thread-w0dhq8` at d466e2af (S2), on top of d52af06d (S1).
I also read `studies-design.md`, plan Section 5 (and Section 2 for the estimator),
`guide/studies.md`, `guide/process.md`, `guide/step-prompts.md` Section 7, and the harness
(`mtp_study_tools.py`, `property_verdicts.py`, `regenerate.py`, `declared_run.py`).

Checks I ran (no pilot, nothing on a declared stream):

- The two design tests: 40 passed, 9 skipped (the pilot checks).
- A 2-replicate smoke of each declared runner.
- A 2-draw property smoke of each study on a throwaway record (seeds 999001/999002).
- The primary path of S1 on a throwaway record.
- A 20-draw case-cohort probe on seeds 9001 to 9020.
- Exact-law computations, under `/tmp/claude-0/x7design1/probe` (removed with the worktree).

## Gated cells

R = 3,600 (declared), primary 1,200. "Pass at target" is `cell_pass(1, 3600, C_FIT)` = 0.9971.
Family products at target: 0.977 for S1 (8 cells) and 0.966 for S2 (12 cells). At R = 3,200 they
would be 0.940 and 0.911, so 3,600 is the smallest count that clears 0.95. Adding the primary legs
and the controls (each about 1), the chance of at least one false red is about 3% (S1) and 4% (S2).
That assumes the plug-in ratios equal 1. No pilot exists yet.

| cell | rule | pass at target | control power | smallest cell |
| --- | --- | --- | --- | --- |
| S1, 8 positives (augmented x 3 routes, reweighted-declared; 2 families) | SE ratio in [0.93, 1.07], coverage in [0.92, 0.98] | 0.997 each; 0.977 family | n/a | shift: about 1,200 phase-two rows, pi min about 0.04 to 0.06; case-cohort: 600 cases + about 850 sampled controls, pi min among sampled 0.016 |
| S1 shrunken-SE x 8 | 99% interval below 0.93 | n/a | about 1 (true 0.70) | as above |
| S1 noise x 8 | 99% interval below 0.93 | n/a | about 1 (worst: reweighted shift, k = 1.663, ratio 0.857, upper limit 0.885) | as above |
| S1 `reweighted_parametric_shift__inflated_se_control` | interval above 1.07 | n/a | about 1 (exact 1.528) | as above |
| S1 complete case x 2 (`design_bias`) | standardized bias beyond 0.25 | n/a | 1 (9.8 and 3.5 SD) | as above |
| S1 primary legs (8 labels) | bias equivalence at 0.25, coverage at least 0.90, SE in [0.8, 1.2] | at least 0.95 if pilot \|b\| <= 0.128 | n/a | as above |
| S2, 12 positives (3 designs x 4 targets) | as S1 | 0.997 each; 0.966 family | n/a | design II band m = 0: 231 sets at n1 = 2,000 (58 at 500) |
| S2 shrunken / noise x 12 | as S1 | n/a | about 1 (0.70; 1/sqrt 2) | as above |
| S2 `iid_rows` ey1, ey0 at J = 1, 3 | interval above 1.07 | n/a | about 1 (exact 1.534, 1.186, 1.622, 1.188) | as above |
| S2 unweighted x 8 | bias beyond 0.25 | n/a | 1 (2.5 to 146 SD) | as above |
| S2 design-II `design_i_weights` ey0, ate, rr | bias beyond 0.25 | n/a | about 1 at the exact 0.41/0.38/0.43; **0.85 at 0.31**; ey1 (0.17) diagnostic | as above |

## Independent recomputation

I wrote a separate script with its own quadrature and imported nothing from `tests/studies`. It
used 120-node Gauss-Hermite and `scipy.integrate.quad` per band of M. All values agree with the
declared constants to the printed digits.

| constant | mine | declared |
| --- | --- | --- |
| S1 shift alpha | -2.6289035754 | -2.6289035754 |
| S1 shift truth E[Q(A+0.5, W)] | 0.3328438749 | 0.3328438749 |
| S1 shift complete-case limit, bias | 0.477986, 0.145142 | same |
| S1 shift efficient / reweighted / parametric SD | 0.564788 / 0.939372 / 0.614596 | same |
| S1 shift parametric SE ratio, efficiency ratio | 1.5284, 1.6632 | 1.528436, 1.663229 |
| S1 case-cohort gamma, alpha, ATE | -2.8654690049, -1.1518330349, 0.0877072842 | same |
| S1 case-cohort complete-case limit, bias, share | 0.179929, 0.092222, 0.362500 | same |
| S2 gamma, ey1, ey0, rr | -3.1524196373, 0.1289010720, 0.0647855380, 1.9896581247 | same |
| S2 q0(1 \| m) | 0.0374352307, 0.0833145688, 0.1832730030 | same |
| S2 i.i.d.-row ratio, J = 1 / J = 3 (ey1, ey0, ate, rr) | 1.5341, 1.1858, 1.0355, 1.0009 / 1.6216, 1.1876, 1.0390, 1.0009 | same |
| S2 set SD, design I | (all eight) | same |

I also checked several things the note asserts but the tests do not cover.

**The augmented arms' reported SE has no first-order term from an inconsistent G.** A degree-2 G
is not E[D^F | V]. When G is inconsistent, the tilt and the parametric fit project the curve on
their score span, so the reported curve (C/pi)D^F - (C/pi - 1)G overstates the variance at first
order. I computed that excess exactly, using 2 x 10^6 curves with the exact h and the declared
G fit (unweighted LS among phase-two rows). The predicted SE ratios are:

| family | declared | parametric | flexible limit | R^2 of G on h |
| --- | --- | --- | --- | --- |
| shift | 1.0000 | 1.0000 | 1.0004 | 0.9997 |
| case-cohort | 1.0004 | 1.0007 | 1.0007 | 0.970 |

So the positives are centred at 1, and no cell is conservative by design.

**The design-I-weights bias formula has a closed form.** With f0(m) = P(m | 1)/P(m | 0), the
bias is

  bias(ey1) = E_W[ Q1 (Qbar - Q1)(1 - f0(M)) / (Q1 + (1 - Q1) f0(M)) ]

It evaluates to 0.00067350157, against the module's 0.00067350157. This formula is the basis of
finding S-1.

**Other checks.**

- Under the population and every arm's sampling law, the outcome model of each S2 arm is correct.
  Each sampling law multiplies the odds by a function of M, and the model absorbs it.
- The S1 complete-case outcome model is correct for phase two, and its limit is exact.

## Findings

### B-1 (blocker): S1's declared runs cannot start

Both `two-phase-tmle` and `two-phase-tmle-small` declare `pending_reference="txshift"` (the small
record inherits it through `replace`). But `tests/canonical/two_phase_tmle/regenerate.py:18` and
`two_phase_tmle_small/regenerate.py` pass no `Reference`. `tests/canonical/regenerate.py:2317-2323`
refuses that.

The smoke reproduces it:

```
python -m tests.canonical.two_phase_tmle.regenerate --replicates 2 --output <scratch>
RuntimeError: two-phase-tmle declares a pending comparator (txshift) and passes no Reference,
so its manifest cannot record the declared reference sources
```

S1 therefore cannot be smoked (study path step 3) or run. Its README also says the run "starts no
container", which is true, but the driver still needs the declared sources. S2 has no comparator,
and its smoke runs.

**Fix.** Settle decision 5 first (below). Then declare `REFERENCE = Reference(image=
"cleverly-txshift:0.3.8", runner=<S3 runner path>, ...)` in the gated `regenerate.py`, as
`tests/canonical/mtp_pricing_censored/regenerate.py` and `adaptive_iptw/regenerate.py` do. The
runner can be a placeholder that the S3 change adapts. Clear the inherited `pending_reference` on
the n = 1,000 record, or give it the same Reference; decision 5 recommends clearing it. The R
runner and container hashes are gated, so the declared runner file must exist now.

Changes the declaration (the manifest's reference sources).

### S-1 (should-fix): S2's design-II control is weak by construction, and its gate is fragile

This is decision 1.

**Why the bias is small.** The note's diagnosis ("because the outcome model adjusts for M") is
right but incomplete. The bias above is second order in the risk. It vanishes when Q1 equals Qbar,
and it is of size Q1 (Q1 - Q0) times a bounded factor in f0. The reason:

- Cases carry their correct total weight under design-I weights.
- The misweighting of controls is a function of M, which is a covariate of both nuisance models.
- So the weighted law keeps g correct among controls, and the IPW representation leaves only a
  rare-outcome error.

The two fixes the brief suggests do not escape this:

- **Match on a variable Z outside the outcome model.** If Z ⟂ A | W, then among controls Z and A
  are tied only through the collider Y = 0, which is O(q). The bias stays O(q^2). The outcome
  model is then also misspecified (Z omitted, Z → Y), so the limit stops being exact.
- **Make the M → Y dependence run through an omitted variable.** This escapes only when the
  omitted variable drives A, so that the misweighting distorts g among controls. Then the
  primary's treatment model is misspecified, and its interval relies on a correct parametric Q
  with an inconsistent g. That interval is not first-order exact. It would risk a gated primary to
  strengthen a control.

**Why the gate is fragile.** The gated targets (ey0, ate, rr) sit at 0.41, 0.38 and 0.43 SD. A
power of 0.90 at R = 3,600 needs 0.31. That leaves 0.07 to 0.12 SD for the arm's finite-sample
bias at n1 = 2,000. `design_ii_bias_gated` reads the exact bias over the pilot SD, never the
pilot's measured bias. At 400 draws the measured bias would carry an MC SE of 0.05 anyway, so the
pilot cannot certify the slack. A control that does not fail is a "design defect" under the
declared reading, so a shortfall forces a redeclaration and a rerun. ey1 (0.17) witnesses nothing.

**Fix (recommended): strengthen the law and keep M adjusted.** Raise the outcome coefficients of
A and W1 from (0.8, 0.7) to (1.2, 1.2), keep W2 at 0.6, and re-solve gamma for q0 = 0.10. The
law stays a valid design-II law: M is a band of W1, every sampling law multiplies the odds by a
function of M, the outcome model stays correct everywhere, and every limit stays exact. The
lever is f0's spread, which comes from the strength of M → Y, together with the size of the
treatment effect. Computed on the law module:

| law (A, W1, W2) | q0(1 \| m) | design-II bias / primary set SD: ey1, ey0, ate, log rr | iid-row ratio J = 1: ey1, ey0 (J = 3) |
| --- | --- | --- | --- |
| declared (0.8, 0.7, 0.6) | 0.037, 0.083, 0.183 | 0.22, -0.47, 0.40, 0.45 | 1.534, 1.186 (1.622, 1.188) |
| **(1.2, 1.2, 0.6)** | 0.017, 0.063, 0.229 | **0.83, -1.26, 1.47, 1.63** | 1.559, 1.135 (1.730, 1.144) |
| (1.5, 1.5, 0.6) | 0.010, 0.052, 0.250 | 1.17, -1.75, 2.21, 2.70 | 1.548, 1.116 |

These are over the primary's set SD. The note's own ey1 figure implies the arm's SD is about 1.29
times larger, which still leaves ey1 at about 0.64. That is twice the 0.31 needed, so all four
design-II targets become gated controls with wide slack.

The cost of the stronger law is heavier design-II control weights. q̄ runs from 5.9 down to 0.34,
against 2.6 down to 0.45 now, and band 0 holds 102 sets at n1 = 2,000 (26 at 500). The pilot
reads the primary's calibration under that spread. (1.5, 1.5) pushes the weights further, so I
prefer (1.2, 1.2). The design-I ate i.i.d.-row ratio moves to 1.056 and 1.067. It stays a
reported diagnostic, but it now sits at the band edge. Say so in the reading.

Then:

1. Recompute every S2 constant (gamma, truths, q0(1 | m), set SDs, the i.i.d.-row ratios, both
   bias tables).
2. Set `DESIGN_II_BIAS_GATED` to all True.
3. Make the pilot check read both the exact bias over the pilot SD and the measured standardized
   bias. For example, require a measured |b| of at least 0.45, which is 0.31 plus about 2.6 pilot
   MC SEs.

**Optional, either way.** Add a design-II variance witness: design II at its own weights (q0 on
cases, q̄(m)/J on controls) held as fixed probability weights, read with the i.i.d.-row variance.
Its exact ratio includes the within-set covariances. On the current law it is 1.383 (ey1) and
1.163 (ey0); ate (1.038) and rr (1.001) would be reported. It tests the "set is the unit" claim
that the clustered support row makes. Recompute it on the new law.

Changes the declaration.

### S-2 (should-fix): the pilot gates have no declared exit

**The extend rule almost always fires.** `calibration_count` lists a cell under `extend` when its
plug-in pass probability at the pilot ratio is below 0.90. At R = 3,600 that happens once
|r̂ − 1| exceeds about 0.021 (`cell_pass` gives 0.918 at 1.02 and 0.725 at 1.03). With a pilot SD
of 0.038, a perfectly calibrated cell crosses that line with probability 2Φ(−0.556) = 0.58. So:

- With 8 or 12 cells, the extension is close to certain in both studies.
- An extension to 800 draws still flags a calibrated cell with probability about 0.44.
- `test_*_calibration_count_meets_the_pilot_rule` fails until nothing is flagged.
- No extension size, stopping rule or confirmation threshold is declared, and the extension is not
  in the budget.

**The bias-leg check can also fail with no remedy.** `test_the_bias_legs_are_powered_at_the_pilot_bias`
needs every pilot |b| at or below 0.128 (equivalence power at least 0.95 at 1,200). At b = 0 a
cell fails it with probability 0.0105, so about 8% of S1 pilots and 12% of S2 pilots fail by
chance. Nothing says what happens next.

Either path ends in design judgment after the pilot is seen.

**Fix.** Follow X99 plan Section 5 (the precedent for this exact contingency):

- Make the extension unconditional: each family or design runs to P_x = 2,000 draws on the
  declared pilot stream (draws 400 to 1,999). Pilot SD 0.017; no second extension.
  - Cost: S1 shift about 10.4 CPU-h; case-cohort and S2 under 1 h.
  - P_x = 1,200 (pilot SD 0.022) halves the cost. In that case state its false-confirm rate.
- Replace the plug-in trigger with a declared confirmation threshold. A departure is confirmed
  when |r̂ − 1| > z σ_P, with z the Bonferroni 99% value over the 8 or 12 cells.
- Run unconfirmed cells at the declared R. Diagnose a confirmed one before the declaration.
- For the bias legs, declare the action on a pilot |b| above 0.128: read it on the extension, and
  if it is confirmed, diagnose it.
- Put all of this and its CPU in the budget table.

Changes the declaration.

### S-3 (should-fix): the support rows pin no learner, but the plan requires it

This is decision 4. Plan Section 2.1, "Labels", says:

> The support key ... records the `sampling_learner` and `phase_one_learner` classes ... The rows
> the studies register read supported; every other admitted configuration reads experimental.

`SupportRow.learners` exists for this (`_support.py:1699, 1727-1744`). The learned-density row
uses it (`_support_rows.py:650`).

As declared, a two-phase fit with any sampling learner reads supported. That includes a bare
`HistGradientBoostingClassifier`, which `guide/studies.md` says is miscalibrated below 10,000 rows.
It also includes any phase-one learner, and an in-sample adaptive phase-one fit is the case where
an overfit G could make the interval anti-conservative.

**Fix.** Declare one row per family and route (6 rows):

- `learners={"sampling": None | LogisticRegression | HistGradientBoostingClassifier, "phase_one": Pipeline}`.
- Each row lists only its route's cells.
- The limits text names the booster settings and the degree-2 least-squares pipeline, since the
  key holds classes and not settings.

Extend `test_the_support_rows_match_the_augmented_arms_alone` to all three routes, and add a
mismatching learner as a negative case.

Changes the declaration.

### S-4 (should-fix): the tilt's lower-bound hits are not recorded, and the pilot crashes on a failed fit

**Bound hits.** On the case-cohort family the tilt drives free rows to the lower bound,
5 / sqrt(n) log n = 0.00953 at n = 4,000. In the 20-draw probe (seeds 9001 to 9020):

| arm | draws with a hit | largest free-row share at the bound |
| --- | --- | --- |
| augmented declared | 5 / 20 | 0.016 (about 54 of 3,400 rows) |
| augmented parametric | 6 / 20 | 0.017 |
| augmented booster | 7 / 20 | 0.032 |

In every arm the tilt reaches the 25-step cap ("solved", not "settled"). The smallest true pi
among sampled controls was 0.016. The S1 primary smoke shows the same `pi_min` = 0.009532 on 3 of
8 case-cohort rows.

Plan Section 2.1 says that on bounded rows the constant-direction equation holds only to
tolerance. This is exactly the condition a red case-cohort cell would need diagnosing on. Yet the
harness records only `pi_min` (`two_phase_tmle.py:257`), and the pilot table records only the
smallest pi.

**Pilot failures.** `two_phase_tmle_pilot.run` (and S2's) feeds `imap_unordered` with no
exception handling. One refused fit (a tilt not solved, or the upper-bound refusal) stops the
pilot. On resume the same draw raises again, so the pilot can never finish. And the per-arm
failure rate is never measured against `FAILURE_BOUND` = 0.01, which the property run applies.

**Fix.**

- Add `bound_share`, `tilt_steps` and `tilt_score` over its tolerance to `HARNESS_COLUMNS`. They
  come from `result.extra["two_phase"]` and are NaN on the reweighted and complete-case arms.
- Write the same per draw in the pilot, and summarize per arm: the share of draws with a bound
  hit, the mean bound share, and the share at the step cap.
- Catch exceptions per arm in the pilot `one()`. Record the arm as failed with its error class,
  and report the failure rate per arm beside `FAILURE_BOUND`.
- Add a design-test assertion that the pilot failure rate is below the bound.

Changes the declaration (harness schema, pilot).

### Nits (no re-review needed)

- **N1.** "No efficiency band, because degree-2 G need not attain the bound" is not borne out on
  this law. The augmented SD sits 0.04% (shift) and 0.07% (case-cohort) above the efficient SD.
  Either gate an efficiency band, or state the exact predicted efficiency, 1.000, as the reading
  for the reported reweighted-over-augmented comparison.
- **N2.** `complete_case_sd` is the SD of D*(Q2, g limit). With g misspecified, the TMLE's
  influence function adds a Q-estimation term, so this is approximate. It feeds only the power of
  9.8 and 3.5 SD, so label it approximate.
- **N3.** The pilots check 3 thread variables. The guide's briefs set 5 (add
  `VECLIB_MAXIMUM_THREADS` and `NUMEXPR_NUM_THREADS`).
- **N4.** S2 imports S1's `two_phase_tmle_properties` for `at_target` and `calibration_count`.
  Through it, it imports `two_phase_tmle.py` and `_two_phase_tmle_law.py`, which are not in S2's
  module list. `test_study_provenance` will catch this at registration. Move the two functions
  to `mtp_study_tools.py`.
- **N5.** `test_the_design_ii_rule` hardcodes arm SDs (0.0039, 0.0030) with no source. Compute
  the design-I-weights arm's exact SD from the law, the way `set_sd` is computed, or cite the
  scratch fit.
- **N6.** The plan revision should record the deviations the note justifies, so the plan matches
  the declaration (`process.md`, "Revising a plan"):
  - quadrature truths in place of Monte Carlo at 10^7;
  - the booster fixed, not chosen from the pilot;
  - and, if adopted, S-1's law change and the design-II i.i.d.-row witness.

## Decisions

1. **S2's weak design-II control: change the law.** Raise the outcome coefficients to
   (A, W1, W2) = (1.2, 1.2, 0.6), with M still a band of W1 and adjusted, and gate all four
   design-II targets. The weakness is the O(q^2) cancellation in S-1. Matching on an omitted
   variable does not escape it unless the variable drives A, and that would make the primary's
   interval inexact. Optionally add the design-II i.i.d.-row variance witness.

2. **Sizing: accept the at-target contingency at R = 3,600, with a ceiling of 6,000.** It follows
   `guide/studies.md`. 3,600 is the smallest multiple of 400 at which both families clear 0.95
   (0.977 and 0.966). Fix its exit as in S-2.

3. **The booster: accept fixed settings.** Do not choose them from the pilot. One booster serves
   both the augmented booster primary, a gated cell, and the reweighted booster control. Tuning it
   on the pilot to make the control fail would also move a gated primary on information from
   pilot outcomes, and fixed settings keep the pair a clean contrast.
   - The declared rule (gate iff the pilot's |b| / SD is at least 0.5 and power is at least 0.90
     at the declared R) is set before the pilot, read on pilot seeds outside the record, and
     robust. A true 0.45 that reads 0.5 still has power of about 1 against the 0.25 margin.
   - Expect it to come out reporting-only. Under a flexible pi the reweighted arm should be
     strongly conservative (near-efficient spread, fixed-weight SE), with little bias.
   - Record the deviation in the plan (N6).

4. **Support rows: pin the learners.** One row per family and sampling route, pinning the sampling
   learner class (None, LogisticRegression or HistGradientBoostingClassifier) and the phase-one
   class (Pipeline). Booster settings and the degree-2 pipeline go in the limits text (S-3).

5. **S3 (`txshift`) pairs with neither S1 record's rows. It becomes its own pairing study.**
   S3 is specified at n = 1,000 with 200 draws and GLM nuisances on both sides. Neither S1
   record's rows can be its subject rows: both use the known dose density, and the gated record's
   draws are at n = 4,000. So S3 is a separate study on the shift-family law, with its own seeds
   and its own cleverly fits, following the `adaptive-iptw` / `adaptive-iptw-pairing` precedent:
   - The gated record keeps `pending_reference="txshift"`, with a `pending_reason` naming S3.
   - `PAIRED_ELSEWHERE` maps `two-phase-tmle` to the S3 slug when S3 registers.
   - The gated `regenerate.py` declares the txshift `Reference` (B-1).
   - The n = 1,000 reporting record drops the inherited pending state (`pending_reference=None`,
     `pending_reason=""`). It is not compared, and one pointer is enough.

   If the S3 thread prefers to reuse the small record's draws, it can draw S3's 200 replicates
   from `two_phase_tmle_small`'s seed stream. It still refits both sides with S3's nuisances, so
   the rows are S3's own.

## Accepted as declared (no change)

- Both laws, the truths, alpha, gamma, the case-cohort intercepts, and q0(1 | m): all recomputed
  independently.
- Positivity: shift pi min about 0.04; case-cohort sampled pi at or above 0.016 (bound hits in
  S-4).
- The predicted control readings: parametric 1.528 (shift, gated) and 1.018 (case-cohort,
  reported); complete-case biases 0.145 and 0.092; i.i.d.-row ratios; unweighted biases.
- The noise-control scales, the shrunken factor, and the control powers.
- The primary and calibration arms, seeds and streams:
  - the record, pilot, small-record and noise streams are disjoint;
  - the S1 and S2 record seeds are disjoint from every registered study;
  - the pilot seeds lie outside both records, as the plan requires for the booster reading.
- The reading of red cells, and `publication_policy="gated"` with an owner named before the run.
- Primaries at 1,200, and the reporting-only records at n = 1,000 and n1 = 500.
- S2's runner, primary and property paths run end to end (smoke and 2-draw property smoke). S1's
  primary and property paths run when called directly (about 25 s of CPU per shift draw, as the
  note measured), but its declared runner does not start (B-1).

The repeat review should check B-1 and S-1 to S-4 only, plus the S2 constants that S-1
recomputes. N1 to N6 need no review.

## Remediation

The fixes are on cleverly-tmle `claude/project-thread-w0dhq8`:

- f67cab91, the remediation;
- e6a927a9, a fix the first S1 smoke found (the record-owned `n` in `CONFIGURATION`).

The new commits sit on top of d466e2af, with no force-push. `studies-design.md` has the full
numbers.

| finding | resolution | status |
| --- | --- | --- |
| B-1 | `tests/canonical/two_phase_tmle/regenerate.py` declares `REFERENCE = Reference(image="cleverly-txshift:0.3.8", runner="txshift/run_txshift.R", mount_runner=True, extra_files=("study_harness.R",), build_context=tests/canonical/txshift, runner_root=tests/canonical)`, as `mtp-pricing-censored` does. `tests/canonical/txshift/` holds a placeholder Dockerfile (rocker 4.5.2 pin, txshift 0.3.8 check) and a runner on the harness contract, which the parity tests read (its manifest-hash check skips as declared and unrun). The gated `pending_reason` names S3 as its own pairing study at n = 1,000 with GLM nuisances. The n = 1,000 record sets `pending_reference=None`, `pending_reason=""` and `comparison=None`. `PAIRED_ELSEWHERE` is left for S3's change. The S1 smoke starts and runs to the performance gate. | fixed |
| S-1 | Law (1.2, 1.2, 0.6), with gamma -3.7774692177. Truths: ey1 0.1350138744, ey0 0.0518183493, ate 0.0831955251, rr 2.6055224871. q0(1 \| m): 0.0165408964, 0.0629902844, 0.2293917397. The set SDs, iid ratios (J = 1: 1.559, 1.135, 1.056, 1.002; J = 3: 1.730, 1.144, 1.067, 1.003), unweighted biases and design-I-weights biases (+0.003463, -0.003436, +0.006899, +0.093931) are all recomputed and checked in the design test. `DESIGN_II_BIAS_GATED` is all True: 1.48, 1.47, 1.56 and 1.50 of the arm's SD, which comes from the law (approximate). The pilot also needs a measured \|b\| of at least 0.45. The witness `own_weights_iid` is added: on the new law 1.126 / 1.060 / 1.037 / 1.005, and on the old law 1.383 / 1.163 (your figures). Only ey1 is gated. Its power at 3,600 is 0.92 against the study's 0.90 floor (design I ey0 at J = 1: 0.98). It is the weakest control in either study, so please decide: keep it gated, report it, or gate it only at 6,000. | fixed; one point for the reviewer |
| S-2 | `mtp_study_tools`: `EXTENDED_PILOT_DRAWS = 2,000`, `calibration_count` (the plug-in is reported and `extend` is removed), `confirmed_departures` (Bonferroni over 2 × cells legs, z 3.42 for S1 and 3.53 for S2; Clopper-Pearson coverage), `bias_leg_bound` (0.1282 at 1,200) and `bias_departures` (confirmed when \|b\| - z_B/sqrt(2000) > 0.128, z_B one-sided at 1 - 0.01/cells). Both pilots default to 2,000 draws and report `se_ratio_first`. X99's dispersion stops are not adopted: the count takes `max(C_FIT, pilot c)`, up to the ceiling. The budget is in `studies-design.md`: S1 pilot about 13 CPU-h, of which the extension is about 10.4; S2 under 1 h. | fixed |
| S-3 | Six rows, `T-two-phase-tmle.<family>.<route>`. Each pins `{"sampling": None / LogisticRegression / HistGradientBoostingClassifier, "phase_one": Pipeline}` and lists its route's cell. The limits name the booster settings and the degree-2 pipeline. The test fits all three routes plus reweighted-declared on both families and complete-case on shift. Negative cases: RandomForestClassifier as the sampler and LinearRegression as phase one each match no row. | fixed |
| S-4 | `HARNESS_COLUMNS = ("pi_min", "bound_share", "tilt_steps", "tilt_score")`, where `tilt_score` is max \|score / tolerance\| and the last three are NaN off the augmented arms. Both pilots catch per arm and record `failed`, the error class and the message, then continue. Their tables report failures, `failure_rate` and errors, and S1's also reports `bound_hit_share`, the mean and max bound share, `step_cap_share` and `tilt_score_max`. A design test requires each failure rate to be below `FAILURE_BOUND`, and a monkeypatched failing arm checks the capture. In the runners and property loops the RM39 convention stands: the law's `fit` re-raises unchanged with an `add_note` naming the arm, because a translated exception would become unrecordable. The small-record smoke shows case-cohort bound shares of 3% to 11% at the 25-step cap, at n = 1,000. | fixed |
| N1 | The reading states a predicted efficiency of 1.000 for the augmented SD over the efficient SD, reported; there is still no band. | fixed |
| N2 | `complete_case_sd` and `COMPLETE_CASE_SD` are labelled approximate. | fixed |
| N3 | Both pilots require all five thread variables. | fixed |
| N4 | `at_target` and `calibration_count` moved to `mtp_study_tools`. S2 no longer imports S1, and `two_phase_tmle_properties.py` is dropped from S2's module list. | fixed |
| N5 | `design_i_weights_sd` computes the arm's SD from the law (labelled approximate). `test_the_design_ii_rule` reads it, with the old law's ey1 kept as a mutation the rule refuses. A scratch fit check of the approximation was not run, because a probe batch was refused in this session; the pilot's measured SD is what the gate reads. | fixed |
| N6 | `plan.md` Section 5 gains "Deviations at the declaration (design review 1)", uncommitted. It covers quadrature truths, the fixed booster, the S2 law, the witness, sizing at target with the X99 exit, S3 as its own pairing study and the pinned rows. | fixed |

Checks:

- **Targeted pytest:** 1,882 passed, 14 skipped at f67cab91. That run covered both design tests,
  runner parity, study provenance, drivers, seed roots, line endings, property loops, the
  mtp-boundaries design and the docs map. Both design tests also ran at e6a927a9: 49 passed,
  13 skipped (the pilot checks).
- **Linting and types:** ruff format and check are clean over the tree. mypy is clean on the
  touched modules, apart from one earlier error in `mtp_study_tools.py:179`.
- **Smokes, 2 replicates each:** the S1 and S2 small records pass. Both gated records fit and
  then refuse at the 2-replicate performance gate.
