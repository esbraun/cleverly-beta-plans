# X130 Part A3 plan review 1 (rev A3-1)

**Verdict: amend, then implement.** The reassignment design is sound in its core. I re-derived
identities (I1) and (I2), and they are exact. The remainder they define predicts each sample's
bias reading closely (correlation 0.96 to 0.97 over 24 samples, below). Keeping rows once,
cross-fitting `e`, and imputing the other arm rather than keeping `Y` are all well argued.

The pilot as declared would still be spent on gates that the evidence already predicts will fail,
and its bias interval omits a variance term that the plan's own theory names:

- I ran the plan's own construction, with P-mis and P-qg at 400 draws on 12 fresh samples per law.
  P-qg is a doubly robust pipeline that is valid on the real law. On the reassignment law it fails
  confidently in 5 of 24 samples. At that rate S5 passes with probability about 0.04 per law.
- The declared fallback is the right correction (B1). Applied, it predicts that S1 fails on L2:
  2 of 12 samples are detected.

So binary outcomes at `n = 1000` are expected to end as readings only. That goal-level outcome
should go to Eric before 14 CPU-h are spent, not after.

Counts: **1 blocker, 5 majors, 7 minors, 5 nits.**

Reviewer: Opus independent statistical plan review, 2026-12-02. I read:

