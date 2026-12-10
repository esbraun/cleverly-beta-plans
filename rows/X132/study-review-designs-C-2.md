# Study design re-review: X132 Part C design pilot at f4313046b4

**Verdict: fix first.** No blockers remain. There are 3 major findings and 4 minor ones.
Two of the majors are about what the replicate and two-phase decisions will mean. They are
cheap to fix before the run and expensive to explain after it.

The earlier blocker is fixed. The two-phase augmentation was being multiplied by the record's
zero user weight on the rows outside phase two. Members now read mean W/df 0.88. The other
earlier majors are also resolved as stated.

The problems are in what the fixes changed:

- Raising `U_SD` to 1.0 pushed every replicate form over level on all three designs. The coarse
  fallback does not help, because it changes a quantity that is not the cause.
- The two-phase bands never reject at the truth (smallest p about 0.3), and their gate cannot
  see that.

What I read:

- the diff `54590d5698..f4313046b4`;
- the pilot and its laws;
- `member()` around the coarse grouping, and `_two_phase_moment`;
- the new unit tests;
- the families pilot's `_rate`, `_reference_gate` and `_family_gate`;
- the calibration-slope rule in `nuisance.py`.

Probes are in `scratchpad/rr/`. They used my own stream `rr-probe-designs-c2`, never the pilot
or smoke stream:

- `probe.py` and `probe2.py` call the pilot's own `READERS`.
- `an.py` summarizes the records.
- `passprob.py` holds the gate arithmetic.

## Probe results (pre-run estimates, independent stream)

| group | keys | form | rate at 0.0125 (arm 0 / arm 1) | rate at 0.05 | mean W/df | G |
| --- | --- | --- | --- | --- | --- | --- |
| rep-jkn | 1,500 | default | 0.018 / 0.017 | 0.057 / 0.061 | 1.63 (Wishart-F mean 30/19 = 1.58) | 10 |
| rep-jkn | 1,500 | coarse | **0.021 / 0.019** | 0.055 / 0.052 | 1.17 (30/26 = 1.15) | 3 |
| rep-boot | 1,500 | default | **0.031 / 0.031** | 0.085 / 0.086 | 1.36 (60/49 = 1.22) | 10 |
| rep-boot | 1,500 | coarse | **0.030 / 0.027** | 0.078 / 0.077 | 1.24 (60/53 = 1.13) | 6 |
| rep-brr | 1,500 | default | **0.021 / 0.022** | 0.065 / 0.074 | 1.93 (16/9 = 1.78) | 6 |
| rep-brr | 1,500 | coarse | 0.016 / 0.019 | 0.057 / 0.060 | 1.29 (16/13 = 1.23) | 2 |
| replicate null-form control | 1,500 | | jkn 0.032, brr 0.031, boot 0.127 (3,000 tests each) | | | |
| replicate bands, family-wise | 1,500 | | | 0.058 / 0.059 / 0.055 | | |
| cc-unmatched | 1,000 | bootstrap / sandwich | 0.010 / 0.008, 0.010 / 0.009 | 0.035-0.041 | 0.97-1.00 | 10 / 6 |
| cc-estimated | 300 | bootstrap / sandwich | 0.013 / 0.017, **0.023 / 0.020** | 0.053-0.077 | 0.99-1.01 | 10 / 4-6 |
| cc-matched | 1,000 | bootstrap / sandwich | 0.011 / 0.016, **0.025 / 0.021** | 0.054-0.061 | 1.00-1.05 | 10 / 5-6 |
| cc-estimated no-se controls | 300 (600 tests) | bootstrap / sandwich | 0.088 / 0.105 | | | |
| cc-matched unit-weight control | 300 (600 tests) | | 1.000 | | | |
| tp augmented | 400 (800 tests) | | 0.010 / 0.0075 | 0.035 / 0.030 | 0.88 | 10 |
| tp family-wise (5 tests) | 400 | | | 0.0075 | | |
| tp bands, family-wise | 400 | | | **0.000** (p quantiles: 1% 0.32, 5% 0.43, median 0.76) | | |
| tp slopes (3 per key) | 400 | | sd across keys 0.015 / 0.010 / 0.003 against mean se 0.083 / 0.059 / 0.038 | | | |

