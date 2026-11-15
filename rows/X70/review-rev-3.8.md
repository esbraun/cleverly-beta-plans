# X70 (b2) review of plan rev 3.8 and commit 9846ee9b

Reviewed: plan rev 3.8 (plans 24ee238, the "Rev 3.8 note" and the (b2) part of section 5), the
runner brief `pilot-runner-brief-b2-large.md`, and commit 9846ee9b on `x70-part-b2`
(`/home/user/x70-b2-impl`, also at `origin/claude/x70-part-b2`). I compared it with (b1)'s
design test at `origin/main` and read the committed pilot (c4203c79, 423,656 rows) and the
diagnosis scripts and outputs (`diagA*.py`, `diagB.py`/`diagB.csv`, `oracle.py`/`oracle.out`,
`default.py`, `unseen*.py`). Reviewer: an independent review of the change to the thresholds,
2026-11-14. I changed no code.

Checks I ran (scripts in
`/tmp/claude-0/-home-user/b976697b-405d-51bb-8295-65273d3dc964/scratchpad/rev38/`):

- the design test at 9846ee9b: 75 passed, 3 skipped (the provisional calibration count, and the
  two readings of the n = 8,000 label, which is not committed yet), 29 s at `-n 8`;
- `jensen.py`: an exact multinomial Monte Carlo of $E\hat\sigma/\sigma$ and $SD(\hat\sigma/\sigma)$
  from law (M)'s support and exact EIF (40,000 samples at n = 2,000 and 4,000 at n = 40,000), with no
  fit involved;
- `boot.py`: a bootstrap of each calibration arm's pilot SE ratio, against the model's
  $\sigma_P$, and `per_arm_replicates` at the implied constant;
- `cov.py` and `db.py`: the pilot's coverage and wrong-learner readings, and `diagB.csv` read in
  SD units;