- `plan-A3.md` (rev A3-1, commit `37dd63c`) in full, and its sketch scripts and every `jsonl`;
- `plan.md` lines 1 to 140, section 2.1 and section 5 through "Cells", and `plan-review-20.md`;
- `guide/studies.md`, "Red cells" to the end, and `guide/x129-assessment.md` section 4;
- in cleverly-tmle: `_learner_assessment_laws.py`, `band_readings` (`_readings.py`) and
  `PointTarget.truth` (`_point_generated.py:489`), with `_KNOWN_TESTS` at `f87df5c7` (main is now
  `d502d02d`; the cited lines are unchanged for this review's purposes);
- Advani, Kitagawa and Słoczyński, arXiv 1809.09527v2, first-hand. I fetched the PDF from
  arxiv.org today (33 pages) and read sections 1 to 6 and Appendix A (sources entry at the end).

## Extension run (this review)

Scripts and outputs are in `/tmp/claude-0/a3-review/` (`ext.py`, `direct.py`, `fs_pmis.py`,
`run_*.jsonl`, `direct_*.txt`, `fs_*.txt`). The run used:

- **Samples.** Fresh real-sample seeds 501 to 512, `n = 1000`, L2 slope 0.5.
- **Propensity `e`.** The plan's 10-fold cross-fitted selection over main terms, pairwise, spline
  and HGB, through the sketch's `crossfit`. "Yours" was omitted, since it duplicates pairwise
  (P-ok) or main terms (P-mis, P-qg).
- **Reference.** A cross-fitted AIPW of both arm means with HGB per arm, as section 2.1 item 3
  states (the sketch used a T-learner plug-in).
- **Imputation.** L1 uses the continuous shift. L2 uses the plan's binary thin and flip-up
  imputation, with fresh flips on each draw.
- **Readings.** `band_readings` against the exact `psi_n`, `R = 400`.
- **P-qg.** As the plan defines it: P-par's L1-basis outcome learner with P-mis's main-terms
  logistic propensity.
- **Population-limit remainder.** `limit()` computes the remainder at the pipeline's population
  limits on each sample's reassignment law. `g_lim` is main terms fitted to `Bern(e)`; `Q_lim` is
  the pipeline's outcome class fitted to `m_{ai}` with arm weights `e` and `1 - e`.

It took about 43 CPU-minutes, slightly over the 40 I was given. About 10 of those were lost to BLAS
thread oversubscription in a smoke run (N3).

| law, pipeline | confident fails (right-signed) | mean bias reading (SD of readings) | truth | `t`-lower of mean | mean SE ratio |
| --- | --- | --- | --- | --- | --- |
| L1, P-mis | 12 of 12 (12) | 1.37 (0.46) | 1.62 | 1.07 | 0.995 |
| L2, P-mis | 8 of 12 (8) | 0.42 (0.27) | 0.68 | 0.25 | 1.030 |
| L1, P-qg | 2 of 12 (both bias, -0.33 and -0.56) | 0.01 (0.28) | 0 | | 1.016 |
| L2, P-qg | 3 of 12 (bias -0.31, -0.30, -0.41) | -0.08 (0.19) | 0 | | 1.005 |

P-qg's direct simulation on the real laws (1000 draws, seeds from 7,000,000) shows it is a valid
pipeline there:

| law | bias | SE ratio | coverage |
| --- | --- | --- | --- |
| L1 | -0.009 (-0.071, 0.053) | 0.935 (0.895, 0.976) | 0.925 |
| L2 | -0.013 (-0.075, 0.049) | 0.905 (0.866, 0.945) | 0.919 |

Every interval lies inside its band, so P-qg would pass the plan's entry rule.

The population-limit remainder `mean b / s` tracks P-qg's bias reading sample by sample
(correlation 0.96 on L1, 0.97 on L2) and P-mis's to within about 0.1 SD (`fs_*.txt`). Two facts
follow:

- the bias is the remainder (I2), as the plan says;
- for any pipeline whose propensity misses `e`, the remainder carries a frozen part. Its
  sample-to-sample SD is 0.28 SD (L1) and 0.21 SD (L2) for P-qg, and 0.20 to 0.39 SD for P-mis.
  That is as large as the 0.20 band.

`Delta_n / s^2` on L2 was 0.002 to 0.020 (mean 0.008), consistent with section 2.3's "near 0.01".

## Re-derivations

**(I1).** Fix `S`, `Q` and `g`. Then `E[A~_i (Y~_i - Q_1i)/g_i | S] = e_i (m_1i - Q_1i)/g_i`,
because the flips and the continuous imputation are independent of `A~`. Also
`(1 - e)/(1 - g) = 1 + (g - e)/(1 - g)`. Collecting terms gives
`E[D*_i | S] = taubar_i - psi(Q) + (e_i - g_i){(m_1i - Q_1i)/g_i + (m_0i - Q_0i)/(1 - g_i)}`,
as the plan has it, sign included.

**(I2).** (I2) follows by averaging, since `psi_n = mean taubar_i`.

**The TMLE line.** `psi_hat - psi_n = mean(D*_i - Ebar_i) + Rem2_n` holds exactly, as an algebraic
identity, when `Ebar_i` is (I1)'s formula evaluated at the random `(Q*, g_hat)`. The first term is
mean zero only at first order, through cross-fitting of the initial fit, because targeting uses
every row. The plan's wording ("cross-fitting handles that as usual") is acceptable.

**Variance.** For continuous outcomes the two potential outcomes share one deviation:
`nu_0i = nu_1i = eps_i + (A_i - g0_i)(taubar0_i - tau_hat)`. So at `Q = M` (the surface),
`Var(D*_i | S) = nu_i^2 / (e_i(1 - e_i))`, whose expectation is the superpopulation influence-curve
variance. For general `Q`, the gap between the superpopulation and conditional variances is
`(r_1i - r_0i)^2` per unit plus the spread of `taubar`. That is Neyman's term, and `Delta_n`
captures it exactly when `g_hat = e`. Section 2.3 item 3 is right. Its generalization to
`g_hat ≠ e` is B1's fix.

**Generated surfaces (continuous).**
`E[Y~(a) | W] = m0(a, W) + (g0(W) - a)(taubar0(W) - tau_hat)`, so the CATE is exactly `tau_hat`.
The plan's formula checks.

## Findings

### B1 (blocker). The bias interval leaves out the sample-level remainder. A valid doubly robust pipeline then fails confidently in about 1 sample in 5, and the correction that fixes this predicts that S1 fails on L2

Location: sections 2.3 (items 2 and 3, and "Which readings stay calibrated"), 2.4 and 6 (S5 and its
fallback).

**What the plan says.** The frozen term `F_n` is "the design's one false-alarm channel". It is
measured by P-qg, and it is handled by a fallback only if S5 fails.

**What the evidence shows.** `F_n` has SD 0.21 to 0.28 SD for a pipeline with P-mis's propensity
(rmse of `e - g_lim` 0.11 to 0.12). The bias interval at `R = 400` is ±0.098 SD, because it carries
only the draws' Monte Carlo error. A reading whose frozen part is 0.3 SD is therefore reported as
confident.

- **P-qg.** 5 of 24 samples fail confidently, all on bias, on both signs (CP 95%: 0.07 to 0.42).
  At a true rate of 0.2, S5 (at most 2 of 30) passes with probability 0.044 per law.
- **The fallback.** It is principled, and it is the superpopulation counterpart of `Delta_n`.
  Applied as `U_n` (fix below), it detects P-mis in 11 of 12 L1 samples but only 2 of 12 on L2.
  Each sample's widened half-width was 0.41 to 0.78 SD (`fs_L1.txt`, `fs_L2.txt`). At a detection
  rate near 0.17, S1 on L2 cannot pass.

Section 2.3 item 3 already contains the general result:
`E[SE^2] = V_c + (1/n^2) sum (E[D*_i | S])^2`. The conditional design withholds
`U_n = (1/n^2) sum (taubar_i - psi_n + b_i - bbar)^2`, not only `Delta_n`. It enters in three places:

- the SE-ratio denominator;
- the bias interval, as a shared shift like `V_T`;
- the coverage jitter.

`b_i` is computable on each refit: `m` is known, and `Q_hat` and `g_hat` come from the refit (the
plan's own frozen-scale line).

The decision rule is declared, so this is not gaming. But running a 14 CPU-h pilot whose S5 is
predicted to fail, and whose fallback is predicted to fail S1 on L2, wastes the pilot. It also
delays the decision that matters.

Fix:

1. Make the `U_n` correction the primary reading for all three readings, replacing
   `Delta_n`-only. The SE ratio is read against `sqrt(s^2 + U_n)`, the bias half-width is
   `1.96 sqrt(s^2/R + U_n)`, and coverage is jittered by `sqrt(U_n)`. `U_n` uses the refit's own
   `b_hat`, averaged over draws. State the order of this approximation: `b_hat` uses the initial
   `Q_hat`, and `b` covaries with `taubar`.
2. Re-derive the ideal pass rate with `U_n`. Add an exact enumeration test to T4: for `g ≠ e`,
   `E[(1/n^2) sum D*_i^2] = V_c + U_n`, with a nonzero `b` witness.
3. Re-predict S1 to S5 from this review's 24 samples, and put the expected outcome to Eric now:
   continuous readings with verdicts are plausible, while binary outcomes at `n = 1000` are expected
   to be readings only. He then chooses before the pilot whether the L2 cell still runs, as a
   confirmation, or is dropped in favour of an `n = 4000` binary cell. That is a goal-level choice.
4. Remove "one false-alarm channel ... small" language. The frozen part is first order in SD units
   for any pipeline whose propensity misses `e` (see m1).

### M1 (major). S2 tests P-ok only where false alarms are structurally impossible

Location: section 6, S2 and pipelines; section 9's claim that P-ok's false-alarm share is reported.

P-ok's propensity learner is the pairwise logistic at `C = 100`
(`_learner_assessment_laws._p_ok`). That is the default library member that wins selection on
every sketch sample (losses in `pmis2_*.jsonl`). It is also the class that holds L1's true `g0`.
So `g_hat ≈ e` for P-ok and `b ≈ 0`, which shuts B1's channel by construction. S2 can then fail
only through second-order or SE effects.

A typical valid pipeline has a flexible propensity (a Super Learner or a booster) that is not the
selected class. That pipeline carries a frozen part of roughly 2 to 2.5 times `rmse(g_hat - e)` in
SD units on these laws, since 0.11 to 0.12 rmse gave 0.21 to 0.28 SD. Its false-alarm rate is
unmeasured, yet the docs would quote "P-ok's false-alarm share" as if it applied.

Fix: add **P-ok2**, P-ok's outcome Super Learner with a propensity that is not the selected class.
For example, a shallow regularized `HistGradientBoostingClassifier`, per `guide/studies.md`
"Design rules". It needs its own direct-simulation entry, and it is held to S2's cap. Report
P-ok's rate as the rate "when your propensity learner is the selected one", and P-ok2's as the
general case. With B1's fix, P-ok2 tests the `U_n` correction on a flexible pipeline.

### M2 (major). The detection evidence is best-case by construction of the laws and the library, and the selection count is overstated

Location: sections 1.1 (table and "8 of 8"), 0, 2.5 ("Selection ...") and 9.

**The laws and library.** L1's propensity was chosen so that "a pairwise-interaction logistic
model represents it" (`plan.md` section 5). The default library contains exactly that model, so
the selected `e` is close to `g0`. On real data `g0` is rarely in a library class, and selection
will pick a smoother or noisier model (spline or HGB). The sketch already shows what happens then:

- cross-fitted HGB `e` on L2 read 0.32, 0.25, 0.51 and 0.20, against an oracle 0.83, 0.48, 0.81 and
  0.71;
- cross-fitted spline `e` on L1 read -0.01, -0.37, 0.48 and -0.29;
- if pairwise is removed, main terms has the next-lowest log loss on every sample (0.507 to 0.515,
  against 0.519 to 0.523 for spline). Selection then lands on P-mis's own class, and the reading
  collapses to about 0 (the "main terms" rows). That is mutation (m2), reached by deleting one
  library member.

**The count.** `draw_law` draws `W` and `A` before the outcome, so L1 and L2 share `(W, A)` for a
seed (the log losses in `pmis2_L1.jsonl` and `pmis2_L2.jsonl` are identical). "Selected in 8 of 8
samples" is 4 distinct data sets.

Fix:

- Correct the count.
- Add a printed stress arm to the pilot: P-mis and P-qg with the library minus pairwise, on 10
  samples per law (cheap; P-mis fits take about 0.04 s).
- Restrict the docs claim to: "on laws whose propensity lies in a library class; with a propensity
  outside every class the reading shrinks toward zero (stress arm: ...)".
- Add to the scope sentence that the reading's sensitivity depends on whether the library can
  represent the real propensity, which the user cannot check.

### M3 (major). When your own propensity learner is selected, the bias verdict passes by construction, which reads as a certification

Location: sections 2.4 (verdict readings, the recovery line "applies no threshold") and 2.5
(selection including "yours"); open questions 6 and 8.

If "yours" wins selection, or the recovery share is near 1, then `b ≈ 0` for every outcome model
(2.3, consequence 1). The bias reading is then inside its band whatever the outcome learner does,
and `passed` is true. A pass that is guaranteed regardless of the outcome model is, in effect, a
verdict that the outcome learner is fine. Principle 3 forbids that.

The scope sentence explains it, but the verdict field still says passed.

Fix:

- When the chosen learner is "yours", or "yours" lies within one paired standard error of the
  chosen log loss, the bias and coverage readings carry no verdict. Their text says why: the
  reading cannot see your outcome model, so read the outcome-only line.
- Print the paired standard error of each log-loss difference in the selection table, since at
  `n = 1000` the differences (about 0.01 to 0.03) are close to their noise.
- Settle open question 6 the same way: places only, with no `passed` (see the questions below).

### M4 (major). For a pipeline whose propensity misses `e`, the SE-ratio reading hides an anticonservative SE that the real law shows

Location: section 2.3 item 3 ("reads high ... stated in the reading"), S6, and section 9's claims.

P-qg's SE ratio is 0.935 (L1) and 0.905 (L2) on the real law. On the reassignment law its mean
readings are 1.016 and 1.005. On the real law, the spread of `b` is part of the sampling variance
that the influence-curve SE misses. The conditional design freezes that spread out of `s`, so the
ratio is pushed back to about 1. A pipeline with a real SE ratio near 0.85 to 0.90 would read about
0.95 here, and look calibrated.

S6 (P-ins) tests only the overfit channel. P-ins's own propensity is also main terms, so its
reading is biased upward too, though 0.577 leaves room.

Fix: B1's `U_n` denominator. Then restate what the SE ratio can see. If the pilot keeps the SE
verdict, also print P-ins's reading with and without `U_n`. Note Advani et al.'s finding (Tables 1
to 3) that EMCS designs replicate variances better than biases, but that a plain nonparametric
bootstrap does as well or better on MSE (sec. 5.1, 5.2). That supports routing the SE question to
X129 tool 2 (the full-refit bootstrap) if S6 fails.

### M5 (major). The pilot's gates have no family pass probability, and two of the three mutation controls cannot fail

Location: section 6 (gates, mutation controls), open question 3.

**Per-gate figures.** I recomputed them, and they match the plan: S1 needs 21 of 30 (CP lower
0.506); power is 0.80 at 0.75 and 0.94 at 0.80. S2 passes with probability 0.94 at 0.03 and 0.81 at
0.05.

**What the plan omits.**

- **S1 on L2.** This review's 12 L2 samples give a rate of 8 of 12 = 0.67 (CP 0.35 to 0.90) without
  B1's correction. At that rate `P(S1)` is about 0.45. With the correction the rate is about 0.17,
  and `P(S1)` is about 0.
- **Family pass probability.** Proceeding needs S1 to S5 on both laws. Even with the L1 gates near
  certain, the product is at most about 0.45 × 0.94² × `P(S5)`². The plan never states it, and
  `guide/studies.md` ("Sizing") asks for designed pass chances to be stated.
- **S3.** It is implied by S1 and S2: a lower bound of at least 0.506 always exceeds an upper bound
  of at most 0.221. It is redundant.
- **The gates were set after the sketch.** The plan says so, which is good. Open question 3 should
  record the numbers seen, and does.

**The controls.** A deliberate-mutation control must be able to fail (`CLAUDE.md`, "Scientific
changes").

- **(m1)** makes the bias exactly 0 by construction, so it cannot fail to fail. As written, it also
  leaves coverage scored against the real truth, so S1 (bias *or* coverage) need not fail under it.
- **(m3)** predicts a move of `sqrt(1 + Delta_n/s^2) - 1`, about 0.4%, from the same refits. It is
  a deterministic code identity, not a statistical control.
- **(m2)** is a real control. The sketch's main-terms rows predict it fails as stated.

Fix:

- State each gate's pass probability under the B1-corrected reading, from this review's samples,
  and state the family product. Drop S3, or keep it labelled as implied.
- Move (m3) into T4, as an exact equality.
- Restate (m1) as a unit-level wiring check, not a pilot control.
- Add a control that can fail in the pilot: **(m4)**, an in-sample (leaking) `e` for P-ok on L1.
  The plan's 2.5 argument predicts a systematic over-read for every pipeline (in-sample boosting
  gave 1.5 to 4.6 against 1.62 for P-mis), and P-ok should then fail S2. The control fails as
  stated only if the leak is real at `n = 1000`. Declare the predicted direction now.

### m1 (minor). Consequence 1's "second-order remainder" overstates

Location: section 2.3 item 1, and the docs claim in section 9.

`||Q* - m||` is `O(sigma)`, not small, because `m_ai` contains each row's own noise. So
`||g_hat - e|| ||Q* - m||` is not a second-order term. Write `delta = E[g_hat | S] - e`. The correct
split is:

- a product with the *surface* misfit, `mean delta (mu - Q)/g`, which is second order;
- the frozen term, whose size in SD units is first order in `||delta||`.

For a correctly specified parametric `g_hat`, `delta = O(1/n)` and the frozen term vanishes. For a
flexible `g_hat`, `delta` is its smoothing bias, which is not negligible at `n = 1000`.

Fix: reword consequence 1 accordingly. "Conditionally unbiased whatever its outcome model" holds
only for `E[g_hat | S] = e`, so the docs must not state it more widely.

### m2 (minor). The identities and readings are claimed for ATT, ATC, RR and OR, but are not derived or tested there

Location: sections 2.2, 2.3 item 5, and 10 (T1, T2); open question 2.

- **ATT and ATC.** The influence function has a random denominator `mean A~`, and the truth uses
  expected weights `e_i`. (I1) for the ATT needs its own derivation, including the `A~(taubar -
  psi)/p` term, and its own `Delta`/`U_n`.
- **RR and OR.** These read the log scale through the delta method, so (I2) holds only to first
  order there, not "exactly".
- **The pilot.** It reads the ATE alone.

Fix: ship the ATE and the arm levels in A3. Refuse the ATT, ATC, RR and OR (with
`IMPLEMENTATION_GAP` and a reason) until (I1) is derived for them, T2 enumerates them, and a pilot
cell reads one. Alternatively, derive and test them now and say the pilot does not read them.

### m3 (minor). The binary imputation makes the generated CATE propensity-shaped, and P-ok has not been run on it

Location: sections 2.1 item 4, 2.5, 2.6 and 7.

With `P1 >= P0`, the generated CATE is
`g0(W) m1(W)(1 - P0/P1) + (1 - g0(W))(1 - m0(W)) u`. Its heterogeneity follows `g0`, not the real
effect modification. That is the same kind of propensity-shaped surface that section 2.5 rejects
for the observed-outcome null.

It does no harm when `g_hat ≈ e`. But a binary pipeline's effect-modification misfit is read
against this CATE. P-qg's surface share on L2 was small here (mean -0.03 SD). P-ok on the binary
imputation remains unsketched (this review ran only P-mis and P-qg).

Fix: state the generated binary CATE in section 2.1 and in the scope list (item 3). Have the pilot
smoke print P-ok's L2 readings under the binary imputation first.

### m4 (minor). The headline figures describe a construction the plan does not ship

Location: section 0's second and third bullets, and section 1.1's table.

The figures 1.49 SD on L1, 0.47 on L2, "7 of 8" and "selected 8 of 8" come from the
observed-outcome-plus-1.25 construction (L1) and the null (L2), not the shipped imputation. The
sketch's imputed L1 figure was 1.08, on 4 samples.

Fix: lead with the shipped construction. This review's 12-sample figures are L1 1.37 SD, 12 of 12;
L2 0.42 SD, 8 of 12, before B1's correction; and 11 of 12 and 2 of 12 after it. Label the
outcome-kept rows as a diagnostic.

### m5 (minor). Advani et al.'s critique applies to the reassignment design itself, not only to the placebo row

Location: sections 2.5 ("A constant reference effect"), 2.6 and 3 (placebo row); the docs claim.

Read first-hand, the two mechanisms of Advani et al. sec. 3.2 both apply here:

- **Sec. 3.2.2, p. 13.** The placebo "removes the misspecification issue ... caused by the
  non-parallel potential outcome equations". The constant-effect imputation makes the two generated
  surfaces exactly parallel (CATE equal to `tau_hat`). That is the same mechanism, and the plan
  partly acknowledges it.
- **Sec. 3.2.1, eq. (11), p. 12.** The placebo "fails to replicate the variance of the treatment
  outcomes". Here the two arms share one deviation (`nu_0 = nu_1`), so
  `Var(Y~(1) | W) = Var(Y~(0) | W)`. Arm-specific noise is averaged rather than dropped, and the
  potential outcomes are perfectly correlated within a unit.

L1 and L2 have equal arm variances, so the pilot cannot see the second effect.

Fix: add "arm-specific noise and its correlation are not kept" to section 2.6's list and the scope
sentence. Cite sec. 3.2.1 and 3.2.2 for the reassignment design itself.

### m6 (minor). The reference effect and its refusal

Location: sections 2.1 item 3, 5 and 7.

The plan specifies a cross-fitted AIPW. The sketch (`pilot3.tau_hat`) used a T-learner plug-in
mean, so the sketch's imputed P-ok and P-mis rows are not the shipped construction (this review's
run uses the AIPW). Separately, "binary outcome with a reference arm mean of 0 or 1" is refused as
`INVALID_DECLARATION`. That value is estimated from data, not declared by the user.

Fix: note the sketch difference, and use a data-condition refusal reason. Also guard an AIPW
estimate outside `(0, 1)`, which a cross-fitted AIPW of a binary mean can produce at small
prevalence.

### m7 (minor). Sources

Location: section 12.

Section 12 cites Advani et al. "through a fetched summary". The paper is now read first-hand, and
the entry below replaces that one. Sec. 2.1, 3.2.1, 3.2.2 and 5.1 are confirmed as the plan states
them. The plan omits three points that bear on this design:

- sec. 1 and 6: a bootstrap is at least as good for MSE and variance;
- sec. 5.3: bias selection is still no better than random when unconfoundedness holds by
  construction;
- sec. 4.2's third approach: the authors build their known-truth population by imputing each
  missing potential outcome (4-nearest-neighbour matching) and assigning treatment from an
  estimated propensity with a logistic perturbation. That is close to the reassignment design, and
  they use it as a ground truth, not as an EMCS.

The plan's other "unread" entries stay unread. Its derivations do not rest on them.

### Nits

- **N1.** `pilot.py` seeds draws with `hash(kind) % 1000`, which changes with `PYTHONHASHSEED`, so
  `pmis_L1` and `pmis_L2` cannot be reproduced. Use a fixed index, as `pilot2.py` does.
- **N2.** The sketch clips `e` to (0.025, 0.975). The shipped tool uses the fit's `g` bounds, or
  `PLASMODE_G_BOUNDS = (0.01, 0.99)`, which put more mass at extreme weights. The pilot should use
  the shipped clip.
- **N3.** Pin BLAS and OpenMP threads to 1 in `run.py` when 4 jobs run in parallel. Unpinned, my
  smoke ran about 50 times slower. With threads pinned:
  - P-mis and P-qg take 0.035 to 0.1 s per fit, depending on load;
  - selection plus reference takes 3.5 s per sample, against the plan's 0.8 CPU-h for 220 samples,
    which is conservative;
  - the sketch's P-ok took 0.85 s per fit on L1 (85 s per 100), not 1.5 s.

  So the 14 CPU-h estimate is conservative.
- **N4.** Section 2.4 cites "0.927 at `V_T = 0`" as the ideal pass rate. With `U_n` (B1) it must be
  recomputed. Say so in place of "with the `Delta_n` jitter".
- **N5.** Section 3's bootstrap row says subsampling shrinks the signal and the frozen term "by the
  same factor". In SD units the frozen term is scale-free (B1), so subsampling changes neither
  ratio. The conclusion stands.

## Answers to the review brief's seven points, in brief

1. The identities are exact. "Unbiased whatever the outcome model" needs `E[g_hat | S] = e` (m1).
2. The readings are conditional on `(W, Y)`. The SE and coverage are calibrated against the
   superpopulation only once `U_n`, not just `Delta_n`, is added back. Without it, the bias
   interval is overconfident (B1) and the SE ratio is flattered (M4) for every pipeline whose
   propensity misses `e`. The `Delta_n` claim itself is right.
3. The frozen term is the false-alarm channel, and it is not rare: 5 of 24 for P-qg (B1). P-qg is
   a valid control: its real-law entry holds. S2 cannot see the channel (M1).
4. The design keeps P-mis's error on these laws because the library holds `g0`'s class. In general
   it keeps the error only where the library represents the real propensity (M2).
5. The constant effect keeps `psi_n` exact and costs a valid pipeline nothing when `g_hat ≈ e`.
   For a correct-outcome, wrong-propensity pipeline it adds a residue term, small on these laws
   (P-qg's mean surface part 0.05 and -0.03 SD). It also erases heterogeneity, which is Advani
   sec. 3.2.2 (m5). The binary case makes the CATE propensity-shaped (m3).
6. Gates, power, controls and CPU: see M5 and N3.
7. Refusals, API and docs: see M3, m2 and m6, and the scope additions under M2 and m5.

## The plan's nine open questions

| # | question | kind | view |
| --- | --- | --- | --- |
| 1 | Effect default (constant or `cate`) | design call, with a declared rule | Keep the plan's rule. Add P-qg to the `cate` arm, because a fitted CATE changes the residue that P-qg sees. |
| 2 | Targets in A3 | changes what users get | Eric decides. Recommend ATE and arm levels only until m2's derivations and tests exist. |
| 3 | Gate levels | design call, but set after seeing data | Re-declare after B1, with per-gate and family pass probabilities (M5). Eric needs to see only the predicted outcome. |
| 4 | S5 fallback | **changes the goal** | Overtaken by B1: make `U_n` primary. What remains for Eric is "binary at `n = 1000`: readings only, withdrawn, or a later `n = 4000` cell". Ask before the pilot. |
| 5 | Name | pure design call | `reassignment` is fine. |
| 6 | Verdict field | **changes the goal** (principle 3) | Places only, no `passed`, or at least no verdict when the reading is structurally blind (M3). Eric's call. |
| 7 | Study size at `n = 4000` | budget and design call | `O = 40` for P-ok, unless the B1 rework moves the false-alarm cap's power. Recompute after the pilot. |
| 8 | Library | design call with goal consequences | Keep discrete selection and keep "yours", which makes M3's blind case visible. Add M2's stress arm. A convex Super Learner would smooth `e` and weaken detection. |
| 9 | Parts B to D | **changes scope** | Confirm with Eric that A3 covers point binary arms. The frozen-term issue (B1) carries over to any outcome-kept extension, so B, C and D inherit `U_n`. |

## Remediation summary

| finding | fix before the pilot is declared |
| --- | --- |
| B1 | `U_n` in all three readings; T4 enumeration with `g ≠ e`; re-predicted gates; binary outcome to Eric |
| M1 | P-ok2 with a non-selected propensity, under S2's cap |
| M2 | correct "8 of 8"; stress arm without pairwise; restricted docs and scope claim |
| M3 | no verdict when "yours" is selected or tied; log-loss SEs |
| M4 | covered by B1; restated SE claim; bootstrap route if S6 fails |
| M5 | pass probabilities; drop S3; (m3) to T4; (m1) restated; (m4) leak control |
| m1 to m7, N1 to N5 | as stated |

## Sources entry draft (for `sources.md`)

**Advani, A., Kitagawa, T. and Słoczyński, T., "Mostly Harmless Simulations? Using Monte Carlo
Studies for Estimator Selection", arXiv:1809.09527v2 [econ.EM], 17 April 2019** (title-page note:
"This version: April 4, 2019"; previously "... On the Internal Validity of Empirical Monte Carlo
Studies"). The supplementary appendix is cited as forthcoming in the *Journal of Applied
Econometrics*; the published locators were not verified. Read first-hand from the arXiv PDF
(33 pages), 2026-12-02, cloud, X130 A3 review 1.

- **Sec. 1 (pp. 2 to 5).** Placebo and structured empirical Monte Carlo studies (EMCS) are "worse
  than random at selecting estimators which minimise absolute bias", better for MSE, and "a simple
  bootstrap is at least as good and often better". A more fruitful path is sensitivity to
  simulation parameters, such as `n` and heteroskedasticity (pp. 4 to 5).
- **Sec. 2.1 (p. 5), the placebo design (Huber et al. 2013).** `(X_i, Y_i)` are resampled with
  replacement from the control observations. A propensity is estimated (for example, a logit), and
  placebo treatment is `D_i = 1[pi + lambda X_i phi_hat + eps_i > 0]`, eqs. (1) and (2). The true
  effect is zero.
- **Sec. 2.2 (p. 6), the structured design (Busso et al. 2014).** A parametric approximation of
  the joint law is built, conditional on treatment status.
- **Sec. 3.1 (pp. 6 to 9).** Bivariate Gaussian estimators. EMCS selection is valid
  (`Pr(j0_hat = j0) = 1`) when the biases and the variance ordering are replicated (Scenario 1,
  eq. 5). It fails if the variance ordering is wrong (Scenario 2) or a misspecification bias is not
  replicated (Scenario 3).
- **Sec. 3.2.1 (pp. 10 to 13).** With heteroskedastic potential outcomes (`c ≠ 1`), the placebo
  "fails to replicate the variance of the treatment outcomes" (eq. 11). EMCS then picks OLS over an
  efficient semiparametric estimator: placebo 1.9% correct, structured 3.0% (p. 13).
- **Sec. 3.2.2 (pp. 13 to 14).** With non-parallel outcome equations (eq. 12), the placebo
  "removes the misspecification issue of the OLS estimator", and "the simulated distribution ...
  fails to replicate the bias". The same holds for a structured DGP that is additive in `D`:
  placebo 2.3% correct, structured 0.2%.
- **Sec. 4.2 (pp. 16 to 17).** The NSW–CPS data are treated as a finite population, with 1,000
  samples of 100 treated and 1,900 comparison units. There are three truths: the experimental
  $1,794, the NSW controls (true zero), and a constructed population with unconfoundedness by
  design. That population imputes the missing potential outcomes by 4-nearest-neighbour matching
  and assigns treatment to the top quarter of a logistic-perturbed estimated propensity, with ATT
  truth `Pr(D=1)^{-1} E[e(x)(Y(1) - Y(0))]`.
- **Sec. 4.4 (p. 18).** The placebo is run with `lambda = 1` and a logit propensity, as in Huber et
  al.
- **Sec. 5.1, Table 1 (p. 21).** Absolute-bias average regret is 3,067% (placebo) and 3,766%
  (structured), against random 1,184% and bootstrap 1,000%. Kendall's tau is -0.214 and -0.372.
  For MSE, regret is 18.2% and 16.3%, against bootstrap 7.9% and random 141.9%. For variance,
  Kendall's tau is 0.767 and 0.812, against bootstrap 0.883.
- **Sec. 5.2, Table 2 (p. 23).** With a true zero, the same pattern holds: bias Kendall's tau is
  -0.274 and -0.466.
- **Sec. 5.3, Table 3 (p. 24).** With unconfoundedness by construction, bias selection is about
  random (Kendall's tau -0.003 and 0.057), and MSE is better than random.
- **Sec. 6 (pp. 24 to 25).** "No silver bullet". Use a range of estimators, and see Schuler et al.
  (2017) on synth-validation.
- **Appendix A.** Derivations of (8) to (10): the ATT semiparametric efficiency bound, and OLS's
  asymptotic variance under a linear-probability propensity.

What A3 takes from it:

- The reassignment design is a generalized placebo design. It keeps the treated rows (answering
  the dropping part of sec. 3.2.1), but its constant effect gives parallel surfaces (sec. 3.2.2
  applies) and its shared row deviation equalizes arm variances (the sec. 3.2.1 mechanism, in
  another form).
- Their EMCS-validity criterion is taken over repeated original samples, which matches A3's pilot
  over `O` samples. S4 is Scenario 1's "replicate the bias" condition, read as a fraction.
- Their variance results favour the bootstrap over EMCS for the SE question (M4).

## Remediation (rev A3-2, 2026-12-02)

Each finding is adopted, adopted in part, or rebutted with evidence, in `plan-A3.md` rev A3-2. The
new checks behind it are in `a3-sketch/rev2/` (plan section 7.2, about 34 CPU-minutes).

| finding | disposition | where in A3-2, and the evidence |
| --- | --- | --- |
| B1 | Adopted | `U_n` is used in all three readings: bias half-width `1.96 sqrt(s^2/R + U_n)`, SE ratio against `sqrt(s^2 + U_n)`, and coverage jittered by `sqrt(U_n)` (2.3, items 3 and 4; 2.4). The plan gives the derivation, the order of the approximation (draw-averaged `gbar`, initial `Qbar`, one-sample plug-in), and the bias interval's conservatism, `Delta_n + 2 Cov_n/n` (0 for continuous outcomes). The "one false-alarm channel ... small" language is removed. T4 enumerates `V_c + U_n` with `g ≠ e`. The gates were re-predicted (section 6), and the binary question went to Eric, who chose readings only. With refit-based `U_n`, P-qg's confident fails fell from 4 of 12 to 0 of 12 (section 7.2). |
| M1 | Adopted | P-ok2: P-ok's outcome Super Learner with a shallow booster as its propensity, never within one paired SE of the selected class. It enters by direct simulation at `R = 2000` per law, and G2 caps it at 2 of 30. On 3 L1 samples at `R = 100`: 0 confident fails, `U_n/s^2` 0.02 to 0.05. P-ok runs only as a printed M3 check. |
| M2 | Adopted | The count is corrected to 4 distinct data sets (1.1, 7.1). L1 and L2 get disjoint seed blocks in the pilot. A stress arm without the pairwise member is printed. In section 7.2 it chose main terms 6 of 6 times (18 of 20 in a selection-only check), and P-mis read -0.02 to 0.07 SD on L1. The docs claim is narrowed to laws whose propensity lies in a library class (section 9), and the scope sentence now names the library dependence (2.6). |
| M3 | Adopted | No bias or coverage verdict when "yours" is chosen or within one paired SE (2.4). The selection table prints paired SEs, and `PropensitySelection.yours_tied` records the rule. Consequence: P-ok never carries a verdict, so P-ok2 is the false-alarm witness. Open item 1 (plan section 11) adds a related finding: under `U_n`, an inside bias reading needs `U_n/s^2 < 0.0079`, which in practice is the blind case. |
| M4 | Adopted | The SE ratio is read against `sqrt(s^2 + U_n)`. P-qg read 0.968 (L1) and 0.955 (L2), against 1.008 and 0.985 plain and a real-law 0.935 and 0.905, so a gap of 0.03 to 0.05 remains. S6 now also requires P-ok2's and P-qg's SE-ratio counts within the caps. P-ins is printed with and without `U_n`. If S6 fails, the SE ratio is a reading, routed to X129 tool 2 (Advani et al. sec. 5.1). |
| M5 | Adopted, except one control rebutted | The gates are G1 to G4 on L1, with S6 outside the family, and S3 is dropped as implied. Each gate's pass probability and the family's are stated: 0.90 at assumed rates, 0.63 pessimistic, and 0.44 predictive from the evidence (driven by P-ok2's 0 of 3). The controls that can fail are (c1), main-terms `e`, which must fail G1 and G4, and (c2), `U_n` removed, which must exceed G3's cap (P = 0.98 at the measured plain rate of 0.17). (m3) moved to T4, and (m1) to T8 as wiring. **Rebutted: the P-ok leak control with a predicted over-read.** Under the imputed construction the leak's systematic term is `kappa Cov(g0(1 - g0), taubar0)`, with no fixed sign (plan 2.5). A3-1's sign argument was for the outcome-kept construction. Measured with P-qg and in-sample boosting: L1 read -0.70, +0.67, -0.23 and -0.58, and L2 read 0.04, -0.32, -0.47 and -0.31, with 0 of 8 confident with `U_n`. A must-fail control cannot be declared. Instead the leak arm (P-qg and P-ok, 10 samples) is printed with a declared prediction, and T3 carries the exact witness on a law with nonzero covariance. |
| m1 | Adopted | Consequence 1 is reworded with `delta = E[g_hat | S] - e`. The plan separates the second-order surface product from the frozen term, which is first order in SD units (2.3). |
| m2 | Adopted, with the second option | Following the thread's Q2 decision, the ATT, ATC, levels, RR and OR are derived (2.3, items 5 and 6). (I1) and (I2) are exact for the levels and the ATE. For the ATT and ATC the estimating equation is exact and the ratio is first order. RR and OR are first order. T1 and T2 enumerate them, and the pilot prints the ATT and `E Y(1)`. The docs say which kinds rest on derivation only. |
| m3 | Adopted | The binary CATE formula is in 2.1, item 4, and in 2.6, item 3, and the scope sentence names it. P-ok on L2 under the binary imputation (2 samples): bias -0.01 and 0.09, no confident fail. The pilot prints P-ok and P-ok2 on L2. |
| m4 | Adopted | Section 0 leads with the shipped construction (review 1's 12 samples, plus 7.2). The outcome-kept rows are labelled diagnostic in 1.1 and 7.1. |
| m5 | Adopted | Arm-specific noise and its correlation are not kept, in 2.5, 2.6 item 4 and the scope sentence. Advani et al. sec. 3.2.1 and 3.2.2 are cited for the reassignment design itself, and in the placebo row of section 3. |
| m6 | Adopted in part | The sketch's T-learner reference is noted (2.1, 7.1). An AIPW arm mean outside `(0, 1)` falls back to the cross-fitted plug-in, and if that is also at 0 or 1 the fit is refused. **Rebutted: a data-condition refusal reason.** `RefusalReason` (`src/cleverly/_refusal.py`) has no such member. `INVALID_DECLARATION` covers a fit that "cannot run on the declared sample or design", and the refusal text names the sample. Adding a reason is outside A3. |
| m7 | Adopted | The Advani et al. entry is `sources.md` [12], from this review's draft. The plan cites sec. 1, 2.1, 3.2.1, 3.2.2, 4.2, 4.4, 5.1 to 5.3 and 6 (section 12). |
| N1 | Adopted | `pilot.py`'s seeds are stated as irreproducible (7.1). The pilot uses fixed indices. |
| N2 | Adopted | The pilot uses the shipped clip. Section 7.2 used 0.0229. |
| N3 | Adopted | Threads are pinned to 1. The CPU estimate uses the measured timings (section 6). |
| N4 | Adopted | The ideal pass rate is recomputed at the measured `U_n`. 0.927 holds at `U_n = 0`, and the rate is 0 once `U_n/s^2 >= 0.0079` (2.4). |
| N5 | Adopted | The bootstrap row now says the frozen term is scale-free in SD units, so subsampling changes neither ratio (section 3). |
| Q1 to Q9 | As the thread decided, or as review 1 advised | Q4: readings only for binary outcomes (Eric, option A), with binary detection measured at `n = 1000` and `4000`. Q2: levels, ATE, ATT, ATC, RR and OR. Q6: `passed` only where a verdict exists. Q9: point binary treatments only. Q1, Q3, Q5, Q7 and Q8 follow this review's table (plan section 11). |

| M3 (rev A3-3 update) | Withholding rule replaced by a note: with `passed` never True, withholding no longer prevents a false certification and would only hide a real fail | plan-A3.md rev A3-3 changelog |
