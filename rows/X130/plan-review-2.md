# X130 plan review 2 (rev 2)

**Verdict: amend then implement.** Plan read at plans commit `ea11fc88` (`rows/X130/plan.md`
rev 2, branch `claude/project-thread-2q1eja`; see m5), against rev 1 at `3b075d3a`; code at
cleverly-tmle `69f2ff1e`. Reviewer: Opus repeat plan review, 2026-11-30. Narrow scope: the
review-1 findings, the remediation table, and what the rev 2 diff touched.

Counts: **1 blocker, 3 majors, 7 minors, 3 nits.**

Every review-1 finding was taken up, and most fixes are sound (B2, B3's control, M3, M4, M6, M7
and all the minors check out against the code). Four of the fixes bring in new problems:

- M1's stopping rule for `N`, `V_T <= 0.01 SE^2`, makes the bias reading impossible to pass (B1).
- M5's size cell relies on a "directly simulated conditional `rho`", which the direct simulation
  cannot measure. A single `rho` is also the wrong input to the expected rejection rate (M1).
- B1's power arithmetic is for a test against zero, not for the flag. Since P-slow is slow by
  construction, its expected flag rate can be close to zero (M2).
- M2's tie-breaking bandwidth leaves the near-copies that the smoothing is meant to remove (M3).

Scratch scripts are in `/tmp/claude-0/x130-review2/`.

## Verified rev 2 claims

| claim (plan section) | verdict |
| --- | --- |
| `validation/simulation.py:679` `CoverageStudy` takes `(n, seed) -> (frame, truth)` | correct (`:679`, docstring `:685-687`) |
| `_point_generated.py:992-1042` `means`; `:1031-1042` weights, strata, mixture from `self.probabilities` | correct (`means` at `:992`, weights `:1032`, strata `:1035`, mixture `:1038-1042`) |
| `_point_generated.py:731-745` `held_weights` reads the known mechanism | correct (`:738-743`) |
| `_point_generated.py:1125-1134` known mechanism carried per row | the block is at `:1129-1138` (N2) |
| `refute.py:3200-3360` `_policy_laws` (`:3200`), `_intervention_laws` (`:3289`), `_msm_projection` (`:3333`) | correct |
| `refute.py:4292-4310` ratio on the log scale | correct |
| `refute.py:5692` `subset_fraction: float = 0.7` | correct |
| `refute.py:2200-2201` weights refusal text | correct |
| `_readings.py:330-386` `band_readings` bias interval with `truth_variance`; `:405-406` coverage adds `V_T` per draw | correct (`:379`, `:405-406`) |
| `nuisance.py:329-331` `_critical_value` | correct |
| `test_assessment_contract.py:263-292`, families `:272-281` | correct; `_capability(available=False, refusal=...)` (`assessment.py:368`) can carry the refused rows |
| `_refute_checkpoint.py:38-44` lacks `subset` | correct |
| `_fitting.py:216` `accepts_groups`; `crossfit.py:1135`; `_planned_refits.py:351`; `assessment.py:542`, `:3602` | correct |
| docs paths in section 7 | all exist at `69f2ff1e` |
| `R >= 107`; exact power 0.934 at 1.25, 0.924 at 0.80, 0.128 at 1.05, 0.339 at 1.10 | correct |
| `P(>= 25 of 30)` 0.997 / 0.927 / 0.711 | correct |
| small rung `b = max(200, ceil(n^{2/3})) <= n/4` iff `n >= 800`; fractions 0.25, 0.20, 0.046, 0.01 | correct |
| `P(|Z + 0.1| <= 1.96) >= 0.948` | correct (0.9489) |
| understatement 2.2 at `b = 1/4` | correct (2.19) |
| shrunk smoothing: cell mean `xbar_c`, covariance `(S_c + h^2 Sigma)/(1 + h^2)` | correct for unmerged cells before reflection and atoms |
| "about `1 - 2e^{-1}`, or 26%, of the drawn units share their exact covariates" | wrong: 26% is the share of **source points** drawn at least twice; 63% of drawn units share (m1) |
| drift power "0.15 SE ... about 1.00, and one of 0.10 SE at 0.94" | these are powers against zero, not the flag's power (M2); the 0.10 SE figure is 0.975 (N1) |
| cell 1 budget 384,000 fits, about 130 CPU-h | arithmetic right, but it leaves out P-mem's second covariate mode (m7) |