- `default.py` (the row thread's script) rerun: the fallback forced to 0 and then 1;
- `pilotsmoke.py`: the new label for 2 draws, written to a copy of `pilot.csv.gz`. It checks that
  the eight committed labels' rows round-trip unchanged and that the new rows carry n = 8,000,
  `converged` 1 and no refusal. It also times one untargeted fit at n = 8,000 on a scratch
  stream: 0.37 to 0.39 s on one thread.

About 0.1 core-hours in all.

## Verdict

**Ready to run the new pilot label now. Ready to declare after it, once the must-fixes below
are in the declaration commit.** No change lowers a declared floor, threshold, margin or target.
The three diagnoses hold in substance, but one is quantitatively wrong: the first-order kurtosis
formula overstates the heavy-tail deficit on the policy arms by about 40%, and the rest of the
deficit comes from the estimates' SD sitting above the bound. The screen's verdict does not
change, but the stated explanation and the function the screen is centred on need correcting.
None of the must-fixes changes a count, and none touches the new label, which reads nothing they
change.

## 1. The calibration screen (change 1)

**κ is computed correctly.** `EIF_KURTOSIS` is $\sum p\,\phi^4 / (\sum p\,\phi^2)^2$ over the 928
support points. The masses sum to 1, and the curve is centred (mean below 5e-17). The values are
195.20, 141.75, 599.35 and 241.99 for contrast, rule, policy and risk, the same for both fit
labels.

**The Jensen algebra is right, but at κ = 599 and n = 2,000 the first-order term is not accurate
(must-fix M1).** With $u = \hat\sigma^2/\sigma^2 - 1$ and $\mathrm{Var}(u) = (\kappa-1)/n$,
$E\sqrt{1+u} \approx 1 - E u^2/8$ gives $1 - (\kappa-1)/(8n)$. Here, though, $SD(u) = 0.55$ on the
policy arm, and $\phi^2$ is very skewed (the EIF's own skewness is 12.3), so the cubic term is not
small. The exact Monte Carlo (no fit, exact EIF, Monte Carlo SE about 0.001) gives these values:

| arm | first-order `predicted_se_ratio` | exact $E\hat\sigma/\sigma$ | pilot mean SE / bound | pilot SD / bound | pilot mean SE / SD | pilot RMS SE / SD |
| --- | --- | --- | --- | --- | --- | --- |
| multinode_contrast | 0.9879 | 0.9900 | 0.9891 | 1.0095 | 0.9798 | 0.9901 |
| multinode_rule | 0.9912 | 0.9935 | 0.9922 | 1.0056 | 0.9867 | 0.9933 |
| multinode_policy | **0.9626** | **0.9781** | **0.9757** | 1.0122 | 0.9639 | 0.9854 |
| multinode_risk | 0.9849 | 0.9878 | 0.9874 | 1.0030 | 0.9845 | 0.9983 |
| crossfit_contrast | 0.9879 | 0.9900 | 1.0071 | 1.0105 | 0.9966 | 1.0077 |
| crossfit_policy | **0.9626** | **0.9778** | 0.9955 | 1.0264 | 0.9698 | 0.9941 |

The formula predicts the *mean SE over the bound*, and on `multinode_policy` that reads 0.9757.
That agrees with the exact 0.978 and is about five Monte Carlo SEs from the formula's 0.9626. The
observed ratio, 0.964, is mean SE / SD = 0.9757 / 1.0122. About 0.022 of the policy arm's 0.036
deficit is Jensen. The other 0.012 is the estimates' SD sitting 1.2% above the efficiency bound,
and the formula absorbs that second piece by coincidence. Every arm's SD / bound lies above 1
(1.003 to 1.026), so this is a real second-order variance excess. It is not a variance-estimator
bug: RMS SE / bound is 0.997 on `multinode_policy`, so $E\hat\sigma^2 = \sigma^2$ holds. The
cross-fitted arms read RMS SE / bound of about 1.02, conservative as expected.

So these rev 3.8 claims are wrong or misleading:

- "predicts 0.988, 0.991, 0.963 and 0.985; the policy arms read 0.964 and 0.970": those readings
  are mean SE / SD, not the quantity the formula predicts. On mean SE / bound the policy arms read
  0.976 and 0.996.
- "every arm lies within 0.009 of its prediction and the mean departure is 0.001": true
  numerically, but it rests on two errors cancelling.
- The commit message says the mean SE runs 3.7% low "while the variance estimator stays unbiased"
  from κ alone. The commit's docstring for `predicted_se_ratio` says the same.

The verdict survives a correct centre. With the exact $E\hat\sigma/\sigma$, the departures are
-0.010, -0.007, -0.014, -0.003, +0.007 and -0.008. Each lies within the half-width 0.0318, and the
mean, -0.006, is under `OFF_MEAN` 0.015. There is no defect suspect either way.

*M1 (before declaration).* Pick one of these fixes:
- (a) Compute the centre exactly. Draw a seeded multinomial from the support (4,000 × n = 2,000
  runs in seconds in the fast tier) instead of using the first-order formula. State in the plan,
  docstring and page that the remaining departure is the estimates' SD above the bound.
- (b) Keep the formula, but label it a first-order approximation that overstates the deficit at
  κ ≈ 600, and correct the three claims above.

Either way the evidence page reports the cause, so the page has to give the decomposition rather
than "heavy tails" alone.

**Power against a real variance-estimator bug: not weakened.** The screen keeps its half-width,
`screen_half_width(8000)` = 0.0318, and the off-mean bound of 0.015. Only its centre moves. In
terms of the observable ratio, a correct estimator's expected reading on the policy arm is about
0.978 / 1.012 = 0.966, and the coded centre is 0.963. The acceptance window is therefore within
0.004 of where a correct centre would put it. An SE biased low by more than about 3.3% still
fails the screen on each arm, as it would on a light-tailed arm under the old screen. The old
screen, centred on 1, rejected the correct estimator, so it carried no usable power on these
arms. The declared calibration verdict is unchanged: the 99% interval of the SE ratio inside
[0.93, 1.07], coverage inside [0.92, 0.98], efficiency ratios inside [0.90, 1.10], 0.90 per
cell and 0.95 family-wise.

*S1 (should, before declaration).* Add an RMS SE / SD reading to the design test, each arm within
the screen's half-width of 1. It tests $E[SE^2] = \mathrm{Var}(\hat\psi)$ directly and depends on
no approximation, and the six arms read 0.985 to 1.008. That restores a direct defect check that
does not depend on κ at all, which matters more now that the large-fit check (section 2) is
loose.

**Per-arm sizing: correct and conservative.** I reproduced `per_arm_replicates` on the six pilot
ratios: R = 15,600, cells 0.9995, 1.0000, **0.961**, 0.9999, 1.0000 and 0.990, family-wise 0.951.
A bootstrap of the pilot gives the SE-ratio spread constant as 0.957 to 1.020 on the six arms,
below `C_FIT` = 1.069. The heavy-tailed SE does not widen the ratio's sampling spread, and at the
largest implied constant the rule would give 13,600. 15,600 errs on the safe side. The per-arm
rule, rather than pooling, is the right model here, because the arms' expected ratios differ (by
κ, and by the SD excess) and are not exchangeable. The count is larger than the provisional
4,000. The pilot coverages are 0.9415 to 0.9472, which pass comfortably at 15,600.

## 2. The large fit's influence-curve SD (change 2)

The SD formula holds. The delta method gives $SD(\hat\sigma/\sigma) \approx
\sqrt{(\kappa-1)/(4n)}$, and at n = 40,000 the exact Monte Carlo SD is 0.0601 on the policy arm
against the predicted 0.0612. The other arms agree within 3%. The Jensen offset at 40,000
(0.002) is negligible. The 3-SD tolerances (0.089 to 0.184) give a per-arm false-fail rate of
0.2% to 0.8% (the tails run heavier than normal), so about 4% family-wise over the eight arms. The
committed readings, 0.9405 on `multinode_risk` (tolerance 0.116) and 0.9319 on `crossfit_policy`
(0.184), pass.

On whether this lowers a threshold: it widens a tolerance ported from (b1), and plan section 5
said "as (b1)". I accept it. At ±0.05 a correct estimator fails with probability about 0.87, so
the old check could not be passed and carried no power. Its power is now low: a 10% IC error on a
policy arm would pass a single n = 40,000 fit. The defect check that matters is the calibration
screen on 8,000 draws, plus S1.

## 3. The untargeted arms at n = 8,000 (change 3)

**The diagnosis is sound.** Four pieces of evidence support it:

- The true hazard in place of the fitted one leaves the bias in place: never's risk reads -0.273
  against the fit's -0.270 efficiency SE (`oracle.out`). The continuation carries it.
- Forcing `CellMeans.default_` to 0 and then 1 (I reran `default.py`) moves never's risk by 0.61
  efficiency SE on average in 19 of 20 draws at n = 2,000, and by 0.16 SE in 6 of 20 at 8,000.
  The always and rule risks do not move in any draw. The unseen-cell value matters on the scale
  of the bias.
- The bias falls faster than an O(1/n) term would. In SD units the rule contrast reads +0.314,
  +0.230, +0.034 and +0.014 at n = 500, 2,000, 8,000 and 32,000. An O(1/n) bias in SD units would
  halve from 2,000 to 8,000; this one falls sevenfold, as an empty-cell probability $(1-p)^n$
  does.
- With saturated cells and seen cells, the plug-in's empirical conditional means are
  conditionally unbiased, so the empty-cell fallback is the expected source.

The rule contrast's bias comes entirely from never, the reference arm.

*S2 (claim wording).* "The targeted fits repair it" overstates. On the `outcome_correct` pilot at
n = 2,000 the targeted arms read bias/SD 0.116 (rule), 0.098 (policy) and 0.070 (contrast), each
±0.035, so the rule arm's bias is about 3 SEs from 0. Targeting reduces the bias by about 60%
rather than removing it, and that is why `outcome_correct` needs 2,800. Say "reduce it to about
0.1 SD".

**Moving the positive arms is honest.** Four things make it so:

- The arms' claim is consistency: the untargeted plug-in with correct learners has the truth as
  its limit, and the arms witness slot defects. The claim does not concern finite-sample bias at
  2,000.
- The n was chosen from scratch-stream diagnoses, before any declared draw, and it is re-measured
  on a separate pilot stream. Its count comes from the rev 2.7 rule at that pilot.
- The margin (0.25), the pass probability (0.99) and the +1 SE reading are unchanged.
- No row is licensed by these arms.

The plan already commits the evidence page to report the n = 2,000 reading and its cause. That
part is required: the page must not present the arms as evidence at 2,000. At n = 8,000 the
diagnosis reads bias/SD of about 0.035 (rule and policy contrasts, ±0.025), so the pilot reading
should land near 0.07 and size the arms at 1,200.

**The necessity control at n = 2,000 is acceptable.** It is a control, required to miss. Its
exact gap of 7.68 SE dwarfs any finite-sample bias, and its pilot reading at 2,000, which includes
that bias, is already gated: `test_the_controls_are_discriminated_at_the_pilot`, and
`test_the_pilot_plug_in_varies`, which centres the pilot plug-in on its exact limit within 3 SE.
Both pass. Its continuation is `NoL`, with fewer cells, so it has less fallback. Moving it would
gain nothing.

**The witness gaps are right.** Exact limits do not depend on n, so a gap in efficiency SEs scales
by $\sqrt{8000/2000} = 2$ exactly: -8.372, 3.902, 2.986, 2.286 and -1.028. The test recomputes
each from the mutated exact fits with `_gap(..., n)` to 1e-3. Removing the untargeted policy level
plan from `BELOW_FALLBACK` is right (1.03 > 1). In the untargeted plug-in's own SD units (SD about
0.65 efficiency SE) the gaps are about 1.5 times larger again, so the efficiency-SE statement is
conservative. The finite-sample bias at 8,000 (about 0.03 SE) is immaterial against any witness.

