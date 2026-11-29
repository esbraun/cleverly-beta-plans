# X81 plan review 3

**Verdict: amend then implement.**

Read: `rows/X81/plan.md` rev 3 at plans `4491d63d`, with `git diff cd0f5ba 4491d63d --
rows/X81/plan.md`, review 2 (`rows/X81/plan-review-2.md`) and its remediation table,
`rows/X81/sources.md` (Lemma 2 as printed) and `guide/studies.md` ("Red cells", "Sizing"). Code at
cleverly-tmle `197a7f5c`. Only the sections the remediation touched were re-reviewed (Summary,
2.3, 2.4, 3.4, 4.3, 4.4, 5 intro, 5.1, 5.3, 7, 8 item 3, 9). Eric's Q1 decision (2026-11-29) and
the findings of reviews 1 and 2 that were judged fixed are not re-raised.

Counts: blocker 0, major 1, minor 2, nit 1.

Scripts this review adds are in `rows/X81/proto/`: `review3_readings.py`,
`review3_pilot_noise.py`, `review3_heterogeneity.py`. Each command below was run from
`/home/user/cleverly-tmle` with `.venv/bin/python`.

## Review 2 findings

| finding | fix verdict | note |
| --- | --- | --- |
| 1 (major) red-row reading looser than the guide | right and complete | The calibration, bias and control bullets copy the gate's `RED_READING` (`canonical_adaptive_iptw.py:972-997`). The consequence is stated correctly: at R = 29,200 a red SE-ratio row reads beyond 1.058 or 0.942, and a coverage-only red cannot be finite-sample either (the coverage half-width is 0.0033, so an interval that contains 0.95 lies inside [0.92, 0.98] and the row is not red). The "expected reading" bullet moves no verdict |
| 2 (minor) pilot tolerance ±0.02 | right in form; it now makes the study fragile | The always-rerun step and the defect trigger at ±0.01 are what review 2 asked for, and they are declared before the run (5.1, 8 item 3). Under the shared rule, whose R sits near its ceiling, the rerun turns the pilot's pure noise into a stop about one time in four (new finding 1). The rerun also does not rerun the duplicate check (new finding 2) |
| 3 (minor) 2.4 covers only the $g$ factor | right; one step is stated too strongly | The nesting step is correct for WP302's $\bar Q^r_{0,n} = E_0(Y \mid A{=}1, \bar g_0, \bar g_n)$, the $1/\delta^2$ Lipschitz step is correct, and the two-arm condition on $g(1 \mid W)$ matches `_nuisance.py:303-313`. Step 2 bounds the reduced regression's *target*, not the learner's error on the clipped index, and step 4 puts the empirical-process term $R_{3,n}$ under "norm-product" (new finding 3) |
| 4 (minor) 5.3 claimed the cells measured touching pairs | right and complete | 2.4 "Intervals", 3.4, 4.4 item 4, 5.3 (c) and the section 7 PR 4 row all say the cells measured inert bounds and the touching case rests on the derivation and the 4.4 item 4 identity. `positivity.py:1610` holds the canned grid (0.05, 0.1, 0.2 included) |
| 5 (minor) seeded reduced learner | right and complete | `resolve_learner` ends in `seed_unset(spec, random_state)` (`learners/super_learner.py:822-860`), which keeps an explicit seed and seeds only an unset one. An unseeded `RandomForestRegressor()` therefore takes the base `random_state` through `_reduced_learner` (`iptw.py:1520-1524`), and the "differs from the draw-seeded fit" leg can fail as intended |
| 6 (minor) sizing rule is a variant | right as a choice; reproduced | `replicates_from_pilot(x, 2000)` is called correctly (20 arms, the screen, `OFF_MEAN`, $\tau = \max$(`tau_upper`, `tau_from_pilot`)), and every number reproduces (Checks). The duplicate check is sound as a veto. But the plan says "the rule cannot express that structure" without considering the module's own rule for distinct settings, `per_arm_replicates`. That rule, and the 7-arm pooled rule, both give no R at the 2,000-draw input (new finding 1) |
| 7 (minor) Q1 option (ii) unspecified | moot | Eric decided Q1 for option (i); 9 records the decision. The remediation table describes option (ii) text that rev 3 no longer carries, which is harmless |
| nit 1 (0.95 at 6,400) | fixed | The sentence went with the variant |
| nit 2 (seed anchor) | fixed | `_repeat_draws` starts at `tmle.py:5822`; 5852-5861 is its seed rule, and 3737-3764 the per-draw loop |