### Gate arithmetic

All figures assume 10,000 keys and use the 99% Clopper-Pearson bounds of the families pilot.

**Pass probability of one reference gate:**

| true rate | 0.005 | 0.006 | 0.007 | 0.0075 | 0.008 | 0.009 | 0.0125 | 0.014 | 0.015 | 0.0156 | 0.016 | 0.017 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| pass probability | 0.009 | 0.17 | 0.61 | 0.81 | 0.92 | 0.993 | 0.997 | 0.92 | 0.71 | 0.52 | 0.39 | 0.15 |

**Family gate:** the pass probability is 1.00 at a true rate of 0.05 and 0.94 at 0.065.

**When every form is exactly at level:**

- A replicate or case-control form has 6 reference gates and 3 family gates. It passes with
  probability 0.982, so the chance of a false fallback is 1.8% per design.
- tp passes with probability 0.994.
- At least one of the three designs falls back falsely with probability 4.2%.
- A false numbers-only decision needs two forms to fail, which has probability about 0.03%.

**Expected decisions on the probes:**

- **Replicate members: numbers only, with near certainty.** rep-boot is about 2.4x the level in
  both forms.
- **Case-control: bootstrap-t ships with probability roughly 0.2-0.4.** It is borderline on
  cc-estimated arm 1 (0.017) and cc-matched arm 1 (0.016). The sandwich fails on cc-estimated
  and cc-matched. The likely result is numbers only.
- **Two-phase members: chi-square ships with probability about 0.8-1.0.** The risk is the lower
  bound at a rate of about 0.008-0.009.
- **Two-phase bands: "tested",** although they cannot reject (finding 2).
- **Replicate and case-control bands: "tested",** with family-wise rates 0.03-0.059.

## Earlier findings

| # | earlier | status |
| --- | --- | --- |
| 1 | blocker: tp twice conservative | **Resolved.** The `+G` term off phase two was zeroed by the record's user weight. The new unit test has a nonzero mutant witness. The pilot's tp members read W/df 0.88 and rates of 0.0075-0.010 at 0.0125. The regime (misspecified linear `G_hat`) is named in the docstring. Still slightly conservative: see the lower-bound risk above. |
| 2 | major: prevalence term unexercised | **Resolved.** The no-se controls reject at 0.088 and 0.105 against 0.013-0.023 for the forms. At 1,000 tests the 99% lower bound is about 0.05 or more, far above the floor of 0.01875. |
| 3 | major: floor 40 equals the default | **Resolved as distinctness:** G is 3/6/2 against 10/10/6, a unit test asserts it, and `_REPLICATE_GROUPING` is the switch. The new form is the wrong lever, though, and the deviation is not stated (finding 1). |
| 4 | major: tp family-wise ignores slopes | **Resolved.** The slopes are recorded and gated with the model check's rule. A `family counted` stop gate checks 5 = 3 + 2. A planted test shows that the slopes are read. |
| 5 | major: replicate null form indistinct | **Resolved for the control:** 0.031-0.127 on 3,000 tests per group. Side effect: the shipped forms now over-reject (finding 1). |
| 6 | minor: matched weights weak witness | **Resolved:** the unit-weight control rejects at 1.000. |
| 7 | minor: false-fallback probability unstated | **Open** (finding 6). |
| 8 | minor: bands sandwich-only | **Resolved:** the decision label says "sandwich variance". |
| 9 | minor: unit tests replicate-only | **Resolved:** planted case-control fallback, tp numbers-only, slopes-read, miscount and control-stop tests. |
| 10 | nit: tested gate only on fallback | **Resolved:** every form is now evaluated. |
| 11 | nit: `not_psd` and `not_finite` | **Resolved:** their spreads are recorded. |

## Findings

### 1. [major] The coarse fallback reduces the wrong quantity, and the deviation from the plan is not written down