## Findings

### B1 (blocker). The stopping rule `V_T <= 0.01 SE^2` makes the bias reading impossible to pass

Location: section 2.1, "Population size"; section 4, test 4.

The bias reading passes only when `|bias| + 1.96 sqrt(s^2/R + V_T) <= 0.20 s` (`_readings.py:379,
386`). For a pipeline with `SE ≈ s`, `R = 400` and `V_T = 0.01 SE^2`, the half-width is
`1.96 sqrt(0.0025 + 0.01) = 0.219 s`. That is already wider than the 0.20 band, so **no pipeline
passes, however small its bias**. The plan's own sentence puts the truth's error at "SD 0.1 SE",
which is half the bias band. The 94.8% coverage argument is right, but it covers only the
coverage reading. Any reading can pass only when `V_T < (0.2/1.96)^2 - 1/400 = 0.0079 s^2`.
`ideal_pass.py` runs `band_readings` itself on an ideal pipeline (unbiased, exact SE, 400 normal
draws, the truth error drawn) and gives these pass rates:

```
VT=0.0:    bias pass 0.967, all three 0.936
VT=0.001:  bias pass 0.831, all three 0.799
VT=0.0025: bias pass 0.609, all three 0.593
VT=0.01:   bias pass 0.000, all three 0.000
```

The `smooth` and `rough` generators both use smoothed covariates by default, so as written the
default `learned_plasmode` test never passes.

Fix: state the stopping rule against the bias interval's own Monte Carlo term, for example
`V_T <= kappa s^2/R` with `kappa` declared (0.25 widens the half-width by 12%; the declaration
computes the pass probability it leaves). `s` is known only after the refits, but evaluating the
frozen law is cheap, so the population can grow after the draws. Accumulate the chunks' sums and
contributions in a stream rather than holding the whole population (m6), because `N` then reaches
hundreds of times `n`. Change test 4 to match, and add a test that an ideal pipeline's bias
reading passes at the stopping `V_T` at the computed rate.

### M1 (major). The size cell needs a conditional `rho` that the direct simulation cannot measure, and one `rho` is the wrong input to the expected rate

Location: section 5, "Pipelines" (the direct simulation "fixes ... conditional subsample `rho`")
and cell 2, which covers P-ok and P-ins.

The direct simulation fits each pipeline on `R = 2000` independent data sets of size `n`. That gives
the unconditional spread of `psi_n`. It does not give the spread of subsample refits **given one
data set**, which is what `rho` is. Measuring that needs subsample refits within each data set,
which is cell 2 itself. The plan rightly refuses the shortcut through `Cov(psi_S, psi_n) =
Var(psi_n)`, and with it goes the only route from unconditional fits to a conditional `rho`. The
budget's 40,000 direct-simulation fits contain no subsample refits either.

The rejection rate over `O` samples is also `E_D[power(rho_D)]`, the average over data sets of the
power at each data set's own conditional `rho`. It is not the power at one `rho`. Even a valid
pipeline whose `rho_D` scatters around 1 rejects more often than 5% (exact chi-square, `R = 120`):

```
sd(log rho_D) = 0     -> 0.050
sd(log rho_D) = 0.05  -> 0.121
sd(log rho_D) = 0.10  -> 0.285
sd(log rho_D) = 0.15  -> 0.436
```

Fix: in the direct simulation, run the ladder's refits on a declared subset of the 2000 data sets
(for example 200 data sets, 120 refits per rung) and keep the **distribution** of `rho_D`. Declare
the expected rate as the mean of the per-data-set powers, with its Monte Carlo error carried into
the cell's interval. Add those refits to the budget. Better still, state cell 2 as a comparison of
the tool's rejection rate with the rate measured on that independent subset, so that no model of
`rho` is needed. The section 2.2 report should also say that a valid pipeline rejects above 5%
when nuisance refitting adds data-to-data scatter to `rho`.