## Checks

**5.1: the declared rule reproduces.**

```
$ .venv/bin/python /home/user/cleverly-beta-plans/rows/X81/proto/repeats_sizing.py
readings: min 0.9695 max 1.0246; bootstrap SD 0.0149-0.0174 (model sigma_P 0.0169)
per-arm screen: half-width 0.0535, max |x - 1| 0.0305, all inside: True
OFF_MEAN: |mean - 1| = 0.0019 against 0.015; suspect: False
tau used 0.0184 (tau_upper(2000, 20) 0.0098, tau_from_pilot 0.0184)
shared rule over the 20 rows: R = 29200, per-cell 0.9975, family 0.9507
  smallest_replicates(mean, 2000,  4) at the agreeing-arms tau: 17600
  smallest_replicates(mean, 2000,  7) at the agreeing-arms tau: 8400
  smallest_replicates(mean, 2000,  9) at the agreeing-arms tau: 7200
  smallest_replicates(mean, 2000, 20) at the agreeing-arms tau: 6000
pairs with correlation > 0.98: 26; distinct cells 7; largest spread inside one 0.0024; largest correlation across 0.647
  the rule over the 7 distinct cells as exchangeable arms: R = None, tau 0.0274, family at R_MAX 0.7841
check (correlation kept, 7 cells, tau 0.0300, readings conditioned on): family at R=29200 0.9766, min cell 0.9865; first reaches 0.95 at 16800; at 8400 0.8513
expected red calibration rows at R=29200: 0.051; P(at least one) 0.049
coverage leg at R=29200: min cell pass 0.9977
99% half-width of an SE ratio at R=29200: 0.0117; a red row reads above 1.0583 or below 0.9417, so its interval cannot contain 1
```

Call: `replicates_from_pilot` gets the 20 readings and `pilot=2000`. It screens each arm at
$2.576\,\sigma_P + 0.01 = 0.0535$, pools the screened arms, takes $\tau$ as the larger of the two
bounds, and sets `suspect` from `OFF_MEAN` or a missing R (`mtp_study_tools.py`,
`replicates_from_pilot`). The script prints all three. No finding.

Duplicate check: sound as a veto. The prior $\mathbf{1}\mathbf{1}^\top + \tau^2 I$ is a flat
common mean plus one departure per distinct cell. $\tau = 0.030$ is the 80% bound under the
correlated noise. The future reading's noise is the bootstrap covariance scaled by $2000/R$, and
the interval half-width uses the bootstrap SD that the verdict will use. Two limits, neither a
finding. It reads one member per group (the farthest from 1), and the members' future
difference has an SD of about 0.001. It shrinks each reading toward the common mean by about
$\tau^2/(\tau^2 + \sigma_P^2) \approx 0.76$, which is what lets it pass where the unshrunk rules
fail (finding 1).

**Budget.** $29{,}200 \times 7.26 / 3600 = 58.9$; with 0.8 (pilot), 0.77, 1.30 and 0.46 the
total is 62.2 CPU-h, and $1.5 \times 62.2 = 93.3$, declared as 94. The four shards of 7,300 cost
14.7 CPU-h each, and the heaviest is 17.3 with the small scenes. Re-timed with one thread:

```
$ OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 .venv/bin/python /home/user/cleverly-beta-plans/rows/X81/proto/review2_timing.py
targeted  arms    wall 1.47s cpu 1.47s threads=1
targeted  regimes wall 2.17s cpu 2.04s threads=1
one_step  arms    wall 1.52s cpu 1.51s threads=1
one_step  regimes wall 2.00s cpu 1.99s threads=1
```

That is 7.16 s wall per draw (7.01 s of CPU), within 2% of the declared 7.26 s. No finding.

**The pilot rule** (R is the larger of 29,200 and the rerun's R; no R, a failed screen or a
failed `OFF_MEAN` returns the plan to review). It is declared before the run (5.1 items 1-3,
8 item 3). It never lowers R, and nobody picks an R by hand. That is sound in form. Its operating
characteristics are the problem (finding 1).

**2.4 derivation.**

- *Nesting.* WP302 defines $\bar Q^r_{0,n} = E_0(Y \mid A{=}1, \bar g_0, \bar g_n)$
  (`sources.md`, Theorem 1). $\operatorname{clip} g_n$ is a measurable function of $g_n$, so
  $\sigma(g_0) \subset \sigma(g_0, \operatorname{clip} g_n) \subset \sigma(g_0, g_n)$. $\bar
  Q^r_0$ is $\sigma(g_0)$-measurable, so the tower property gives $E_0(Y \mid A{=}1, g_0,
  \operatorname{clip} g_n) - \bar Q^r_0 = E[\bar Q^r_{0,n} - \bar Q^r_0 \mid A{=}1, g_0,
  \operatorname{clip} g_n]$. Conditional expectation is an $L_2$ contraction, so the inequality
  holds in $L_2(P_0 \mid A{=}1)$, and positivity carries it to $L_2(P_0)$ at a constant. The step
  is correct for the target (finding 3 is about the estimation error).
- *Lipschitz.* $\lvert 1/a - 1/b \rvert = \lvert a - b \rvert/(ab) \le \lvert a - b
  \rvert/\delta^2$ for $a, b \ge \delta$, and $g_0 \ge \delta$ under "does not clip". Then
  $H^r_n - H^r_0 = (\bar Q^r_n - \bar Q^r_0)/g_n + \bar Q^r_0 (g_0 - g_n)/(g_n g_0)$ gives the
  stated bound, with a constant that needs $\bar Q^r_0$ bounded (bounded $Y$). Correct.
- *Two arms.* `Propensity.truncate` clips column 1 and sets column 0 to $1 - $ that
  (`_nuisance.py:303-311`). With more arms it clips every column (`_nuisance.py:312-313`). So the
  condition is on $g_0(1 \mid W)$, arm 0's factor lies in $[1-u, 1-l]$, and $\delta = \min(l, 1-u)$.
  `_moved_known_count` reads the same mask, so the admitted known pairs are exactly those that
  satisfy it. Correct.

**New code anchors.** I opened each: `_nuisance.py:303-311` and `312-313`; `tmle.py:5852-5861`
(inside `_repeat_draws`, 5822) and `3737-3764`; `positivity.py:1610`;
`learners/super_learner.py:817-860`; `canonical_adaptive_iptw.py:975-1000` (`RED_READING`,
972-997). All are correct. One cites a docstring for a code branch (nit 1).

## New findings

### 1. major: `adaptive-iptw-repeats` stops before its declaration about one time in four under H2, and R = 29,200 rests on duplicate dilution

Evidence. The rule's R sits near its ceiling: a uniform shift of the readings moves it from
29,200 to 34,400 at +0.0025, and to none at +0.005.

