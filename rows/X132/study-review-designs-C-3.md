# X132 Part C designs pilot: review of the 531f7cb92e delta

Scope: `git diff f4313046b4..531f7cb92e`, which touches 3 files. I made no repo changes.

Probe: 1,000 `tp` keys (keys 300-1299) on my own stream `rr-probe-designs-c2b` with the new
`two_phase_record`. That is independent of my earlier 400-key `tp` probe on `rr-probe-designs-c2`.
Scripts and data are in `scratchpad/rr/` (`probe3.py`, `tp_w.parquet`).

**Verdict: fix first.** There are no blockers. Findings 1 and 2 are cheap to fix and change what
the run decides or what it declares. Fix them before spending 10,000 keys.

## Probe numbers (1,000 tp keys)

| row | rate at 0.0125 (99% CP) | rate at 0.05 (99% CP) | KS vs uniform |
| --- | --- | --- | --- |
| witness W1^2 | 0.017 (0.009-0.029) | **0.075 (0.057-0.097)** | **p = 0.0004** |
| witness W2^2 | 0.010 (0.004-0.020) | 0.054 (0.039-0.073) | p = 0.08 |
| pooled witness, 2,000 tests | 0.0135 (0.008-0.021) | | |
| bands W1 / W2 | never below 0.30 at the 1% quantile | | |
| bands family-wise (family 4) | 0.027 (0.016-0.041) | | |
| member propensity[0] | 0.004 | 0.025 | p about 0 |
| member propensity[1] | 0.004 | 0.024 | p about 0 |

Other facts from the probe:
- The correlation of the two witness p-values within a key is 0.09.
- Every key had family 4 and 2 witness rows.

## Findings