**The reference is off in its denominator, not in G.** At `U_SD = 1`, the mean W/df of every
replicate form matches the Wishart-F expectation `nu/(nu - G - 1)` to within about 5-10%.
The tails are heavier than F, though:

- rep-jkn default runs at 1.4x the level, and coarse at 1.6x;
- rep-brr runs at 1.7x and 1.4x;
- rep-boot runs at 2.4x in both forms.

So the replicate variance has fewer effective degrees of freedom than `nu`, because the PSU
totals are heavy-tailed. On rep-boot it is also about 10% low on average.

**Fewer groups does not repair a wrong denominator.** `F(G, nu - G + 1)` with a small G still
uses `nu` in the denominator, and that is the term that is wrong. Coarsening helps only when G
approaches `nu`, and the margin rule already covers that case. The probes show the result:
coarse is no better on rep-boot, worse on rep-jkn, and a little better on rep-brr only.

**The statement of the deviation is wrong too.** The constant's comment justifies coarse as
fixing a replicate variance "with fewer effective degrees of freedom than `nu`". The pilot
docstring and `IW_REPLICATE_COARSE` both cite plan C section 2.6, which declares floor 40. The
deviation from floor 40, and the reason for it, appear nowhere in the repo or the plan.

**Fix:**

- Replace the fallback with a lever on the denominator. Options:
  - a reduced design df, such as `nu_eff` from the replicate variance's own kurtosis or
    Satterthwaite form;
  - a fixed shrink such as `nu/2`;
  - for bootstrap replicates, `#PSU - #strata` computed on the formed rows.
- Smoke it at 1,000 keys per design on an independent stream.
- If it is not ready, keep coarse but:
  - state in the pilot docstring and the plan that it replaces floor 40, and why;
  - fix the comment's rationale;
  - record that the probes put every replicate form at 1.3-2.5x, so the expected decision is
    numbers only.

**Is `U_SD = 1` wrong?** No. It is a legitimate regime: a design effect of about 2 with 2-3
PSUs per stratum. The brief should say that the decision is conditional on it, since at 0.5 the
jkn default was at level.

### 2. [major] The two-phase bands cannot reject at the truth, and their gate cannot see it

Over 400 keys, 800 band p-values, the 1% quantile is 0.32 and no value falls below 0.05. The
family-wise gate has only a ceiling, so it will ship two-phase bands as "tested" on evidence
that they never flag.

The probable cause is mechanical. The cross-fitted logistic propensity's score equations
balance exactly the covariates the bands test (W1, W2). The band variance does not account for
the estimated score, so it is several times too large for those covariates.

The replicate and case-control bands use the true score, and they read 0.03-0.059. So this is
specific to the estimated-score design.

**Fix**, any of:

- Add a band row for a covariate that is not in the propensity model (for example W2², or a
  W1 x W2 interaction).
- Give the band gate a recorded lower-side check, the rate at 0.05 with a floor of 0.4x, as the
  reference gate has.
- At least record the band rate and its p-value quantiles, and name the decision "tested,
  conservative under a correctly specified estimated score".

Confirm the cause with an oracle-score run on about 100 keys before choosing.

### 3. [major] Hardening the case-control law moved two of the three groups off level

At `CC_EFFECT = 2.5`, the sandwich rejects at 0.020-0.025 on cc-estimated and cc-matched. That
fails the 1.5x ceiling with near certainty. The bootstrap-t is 0.016-0.017 on one arm of each,
where a reference gate passes with probability about 0.4-0.5. cc-unmatched sits at
0.008-0.010, which is fine.

The joint pass probability of the bootstrap form is therefore about 0.2-0.4. The likely
decision is numbers only, for a law chosen to make the controls bind. That is a legitimate
regime, but it is no longer the regime the plan described (a treatment log-odds ratio of 2.5 against the earlier 0.7), and
the brief does not say so.

**Fix:**

- State the expected outcome and its dependence on `CC_EFFECT` and `PREVALENCE_SAMPLE` in the
  docstring.