*N1 (nit).* `COMPONENT_FLOORS["held_slot"]` stays at the 1-SE fallback, but the held slot now
reaches 3.90 on a declared arm. The plan's primary target is 3, with the fallback only "if no
coefficient reaches 3 SEs". Raise the floor to 3 so the test asserts the target where it is now
met. The policy prefix, at 2.29, keeps the fallback.

## 4. Implementation of 9846ee9b

These are correct:

- **The ported pilot-reading tests** match (b1)'s structure: `_group`, `_kept`, `_pilot_rule`,
  the wrong-learner sizing (largest need among each configuration's targeted positive arms, with
  the necessity arm tied in), the controls at the pilot, the joint band, the primary rule, the
  IC-gap readings and the agreement report. (b1)'s `not reading["suspect"]` and
  `all(reading["screened"])` are replaced by the per-arm screen and off-mean test on departures,
  which is stricter: every arm must be inside, where (b1) only excluded outside arms from the
  pooled mean.
- **Per-arm sizing:** reproduced, R = 15,600.
- **`JOINT_PASS` 0.95** matches section 5 ("pass probability 0.95"). The pilot band reads 0.9454
  ± 0.0025 and passes with probability about 1 at 15,600.
- **The band-edge check, moved from 0.93 to 0.92:** it had to move, because at R = 15,600 a band
  of true coverage 0.93 passes with probability 0.985. At 0.92 the probability is 0.005, so the
  assertion is nearly empty. It tests the helper, not a declared threshold. *N2 (nit):* use 0.925
  (probability 0.40), which still shows the rule stopping close to the edge.