```
$ .venv/bin/python /home/user/cleverly-beta-plans/rows/X81/proto/review3_readings.py
ate__known_arms__correctly_specified          se_ratio 1.0240 cover 0.9525
ey0__known_arms__correctly_specified          se_ratio 0.9876 cover 0.9445
ey1__known_arms__correctly_specified          se_ratio 1.0176 cover 0.9510
ey_s__one_step_known_regimes__correctly_specified se_ratio 0.9695 cover 0.9420
or__one_step_known_arms__correctly_specified  se_ratio 1.0246 cover 0.9550
(abridged: 5 of 20 rows)
shift +0.0000: replicates_from_pilot R=29200 tau=0.0184; per_arm_replicates(20) R=None family=0.7608 min cell 0.9569
shift +0.0025: replicates_from_pilot R=34400 tau=0.0184; per_arm_replicates(20) R=None family=0.7436 min cell 0.9685
shift +0.0050: replicates_from_pilot R=None tau=0.0184; per_arm_replicates(20) R=None family=0.7039 min cell 0.9618
shift -0.0050: replicates_from_pilot R=30800 tau=0.0184; per_arm_replicates(20) R=None family=0.7268 min cell 0.9232
```

The pilot's $d_j$ is noise under H2. From review 2's paired measurements (`sd(psi5-psi1)` 0.029
SE, `sd(se5/se1)` 0.005), a paired SE-ratio difference over 400 frames has an SD of 0.0015
around a true shift of about 0. Feeding that noise into the declared rerun, with $d_j$ shared
inside each of the 7 duplicate groups:

```
$ .venv/bin/python /home/user/cleverly-beta-plans/rows/X81/proto/review3_pilot_noise.py
paired d at 400 frames: mean -0.00039 sd 0.00150
groups 7 {'ate': 6, 'ate_d': 2, 'ate_s': 2, 'ey0': 4, 'ey1': 2, 'ey_d': 2, 'ey_s': 2}
d sd 0.0015 mean +0.0003: P(no R) 0.230; R quartiles [21400, 25600, 30700]; P(R>29200) 0.245
d sd 0.0030 mean +0.0003: P(no R) 0.440; R quartiles [16300, 21600, 28800]; P(R>29200) 0.125
d sd 0.0015 mean +0.0000: P(no R) 0.225; R quartiles [22000, 27600, 33400]; P(R>29200) 0.335
```

(200 simulated pilots each.) So, with no defect present, step 3 of 5.1 returns the plan to review
with probability about 0.23. If the paired SD is twice review 2's 16-frame estimate, the
probability is 0.44. That is the X125 outcome by design.