1. **[major] The witness gate pools the two rows, so it passes a row that is off level.**
   - **W1^2 really is in excess.** Its rate at 0.05 is 0.075, and the 99% interval excludes 0.05.
     KS rejects uniformity at p = 0.0004. At 0.0125 it reads 0.017, about 1.4 times the level.
     W2^2 is at level.
   - **Pooling hides it.** W1 is continuous (`normal`), so W1^2 is a real witness and does not
     duplicate W1. Pooled, the gate sees a true rate of about 0.0135-0.0145 over 20,000 nearly
     independent tests. Its pass probability is then about 0.99.
   - Witness-gate pass probability (Clopper-Pearson 99%, the gate's own rule):

     | true rate | 0.006 | 0.007 | 0.008 | 0.010 | 0.0125 | 0.014 | 0.015 | 0.016 | 0.017 | 0.018 |
     | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
     | pooled, 20,000 tests | 0.24 | 0.86 | 0.996 | 1.0 | 1.0 | 0.997 | 0.94 | 0.65 | 0.23 | 0.04 |
     | one row, 10,000 tests | 0.11 | 0.52 | 0.88 | 0.999 | 0.992 | 0.86 | 0.59 | 0.28 | 0.09 | 0.02 |

   - **Gated per row, W1^2 at about 0.017 fails with probability about 0.9.**
     - The bands would then fall to descriptive.
     - Gated pooled, they likely ship "tested" while a user function of a phase-one variable
       over-rejects by about 1.5 times.
     - Members are gated per name. The witness rows should be gated the same way: one
       `_reference_gate` per witness row.
   - The excess sits on a function of W1. W1 drives the phase-two sampling. A user's
     `functions=` row on a phase-one variable is exactly that case. So this looks like a
     band-variance issue (the sampling-weight term) rather than noise.
   - **Expect the per-row gate to make the bands descriptive.** Say so in "Expected decisions".
   - The current text says the witness rows "rejected about 0.01-0.02 at 0.0125 in a probe of 300
     keys, too few to call the gate". With per-row gating, 1,000 keys are enough to call it.

2. **[major] Two-phase members are conservative, so "ships with probability 0.8-1.0" is likely
   wrong.**
   - **Pooled rates.** Across both of my probes (1,400 keys), the members reject at 0.0125 at
     8/1400 = 0.0057 and 7/1400 = 0.0050. At 0.05 they reject at 0.024-0.035. KS rejects
     uniformity strongly (W/df was 0.88 earlier).
   - **The lower bound bites.** The reference gate's lower bound is 0.4 × 0.0125 = 0.005. At a
     true rate of 0.005-0.007 its pass probability at 10,000 keys is about 0.004-0.5.
   - **Likely outcome.** The augmented chi-square most likely fails its reference gate on the low
     side, and two-phase ends at numbers only.
   - **The figure came from noise.** My earlier 400-key probe (0.010 / 0.0075) was the optimistic
     tail, and the docstring's 0.8-1.0 figure rests on it.
   - **The decision procedure itself is sound.** A conservative reference is refused by design.
   - **Fix.** Restate the expected decision ("likely numbers only: the members reject about 0.005
     at 0.0125 and 0.025 at 0.05"). Or, if a conservative member should ship, change the plan
     before the run, not after it.
   - **Knock-on.** The "about 4% some design falls back falsely" figure is still right as a
     false-fallback rate. But with this, expected fallbacks will be real for all three designs.

3. **[minor] The band family moving from 2 to 4 does not threaten the family-wise gate, but the
   gate now measures a different configuration.**
   - Family-wise is 0.027 (upper bound 0.041), well under the 0.075 ceiling. `ALPHA / family`
     reads the recorded family, so the arithmetic is right.
   - The shipped default `covariate_balance(result)` has family 2. Its rows never reject (the 1%
     quantile is 0.31), so its family-wise rate is about 0 and it trivially passes.
   - The measured family-wise rate therefore describes bands with these two user functions only.
     Say in the docstring and `BAND_REFERENCES` that the "tested" decision rests on the witness
     configuration.

4. **[minor] Nothing shows that the witness gate can fail on a broken band variance.**
   - The new tests plant p-values. No mutation control drops the two-phase term of the band
     variance and shows the witness rate moving.
   - Under per-row gating, W1^2 may already serve as a natural witness. Otherwise, add one control
     (stop gate) on `CONTROL_KEYS` keys, as CLAUDE.md asks for components that vanish at the
     truth.

5. **[minor, accept] Skipping a df-lowering fallback is the right call on the merits.**
   - Coarse does not fix the excess. The excess is effective degrees of freedom in the
     denominator.
   - An effective-df reference (Satterthwaite-style on the replicate variance) is a new method
     that needs its own theory and validation. Bolting it into a pilot's fallback order would
     ship an untheorised approximation.
   - A pre-declared numbers-only outcome is honest. The new `IW_REPLICATE_COARSE` comment and
     docstring now state the deviation correctly.
   - Suggest a roadmap item for an effective-df replicate reference, so the numbers-only outcome
     has a named next step.

6. **[resolved] Earlier findings.**
   - `_control_hits` now treats a p of None as not rejected, and has a test.
   - The null-form wording ("about 5,000 member tests already clear the floor") holds: at 0.031
     with 5,200 tests the lower bound is 0.0256, above 0.01875.
   - The false-fallback figures and the slope-power note are stated.
   - The CC_EFFECT 2.5 justification is stated. I accept it as a pre-declared hard law.

7. **[nit]** Docstring line 40 ("rows never reject at the truth, and only the witness rows can show
   the reference at its level. The first form whose candidate gates") is past the wrap width.

## Delta 23b50e4cb2

**Verdict: ship to runner.** Nothing blocks the run. This is a confirm-only read of the diff; I ran
no new probe.

- **The band control's mutation is sound.**
  - `_balance_bands._design_variance` imports `_two_phase_moment` inside the function on each
    call. Patching `wc._two_phase_moment` therefore reaches the band, and `finally` restores it.
  - Only `covariate_balance` runs inside the patch, so `inverse_weight_calibration` is not
    touched.
  - Each worker process is single-threaded, so the module-global patch is safe.
  - The control keeps the moment (the centre shift) and zeroes only the sampling term of the
    variance. That leaves the population term, which is the target component.
  - The coordinator's probe showed the control rejecting about 0.19 against about 0.015 shipped.
    That also rules out a cached table being returned on the second call.
  - Power: 500 keys × 2 rows gives 1,000 tests. At 0.19 the 99% lower bound is about 0.16, far
    above the 0.01875 floor.
  - The control's record shape matches `_control_hits`, and the generic control loop picks it up.
- **What the control does not show.** It drops the sampling term entirely, so it proves the term
  is present and matters, not that it is right. A partial understatement, like W1^2's excess, is
  left to the per-row witness gate. That split is fine: the witness gate is the candidate gate,
  and the control is a stop gate.
- **F1 is resolved.** Each witness row has its own reference gate. The witness data is now a dict
  keyed by name, and the rows stop gate checks that set. The test with W1^2 at 0.025 and W2^2 at
  level shows the per-row gate failing W1^2 and the bands going descriptive.
- **F2 and F3 are resolved.** The "Expected decisions" section and the family note are restated
  correctly. The wrap nit is fixed.
- **[nit] The control docstring says "the witness rows' band variance".** The patch zeroes the
  sampling term for every row of that table; only the witness rows are read.
- **[nit] The "0.99 for two-phase" figure is slightly high now.** It is the all-gates pass at
  level, and two-phase now has two witness gates, so the figure is about 0.98–0.985. Two-phase is
  expected to fall back anyway, so the figure does not matter for the run.