- **The new label:** `UNTARGETED_LABEL`, `PILOT_SIZES` and `pilot_n` are threaded through
  `_row`, `_one`, `held_units` and the reading test. `n` is 8,000 in the rows, and `converged`
  comes from `FitRecords.columns()` (checked on 2 scratch draws). A `--labels` run appends and
  leaves the earlier rows exactly as they were (checked with `assert_frame_equal`). The monkeypatch
  of `PILOT_N` in the held-draw test still works, because `pilot_n` reads the global at call time.
- **Streams and seeds:**
  - The new fit set draws from `stream_seed(STUDY, "property_sample", "double_robustness",
    "outcome_correct_untargeted", r)`.
  - The new label draws from `stream_seed(STUDY, "pilot", "untargeted_outcome_correct_n8000", r)`.
  - The diagnosis draws from `stream_seed(STUDY, "diagnosis", ...)`, and the smoke from
    `("pilot", "smoke", name, r)`.
  - The untargeted arms no longer share draws with the targeted `outcome_correct` arms, so the
    two are independent.

  `test_the_seeds_are_distinct` enumerates `FIT_SETS` and `PILOTS`, so it covers both new
  streams. No declared cell reads a pilot or diagnosis stream. `cells_of`, `_fit_drawn` and
  `declared_cells` route the new stream consistently, and the "written equals filled equals
  declared" test passes.