Why the rule is at its edge. The 20 rows are 7 distinct estimands, and 13 duplicates dilute
`tau_from_pilot` to 0.0184 (the 7 distinct cells give 0.0274; the plan says so). The two rules
that take the cells' heterogeneity without shrinkage both give no R at the 2,000-draw input. One
is the 7-arm pooled rule (family 0.784 at 40,000). The other is the module's own rule for
distinct settings, `per_arm_replicates`, whose docstring names exactly this case ("cells that
are different settings … have different true ratios"). It is used where the pooled rule gives no
R (`tests/unit/test_learned_rule_learners_design.py:203-216`).

```
$ .venv/bin/python /home/user/cleverly-beta-plans/rows/X81/proto/review3_heterogeneity.py
GLS mean 0.9920; heterogeneity Q 12.84 on 6 df, p = 0.0457
ey1__known_arms - ey0__known_arms: +0.0300, bootstrap SE 0.0234, z 1.28
ate__known_arms - ey_s__known_regimes: +0.0528, bootstrap SE 0.0218, z 2.43
ate_s__known_regimes - ey_s__known_regimes: +0.0492, bootstrap SE 0.0188, z 2.61
per_arm_replicates over 7 distinct cells: R None, family 0.9129, min cell 0.9651
  same readings at a pilot of 2000: R None, family 0.9129
  same readings at a pilot of 4000: R 16800, family 0.9505
  same readings at a pilot of 6000: R 12000, family 0.9533
  same readings at a pilot of 8000: R 10400, family 0.9561
```

Only the shrinkage check passes (0.977), and it shrinks `ey_s` (0.970) and `or` (1.025) toward
the mean by about a quarter. The binding quantity is not a margin. It is the input's own error:
with $\sigma_P = 0.017$, a cell that reads 0.970 has a predictive probability of a few percent
that its true ratio lies below 0.94, and no R can pass such a cell.

Is there a known conservative-SE cause for the cells that read about 1.02? I found none. The
heterogeneity is borderline (p = 0.046). The high cells are those that involve arm 1 (`ey1`,
`ate`, `rr`, `or`, `ate_s`) and the low ones those that do not (`ey0`, `ey_never`, `ey_d`,
`ey_s`), but `ey1 - ey0` is only 1.3 bootstrap SEs. The gate's evidence page and `RED_READING`
treat these rows as passes with no cause named (the gate read them at an upper interval end of
about 1.068). Nothing in the gate study's own reading supports writing a structural
conservativeness into the design. A different law would change the claim being validated, and
dropping the duplicate rows would be "dropping cells" under `guide/studies.md` "Red cells". Neither
is right.

Remediation. Make the sizing input precise enough, as `guide/studies.md` "Sizing" prescribes for
an arm the rule cannot size ("extend the pilot"). Do not change any threshold.

1. Extend the sizing input on fresh frames. Fit the gate's single-draw known cells and the
   repeated cells side by side on 2,000 to 4,000 new PD frames, on a pilot seed stream of the new
   study (`stream_seed(STUDY, "pilot", "pd_repeats", r)`), and publish no row. This replaces the
   400-frame paired pilot, and it yields both the paired $d_j$ (on more frames) and a second
   independent reading of each single-draw cell. Pool it with the gate's 2,000 to give 4,000 to
   6,000-draw readings ($\sigma_P$ 0.012 to 0.010). The cost is about 2,000 × (7.26 s + the
   single-draw fits, which should be smoked) ≈ 5 to 10 CPU-h per 2,000 frames. At the current
   readings `per_arm_replicates` then gives 16,800 at a 4,000-draw input, so the extension pays
   for itself out of the 29,200.
2. Size with `per_arm_replicates` over the 7 distinct cells (the module's rule for distinct
   settings; it conditions on each reading without shrinkage, and the product over 7 positively
   dependent cells understates the family's pass probability, so it errs toward more R). Record
   the 20-row `replicates_from_pilot` R and the duplicate check beside it, and declare R as the
   larger of the two R values that exist.
3. Apply the paired shift only where it is resolved: rerun on $x_j + d_j$ where the paired 99%
   interval excludes 0, and on $x_j$ elsewhere. Keep the ±0.01 defect trigger and the "no R:
   back to review" rule.
4. In the design test, record the simulated probability that the declared procedure ends with no
   R under H2 (the computation of `review3_pilot_noise.py`), and require that it be small (say
   below 0.05) before the declaration.

If Eric prefers to keep the 400-frame pilot, then items 2 to 4 alone still remove most of the
noise-driven stops. At the 2,000-draw input, though, every model without shrinkage gives no R,
so item 1 is what makes a registered result likely.

### 2. minor: the pilot rerun does not rerun the duplicate check

Evidence. 5.1 says the rule's R "stands only if the check reaches 0.95, and the design test
asserts it". Step 1 of the pilot reruns only the declared rule on the shifted readings. The
script asserts the check at the unshifted readings and at R = 29,200 only
(`repeats_sizing.py`, `assert check(R)[0] >= 0.95`). A rerun R above 29,200 is never checked,
and neither are the shifted readings.

Remediation. In step 1, rerun the check on the readings the rerun uses, at the R it declares, and
apply the same "below 0.95: back to review" consequence (or the replacement rule of finding 1).

### 3. minor: 2.4 step 2 bounds the target of the reduced regression, not the learner's error on the clipped index; and $R_{3,n}$ is not a norm product

Evidence. Step 2 bounds $\lVert E_0(Y \mid A{=}1, g_0, \operatorname{clip} g_n) - \bar Q^r_0
\rVert_2$, the target (Checks: correct). It then concludes that "the $\bar Q^r$ factor keeps the
unclipped fit's rate". $R_{1,n}$ and $R_{2,n}$ carry the estimator $\bar Q^r_n$, which at a bound
is a regression of $Y$ on the clipped index. Its error against its own target is a learner rate
on a different covariate. A `DesignBasisGLM` polynomial on $\operatorname{clip} g_n$ has its own
approximation error, and that error is not inherited from the fit on $g_n$. Separately,
$R_{3,n} = (P_n - P_0)\{D_{H^r_n}(\bar g^*_n) - D_{H^r_0}(\bar g_0)\}$ (`sources.md`) is an
empirical-process term. Step 4 groups it under "a product of the $L_2$ rates". What it needs is
$L_2$ consistency (which steps 1 to 3 give) plus cross-fitting or a Donsker class, and clipping
is 1-Lipschitz, so a Donsker class stays Donsker.

Remediation. In step 2, split $\bar Q^r_n - \bar Q^r_0$ into the learner's error on the clipped
index (an assumption at that bound, stated as such) and the target's distance (bounded by the
nesting). In step 4, say that $R_{1,n}$ and $R_{2,n}$ need the norm-product form and $R_{3,n}$
needs $L_2$ consistency with cross-fitting or the Donsker condition, which the clip preserves.
Note the bounded-$Y$ constant of step 3. The claim "under the fit's own conditions" then reads as
"under the conditions at that bound".

### Nits

1. 2.4 and 5.3 cite `fluctuation/mechanism.py:677-682` for "the solver returns the
   unconstrained root". Those lines are docstring text. The branch is
   `fluctuation/mechanism.py:730-737` (`if not np.any((raw < lower) | (raw > upper)): … return
   plain`).

## Remediation (plan rev 4)

| finding | adopted or rejected | section changed | reason for a rejection |
| --- | --- | --- | --- |
| 1 (major) sizing stops one time in four; R rests on duplicate dilution | adopted, with two refinements found by simulation (`rows/X81/proto/rem3_sizing_design.py`): the extension runs in two stages, 4,000 fresh frames and 8,000 more only when the first gives no R, chosen as the only design among those simulated that keeps P(no R) below 0.05 under the moment-τ truth and below 0.05 under every truth among runs whose true ratios lie inside [0.95, 1.05]; and the arm-pooled screen and `OFF_MEAN` are recorded, not stops, because they test exchangeable arms and caused most no-R outcomes once the input grew (at P = 14,000 the screen rejects a cell at 0.970). `per_arm_replicates` over the 7 distinct cells sizes R, the 20-row rule is recorded and the larger R that exists is declared, the shift applies only where the paired 99% interval excludes 0, and the ±0.01 trigger and "no R: back to review" stay. Expected R 16,165 (SD 7,616); P(no R) 0.018 | 5 intro, 5.1 (scene table, sizing input, duplicate rows, sizing rule, frame counts and operating characteristics, red-cell reading, budget, placement), 8 item 3 | |
| 2 (minor) the rerun does not rerun the duplicate check | adopted: the check runs at the end of every stage on the shifted readings $z_j$, at the declared R, and below 0.95 returns the plan to review | 5.1 sizing rule steps 4 and 5 | |
| 3 (minor) 2.4 step 2 bounds the target, not the learner's error; $R_{3,n}$ is not a norm product | adopted: step 2 splits the error into the target's distance (nesting) and the learner's rate on the clipped index (an assumption at that bound); step 3 states the bounded-$Y$ constant; step 4 gives $R_{1,n}$, $R_{2,n}$ the norm-product form and $R_{3,n}$ $L_2$ consistency with cross-fitting or a Donsker class, which the 1-Lipschitz clip preserves; "under the fit's own conditions" reads "under the conditions at that bound" | 2.4, 3.4, 5.3, 7 (`adaptive-iptw.md` PR 4 row) | |
| nit 1 docstring anchor | adopted: `fluctuation/mechanism.py:730-737` | 2.4, 5.3 | |

Counts: 4 adopted, 0 rejected.