### M2 (major). The drift power is computed for the wrong test, and the positive control can expect a flag rate near zero

Location: section 2.3, "Design" (power) and "Flag"; section 5, P-slow and cell 3. This was
review 1's B1 last bullet ("choose `r` from a computed power for the flag").

The flag fires when `2.41 (Delta_hat - hw) > 0.3`, with `hw <= 0.05 SE`, so only when
`Delta_hat > 0.124 + 0.05 = 0.174 SE`. The plan quotes the power to detect `Delta` against
**zero**. The flag's power at `hw = 0.05` (sd `0.0255`; `flag.py`) is:

```
Delta(1/2) = 0.10 (extrap. 0.24): flag 0.002   (plan: 0.94 against zero)
Delta(1/2) = 0.15 (extrap. 0.36): flag 0.171   (plan: about 1.00)
Delta(1/2) = 0.207 (extrap. 0.50): flag 0.900
```

P-slow is "consistent but slow", which is the `b < 1/2` regime in which the `b = 1/2`
extrapolation understates. With the required "vanishing remainder of at least 0.5 SE":

```
b = 1/2: Delta(1/2) = 0.207, flag power 0.90
b = 1/3: Delta(1/2) = 0.130, flag power 0.04
b = 1/4: Delta(1/2) = 0.095, flag power 0.001
```

For flag power 0.9, `V(n)` must be 0.80 SE at `b = 1/3` and 1.09 SE at `b = 1/4`. Cell 3 asks only
that the observed rate fall in the binomial interval of the expected rate. An expected rate near 0
is matched by a flag that never fires, so the positive control cannot fail.

The target width can also be out of reach. Reaching `hw <= 0.05 SE` by `r = 20` needs a share-draw
SD of at most 0.107 SE (`t_{0.975,19} s/sqrt 20`). For `s = 0.15` the cap leaves `hw = 0.070`, and
for `s = 0.2` it leaves 0.094. Every power above assumes the width was reached.

Fix:
- Report the flag's own power curve (power against `V(n)` at `b = 1/2, 1/3, 1/4`), not power
  against zero.
- Give cell 3 a floor: P-slow's expected flag rate must be at least a declared value (for example
  0.8). Retune P-slow, its `V(n)`, or the threshold until it is, or read the flag on `Delta(1/2)`
  directly against a threshold that does not depend on `b`.
- Have the pilot measure the share-draw SD. If the cap binds, the flag's power is computed at the
  width actually reached, and the report prints that the target width was not reached.
- Keep Q4 open until that power is in hand.

### M3 (major). The tie-breaking bandwidth leaves near-copies, so the smoothing does not do what its stated reason needs

Location: section 2.1, "Bandwidth" and "Reason"; section 5, cell 1's control.

The stated reason to smooth is that exact copies flatter a memorizer that predicts a held-out unit
from its copy. Rev 2's `h` jitters each point by about half of its nearest-neighbour distance
`D_NN`. Two draws from the same source point then land about `h sqrt(2 d_c) ≈ 0.71 D_NN` apart,
which is nearer than a typical real neighbour. A draw of `n` holds such sibling pairs for 63% of its
units (m1). The copies are smaller, but they remain. `nn.py` uses standard normal `W`, the plan's
`h`, and one draw of `n` against a fresh true sample of `n`:

```
d=2 n=1000: median NN distance smoothed/true 0.56; share with NN < half the true median 0.43 vs 0.19
d=4 n=1000: 0.69; 0.25 vs 0.06
d=8 n=1000: 0.72; 0.16 vs 0.01
(n = 4000 gives the same ratios)
```

A 1-NN outcome learner therefore still finds a sibling closer than the real data would give it.
Cell 1's control compares `empirical` with a smoothing that only partly removes the advantage. A
small drop would lead the declared red-cell reading to drop the memorization claim, though the
smoothing never removed what that claim is about.