- **The partial-group skip:** this is tested, and the one-label `untargeted` group can only skip
  or read.

*N3 (nit).* `test_the_calibration_replicates_at_a_calibrated_pilot` is now skipped forever, and it
asserts the stale provisional rule (it would fail if unskipped, because 4,000 is not 15,600).
(b1) left the same skip, so this follows precedent, but plan section 5 asks for a declaration
"with no skipped design test". Delete the test.

## 5. The smoke gate (must-fix M2, before declaration)

`SMOKE_CELLS["untargeted/outcome_correct"]` is still `("untargeted", "multinode",
"outcome_correct", PRIMARY_N)`. The smoke's stated contract is one cell per kind of fit the run
makes, with times that re-declare the cost, and the run no longer makes this fit at n = 2,000.
Nothing catches the drift: the design test checks the cell names, the cost keys and the set of
sizes, and n = 8,000 is already in that set.

There is no risk to the run. An untargeted fit at 8,000 takes about 0.38 s, under the 0.4 s entry
and well under the 0.8 s limit, and the 800-draw pilot label checks convergence and held draws
far more thoroughly than 2 smoke draws can. The problem is integrity: a gate read by code
describes a fit the run does not make.

Fix it like this:
- Set the cell's n to `properties.UNTARGETED_N`, or add a second cell.
- Add a design-test assertion tying each smoke cell's `(kind, configuration, n)` to a declared fit
  set.
- Rerun `python -m tests.studies.canonical_hazard_time_varying_multinode` (about a minute) and
  commit `smoke.json` with the declaration.

The smoke does not have to run before the new pilot label.

## 6. Other must-fixes and risks to the run

*M3 (before the PR; best in the declaration commit).* The evidence page
`docs/technical-reference/method-evidence/hazard-time-varying-multinode.md` is stale:
- line 82 gives 4,000 calibration replicates as provisional;
- line 83 gives 1,200 per configuration at n = 2,000 for the untargeted arms;
- lines 107 and 108 give the witnesses -4.19 and 1.95 at n = 2,000;
- the smoke paragraph says the same.

The page also has to carry the n = 2,000 reading of the untargeted arms with its cause, and the
corrected calibration explanation from M1. Run the prose procedure and `nox -s docs`.

