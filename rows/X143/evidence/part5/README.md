# X143 part 5 evidence: cells C11 and C12

The cells are fixed in `plan-part3.md` section 7, "Part 5 cells (C11, C12), fixed now". The run
uses cleverly-tmle `origin/main` 3ca2c22a in a clean detached worktree, the harness `point` law
and L0 learners, with default threads (4 cores). The probe is `p5_gate.py` and `p5_law.py`.

## Part 5 note (written before the run)

The plan's calls need these declarations on current main. Each is a user choice or a required
argument, and none changes what a cell measures.

- **The calls.** `refute` is reached through `result.diagnostics.refute(...)`, the public
  facade. A policy fit's refute call names its estimand, the fit's one `ate_policy` key,
  `ate_policy[one vs half]`. This is the contrast of the two shifts and the key the plan names.
- **C11.** The fit's outcome learner (L0) is a classifier, so a continuous control needs
  `negative_control_learner=`, which is `l0("regression")`. W is `0.5 x001 - 0.3 x003 + N(0, 1)`
  (seed 7).
- **C12 fit.** The C12 fit is a continuous dose with `ModifiedTreatmentPolicyEffect` of
  `Shift(0.5)` and `Shift(1.0)`, both `cap=None`, with L0 classifiers on the classifier ratio
  route. The design declares the band `Support(m(x) - 6, m(x) + 6)` around the law's dose mean
  (`p5_law.py`), so the placebo takes the band-rank draw the plan names.
- **C12a.** The outcome is binary, so both generated outcomes declare a Bernoulli process. The
  dummy declares `BernoulliAdjustmentOutcome(effect=0, adjustment_scale=0)`, and the simulated
  outcome declares the default `BernoulliAdjustmentOutcome()`. The default budget is 400 draws per
  generated-outcome test, which makes 800 refits, an opt-in cost of about 800 fits per call. The
  cell runs `n_replicates=20`, as the placebo's default does. The per-refit line and the memory
  lines do not depend on the count, and the plan's sites run per draw.
- **C12c.** `simulated_confounding` has no default grid on main, so the cell declares the user
  guide's shift-surface grid, `treatment=(-0.25, 0, 0.25)` and `outcome=(0, 0.25, 0.5)`, which
  gives 8 refits.
- **The counting probe** (2,000-row fits, `count.out`) reaches every named site except the two
  vector builders of the placebo band, `PointBands._prepare_vector` and `_draw_vector`
  (`_band_placebo.py:438`, `535`; 455 and 540 at 5535a74b). A scalar dose never reaches them.
  They get their own call, **C12d**: `refute(tests=("placebo",))` on a point vector treatment, a
  binary flag `F` (the law's binary treatment) and a dose `D = m(x) + 0.5 F + N(0, 1)`. Its
  policies are `JointPolicy` shifts of `D` by 0.5 and 1.0, and `D` declares the same band. The
  per-refit line and the memory lines judge it, as they judge C12b.
- **The judged quantities.** Refits are counted and timed inside `TMLE.refit`. The per-refit cost
  is the call's wall time over its refits, which counts the per-draw work outside the refit, C12's
  concern. C11 judges its one control refit by the per-refit line. The rest of the call (its wall
  time less the refit) is the checks, judged by the diagnostic line.
- **Measurement.** Timing processes make one cold call and 3 warm calls, and the verdict reads
  the warm median. Each memory process makes a warm-up call on the 2,000-row fit of its kind and
  then one measured call. The memory readings are the psutil peak above the pre-call RSS, the
  input, and `VmHWM`. A design is the harness's `design_bytes` (n x (encoded width + 1) x 8).
  The fit's time is the warm median of one cold fit and 3 warm fits.