- Alternatively, keep `CC_EFFECT = 2.5` only in a control law: the controls need the strong
  effect, while the size cells could use a milder one. Then show in a 1,000-key smoke that the
  controls still clear their floor and the forms are at level.

Either is acceptable. Choose before the run, not after.

### 4. [minor] The null-form control docstring overstates what it needs

The docstring says the control "needs all 20,000 member tests to clear its floor". At 0.031,
5,200 tests already give a 99% lower bound of 0.0256, which clears 0.01875. Running it on every
key is harmless and cheap.

The two arms of a binary propensity are also strongly correlated, because they share groups
and residuals. So "20,000 tests" overstates the independent information by up to 2x, which
still clears the floor easily.

The docstring also says "about 3%", but rep-boot rejects at about 12.7%.

**Fix:** reword to "rejects at about 3% on JKn and BRR and 13% on the bootstrap. It runs on
every key because it costs little."

### 5. [minor] The two-phase slopes are powerless in this law

The cross-fitted slopes vary across keys with sd 0.003-0.015, while their reported standard
errors are 0.04-0.08, about 3-10x larger. So the slopes never find, and the tp family-wise rate
is the members' alone (0.0075).

That is fine for a ceiling gate, and the family is counted correctly. But the slope standard
error of a cross-fitted correctly specified logistic looks overstated in shipped code.

**Fix:** record the slope sd against the mean se in `recorded`, and open a note against the
slope rule. It does not block this pilot.

### 6. [minor] The false-fallback probability and the expected decisions are still not stated

This is earlier finding 7. Add to the docstring:

- The per-design pass probability at level is 0.982 for replicate and case-control and 0.994
  for tp. All three designs pass with probability 0.958.
- A form at 1.2x the level (0.015) passes a single reference gate with probability only 0.71.
  A form at 0.6x (0.0075) passes with probability 0.81, which is relevant for tp at W/df 0.88.
- The expected decisions from the probes above.

### 7. [minor] The control gate counts a tested member with no p-value as a rejection

`_control_hits` counts a tested member with `p` of `None` as a rejection. That makes a control
look like it fails when it actually errored. The member gates use the same convention, where it
is conservative. For a control it is the permissive direction.

**Fix:** count `None` as not-rejected in `_control_hits`, or add a stop gate that the control's
non-finite share is 0.

## Checked and fine

- **Seeds.**
  - Controls reuse each key's draw and fit seed, so they are paired with the forms.
  - The pilot and smoke streams are distinct, and the new design test asserts that the
    per-group seeds are distinct.
  - No probe touched either stream.
- **Null-form patch.**
  - `member()` looks up `_replicate_variance` as a module global at call time, so the patch
    takes effect.
  - It is restored in `finally`.
  - Workers are processes, so the patch cannot leak into a concurrent form.
  - `_null_form_variance` matches the shipped null diagonal `ws^2 (1 - s)/s`.
- **Gates read by code.**
  - Every new gate is written by `summarize()`: the controls, the family count, and the slopes
    inside the family-wise gate.
  - `passed` is computed for every form before the decision.
  - The decision labels map to switches: `_REPLICATE_GROUPING` and `_REPLICATE_FORM`.
- **Family size.**
  - tp has 5 tests per key (3 slopes plus 2 members), and `reading.family_size` agrees on all
    400 probe keys.
  - Replicate and case-control default to 2, as their payloads carry no family.
  - `_slope_finding` uses the model check's rule: the interval lies above 0 and excludes 1.
- **Control power at the full run.**

  | control | tests | probe rate | 99% lower bound | floor |
  | --- | --- | --- | --- | --- |
  | null form | 20,000 | 0.031 or more | about 0.028 | 0.01875 |
  | case-control no-se | 1,000 | 0.088-0.105 | 0.06 or more | 0.01875 |
  | unit weights | 1,000 | 1.0 | | 0.01875 |

  The pass probability of every control is about 1.
- **Prevalence delta method.** The case-control weights are linear in `q`, so the delta-method
  prevalence term is exact to first order. `q` near 0.39 with `n = 200` keeps the binomial near
  normal.