*D1 (decide before declaration; no code change required).* The red-cell reading in
`regenerate.py` makes a red calibration row a finite-sample red only when "the 99% interval of
its SE ratio contains 1". The policy arm's expected ratio is about 0.964, and at 15,600 its 99%
interval half-width is about 0.016, so the interval will exclude 1 by design. A red on that arm,
with probability about 0.04 under the per-arm model, can therefore never take the finite-sample
route: it is a defect suspect that blocks the PR, even though rev 3.8 has already shown that a low
ratio there is expected.

The current reading is the conservative one, and I do not ask to loosen it after the fact. But
the plan should state before the run that this is accepted, a roughly 5% family-wise chance that
17 core-hours end in a blocked diagnosis. Alternatively it can declare now, before any run, how
such a red is read: for example, a finite-sample red when the interval contains the arm's exact
expected ratio and RMS SE / SD is consistent with 1. Deciding after a red would be a downgrade
after the verdict, which `regenerate.py` forbids.

*Risks I checked and found acceptable:*
- The primary count, 2,400, is unchanged and its rule test passes.
- The joint band passes with a wide margin.
- The `outcome_correct` targeted arms are sized at their +1 SE reading (0.151 → 2,800).
- The untargeted arms' expected reading of about 0.07 sizes them at 1,200.
- The cost estimate holds: calibration 15,600 × (1.15 + 1.53) s ≈ 11.6 core-hours, primary
  about 0.8, robustness about 3.2, ladder about 1.5, plus the rest, about 17 to 18 core-hours in
  all.

*Out of rev 3.8's scope, noted:* the ladder's `root_n_rate` slope over 1,000, 2,000 and 8,000
reads empirical SDs. The SD excess over the bound (1% at 2,000, likely more at 1,000) steepens it
slightly, by about 0.01 in slope per 3% excess at 1,000. That is inside a root-n band, but it is
worth a line when the ladder pilot rule is applied.

*Nits:*
- N4: the "Order of the work (plan X70 section 5, rev 3.6)" docstring in `regenerate.py` does not
  mention the ninth label.
- N5: the body of plan section 5 still says calibration uses "the arm-pooled predictive rule" and
  gives the witness figures at rev 3.7. The rev 3.8 note supersedes them, but a pointer in section
  5 would stop a reader using the old text.
- N6: the runner brief is correct as written. It names branch `claude/x70-part-b2` at 9846ee9b,
  which is pushed, and it expects 16,800 rows (800 × 21) and per-label counts that match the
  committed pilot.

## Summary of findings

| id | finding | class |
| --- | --- | --- |
| M1 | The first-order κ formula overstates the policy arms' Jensen deficit (0.963 against the exact 0.978). The 0.964 reading is Jensen plus SD/bound 1.012. Correct the centre (exact Monte Carlo) or the claims, and the page's explanation | must-fix before declaration |
| M2 | The smoke times the untargeted cell at n = 2,000, but the arm runs at 8,000. Retarget the cell, tie smoke cells to fit sets, rerun the smoke and commit it | must-fix before declaration |
| M3 | The evidence page is stale (counts, n, witnesses, explanations) | must-fix before the PR (best in the declaration commit) |
| D1 | A red policy calibration row cannot take the finite-sample route. Accept that or declare the reading now | decide before declaration |
| S1 | Add an RMS SE / SD check, which needs no approximation | should, before declaration |
| S2 | "The targeted fits repair it" should say they reduce it, to about 0.1 SD | should (wording) |
| N1 | Raise the held-slot floor to 3, which is met at 3.90 | nit |
| N2 | Use 0.925 for the band-edge check | nit |
| N3 | Delete the permanently skipped provisional calibration test | nit |
| N4 to N6 | Docstrings and plan pointers | nit |

Not findings: κ itself, the sampling SD of a sample SD at n = 40,000, the per-arm count of 15,600
(conservative), the CellMeans diagnosis, the move to n = 8,000, the necessity control at 2,000,
the doubled witnesses, `JOINT_PASS` 0.95, the new label, `pilot_n`, stream separation and the
partial-group skip. No change lowers a declared floor, threshold, margin or target.