Fix: derive `h` from the reason. Choose it so that a smoothed draw's nearest-neighbour distance
distribution matches the data's. For example, bisect `h` on the median NN distance of a draw
against that of the data. That takes a few draws and gives roughly `h ≈ D_NN/sqrt(2 d_c)` or
somewhat more, which is still far below Scott's. Print both medians as a realism reading next to
`h`. Alternatively, keep the small `h` and reword the reason and the red-cell reading as "reduces,
not removes", with the control comparing at the `h` actually used.

### m1 (minor). The share of drawn units with an exact copy is 63%, not 26%

Location: section 2.1, "Reason".

`1 - 2e^{-1} = 0.264` is the share of **source points** drawn at least twice. The share of
**drawn units** with an exact copy among the other drawn units is `E[K; K >= 2] = 1 - e^{-1} =
0.632`. With 5 folds, 0.55 of drawn units have a copy in a different fold (simulated, `arith.py`).
Review 1's B3 text had the same slip. The correct numbers make the reason stronger. Fix: state 63%,
and 55% across 5 folds.

### m2 (minor). The target-kind mutation witnesses may lack power at the new small `h`

Location: section 4, test 2.

The mutation looks the target up at the source row instead of at `W~`. It shifts the truth only by
what the jitter moves. For a threshold rule that is the share of points that cross the threshold,
which is `O(h)`. For a linear projection on a continuous modifier it is `O(h^2)`. At the rev 2
`h` (0.1 to 0.2 at `d_c = 4` to 8), the shift may fall within the test's "4 `V_T`-based SEs", so
the witness would not fail. That is the blind exact-law check that CLAUDE.md warns about. Fix: let
the test set `h` explicitly (a test-only, larger value), compute the mutation's shift in closed
form, and assert in the test that it exceeds the tolerance by a declared factor before checking
that the mutation fails.

### m3 (minor). A user callable's residuals are not "out of sample by construction"

Location: section 2.1, "Outcome mean".

A callable `m(a, W)` that the user fit on this same data has in-sample residuals, and these shrink
the noise pool, which is the failure the out-of-fold residuals exist to prevent. Fix: say that the
pool uses the callable's residuals on the fit's rows, which are out of sample only if the callable
was not fit on these rows. Have the report state this. Let the per-arm ratio of generated to real
`Var(Y | A)` show the shrinkage, and optionally accept a user-supplied residual vector.

### m4 (minor). Cell 1's pass rule is borderline even for an ideal pipeline, and that can be computed now

Location: section 5, cell 1.

The verdict needs all three readings of **both** generators to pass. From `band_readings` on an
ideal pipeline with `V_T = 0`, one generator passes with probability 0.936 and two (treated as
independent) with 0.876. The probability of `>= 25 of 30` is then 0.84. With any `V_T` from B1's
fix the figure is lower. So P-ok's agreement rate has a ceiling below the 0.90 that the plan says
the rule needs, and the ceiling follows from the band arithmetic alone. Fix: have the declaration
compute P-ok's ceiling from the bands at the chosen `V_T` rule and `minimum_draws`, and set `O` or
the pass rule from it, not from the pilot alone.

### m5 (minor). Rev 2 is not on plans main

Location: process (`guide/process.md`, "Revising a plan").

Each revision lands on plans `main` in its own plans PR before its review starts, and the review
pins that main commit. `ea11fc88` ("X130 plan rev 2") is only on `claude/project-thread-2q1eja`,
where `git branch -a --contains` shows nothing else. Fix: merge rev 2 (with this review file) to
main, and pin the merge commit in the remediation table.

### m6 (minor). The memory refusal for `N` is avoidable

Location: section 2.1, "Population size".

The truths are means, or estimating-equation sums for a projection, so they and their i.i.d.
variance can be built up chunk by chunk without holding the whole population. After B1's fix, `N`
reaches hundreds of times `n`, and refusing on memory at large `n` would turn off the learned law
exactly where users run it. Fix: stream the chunks. Refuse only on a declared time or `N` ceiling,
with the `V_T/s^2` reached in the text.

### m7 (minor). The study budget is incomplete

Location: section 5, "Budget".

- Cell 1's control runs P-mem under both `covariates="empirical"` and smoothing. The 384,000 fits
  count P-mem once. Add `2 x 2 x 30 x 2 x 400 = 96,000` fits, about 33 CPU-h at the stated
  per-fit times.
- Cell 2 names neither its `n` nor the law of P-ins. At both `n`, `200 x 2 pipelines x 240`
  refits come to about 36 CPU-h, not 15.
- M1's subsample refits in the direct simulation are missing.

Fix: state cell 2's `n` and laws, and recompute the total.

### N1 (nit). Arithmetic

The power to detect `Delta(1/2) = 0.10 SE` against zero at `hw = 0.05` is
`Phi(0.10/0.0255 - 1.96) = 0.975`, not 0.94. This becomes moot once M2 replaces the figure with
the flag's power.

### N2 (nit). The known-mechanism site

Location: section 2.1, "Known mechanism".

At `69f2ff1e` the per-row `KnownMechanism` block is at `_point_generated.py:1129-1138`, not
`:1125-1134`.

### N3 (nit). The stratified C2ST null is conservative, not Binomial

Location: section 2.1, "Realism".

The test half holds exactly `n_te/2` of each label. Given that the classifier predicts label 1 on
`k` test points, the count correct is `2X + n_te/2 - k` with `X` hypergeometric. Its variance,
`k(n_te - k)/(n_te - 1)`, is at most `n_te/4`, so the Binomial(`n_te`, 1/2) reference is an upper
bound. Its mean, 1/2, is exact. Fix: say "at most the Binomial variance, so the test is
conservative". Test 12 already measures the realised rate.

## Review 1 findings: status

| finding | status in rev 2 |
| --- | --- |
| B1 drift | partly resolved. Reframing, blind spot, extrapolation and its sides, P-mis as declared blind spot, P-slow added: all done. "`r` from a computed power for the flag" is not: the power is against zero, and the positive control can expect a rate near 0 (M2) |
| B2 truth | resolved. Population `CausalData`, targets rebuilt with `_policy_laws`/`_intervention_laws`/`_msm_projection` (sites verified), population `g~` and strata, per-row targets refused with text, log-scale `V_T`. The witnesses' power at the new `h` is m2 |
| B3 control | resolved: cross-fitted P-mem, reason reworded, overlap reason dropped, red-cell reading reworded. The reason's arithmetic is m1. The bandwidth undercuts the control (M3) |
| M1 truth variance | partly resolved. Adaptive `N`, i.i.d. variance and the keyword that keeps `V_T` out of coverage are right, but the 0.01 `SE^2` stop makes the bias reading unpassable (B1) |
| M2 smoothing | resolved for the joint law: within-cell centring, test 1 on unbounded columns, a separate reflection test. The new `h` over-corrects against the smoothing's own reason (M3) |
| M3 C2ST | resolved: single stratified split, weak baseline, three variants, limits stated, null rejection rate tested over 400 seeds (N3 on the null's form) |
| M4 study status | resolved: P-ok from non-generator classes, true status from the bands with a margin |
| M5 subset ladder | resolved for the verdict rung (0.7 is the largest rung) and the size assumption. The replacement "directly simulated conditional `rho`" cannot be measured as stated (M1) |
| M6 known mechanism | resolved: rule, refusal text, `known_score` ATT/ATC, test 9 |
| M7 exportable copy | resolved: `FrozenLearnedLaw.draw/truth/as_dgp`, `CoverageStudy` signature verified, outcome callable, docs example. The callable's residuals are m3 |
| m1 capability rows | resolved: eight families, routing of `exposure_ranking`/`CausalStudy`, contract test and sweep arguments |
| m2 code sites | resolved: `CHECKPOINTED_TESTS`, vocabulary, refuter-table test |
| m3 batch means | resolved: test 3 over 200 populations with a computed tolerance |
| m4 `_TrainingShare` | resolved: every bullet, plus CTMLE and DRTMLE |
| m5 noise pool | resolved |
| m6 calibration design | resolved |
| m7 cell 1 probabilities | resolved (numbers verified). The ceiling for an ideal pipeline is m4 |
| m8 small fraction | resolved |
| m9 docs list | resolved: every page named exists |
| N1 arithmetic | resolved |
| N2 AdaptiveIPTW | resolved: IPW reading, no extrapolation, no flag |

## Commands

```
git -C /home/user/cleverly-beta-plans diff 3b075d3a HEAD -- rows/X130/plan.md
git -C /home/user/cleverly-beta-plans branch -a --contains ea11fc88
git -C /home/user/cleverly-tmle show 69f2ff1e:<path> | sed -n <lines>   # every site in the table above

.venv/bin/python -I /tmp/claude-0/x130-review2/arith.py
  share of drawn units with a copy 0.632; points drawn >= 2 0.264; copy in another of 5 folds 0.552
  P(>=25/30) .95 0.9967  .90 0.9268  .85 0.7106
  E[power] at sd(log rho_D) 0 / .05 / .10 / .15: 0.050 / 0.121 / 0.285 / 0.436
  power 1.25 0.9337, 0.80 0.9237
  r for hw <= 0.05 SE: s=0.05 -> 7, s=0.10 -> 18, s>=0.15 -> >20 (hw at r=20: 0.070, 0.094, 0.140)
  (its first drift block mistyped the threshold; flag.py replaces it)
.venv/bin/python -I /tmp/claude-0/x130-review2/flag.py      # M2 numbers above
.venv/bin/python -I /tmp/claude-0/x130-review2/ideal_pass.py  # B1, m4: band_readings on an ideal pipeline, 1500 sims
.venv/bin/python -I /tmp/claude-0/x130-review2/nn.py        # M3 nearest-neighbour distances
```

All scripts ran in under two minutes each.

## Remediation (plan rev 3, 2026-11-30)

Rev 2 is on plans main as merge `5108957e` (#1094), which settles m5. Every finding was adopted;
section numbers are those of `plan.md` rev 3. Arithmetic re-run in `/tmp/claude-0/x130-rev3/`
with the review's `ideal_pass.py` at the new stopping rule.

| finding | outcome | where |
| --- | --- | --- |
| B1 | adopted: stop at `V_T <= 0.1 s^2/R` after the draws; computed ideal pass rates (0.895 per generator, 0.80 for both) printed in the report and docs; ceiling leaves the bias reading without a verdict | 2.1 "Population size", "Pass probability", "Coverage"; test 4 |
| M1 | adopted: no cell rests on a conditional `rho`; the cell's own runs give the spread of `log rho_D`; P-ok size ceiling 0.20 (the rate at `sd = 0.075`), P-ins floor 0.80; report sentence on data-to-data scatter | 2.2 "Data-to-data scatter"; 5 cell 2 |
| M2 | adopted: flag read on `Delta(1/2)` against `tau = 0.1 SE`, valid for every `b <= 1`; the flag's own power curve; P-slow tuned to `Delta(1/2) >= 0.2 SE`; floor 0.8 on its expected flag rate; `r` cap 40 with the width reached reported | 2.3 "Design", "Flag"; 5 P-slow, cell 3; Q4 |
| M3 | adopted: `h` bisected so a smoothed draw's median NN distance matches the data's, capped at Scott's | 2.1 "Bandwidth" |
| m1 | adopted: 63% of drawn units, 55% across 5 folds | 2.1 "Reason" |
| m2 | adopted: test-only large `h`, closed-form shift asserted to exceed the tolerance by 3 | test 2 |
| m3 | adopted: callable residuals reworded; `residuals=` accepted | 2.1 "Outcome mean" |
| m4 | adopted: P-ok `O = 50`, rule 35 of 50 from the 0.80 ceiling; declaration recomputes | 5 cell 1 |
| m5 | settled by #1094 | header of this section |
| m6 | adopted: streamed chunks, ceiling on `N` or time, no memory refusal | 2.1 "Population size" |
| m7 | adopted: budget table, cell 2 and cell 3 at L1, `n = 1000`; about 220 CPU-h | 5 "Budget" |
| N1 | moot: power against zero replaced by the flag's power | 2.3 |
| N2 | adopted: `:1129-1138` | 2.1 "Known mechanism" |
| N3 | adopted: null stated as conservative | 2.1 "Realism" |
