# X130 plan review 3 (rev 3)

**Verdict: amend then implement.** Plan read at plans main `8b27516f` (`rows/X130/plan.md`
rev 3, merge of #1096), against rev 2 at `5108957e`; code at cleverly-tmle `69f2ff1e`. Reviewer:
Opus repeat plan review, 2026-11-30. Narrow scope: review 2's findings, its remediation table, and
what the rev 3 diff touched.

Counts: **0 blockers, 4 majors, 4 minors, 4 nits.**

Most of rev 3's arithmetic checks out. The bias-band threshold, the stopping rule and its coverage
bound, the 35-of-50 binomials, the 0.20 rate at `sd(log rho) = 0.075`, the flag's power curve
and its `V(n)` values, the `r = 40` cap, and the budget sums are all right. The pass
probabilities agree with an 8000-replication run to within Monte Carlo error (N1). B1, m1 to m3,
m5, m6 and N2 to N3 are resolved. Four of the fixes do not do what their text says:

- The M3 bandwidth criterion is ill-posed. On Gaussian-like covariates it reaches its own target
  only through seed noise, or not at all, and hits Scott's cap at `d_c >= 4`, which is the study's
  own L1. On skewed covariates it stops at a small `h` and leaves a quarter to a third of the units
  with a sibling as their nearest neighbour (M1).
- Cell 1's P-ok rule is set from an *ideal* pipeline. A P-ok that is well inside its band but not
  ideal makes the cell fail even under a perfect tool (M2).
- The drift positive control uses one `Delta(1/2)` where the rate it needs is an average over data
  sets of a conditional quantity. This is the review 2 M1 pattern, now in cell 3 (M3).
- Cell 2's mutation floor rests on "spread raises it". Spread lowers it, below the floor at the
  spread the size rule allows (M4).

Scratch scripts are in `/tmp/claude-0/x130-review3/`.

## Verified rev 3 claims

| claim (plan section) | verdict |
| --- | --- |
| `_readings.py:379,386` bias half-width and pass test | correct (`:379` `half = ...`, `:386` `abs(bias) + half <= bands.bias * sd`) |
| unpassable above `(0.2/1.96)^2 - 1/R = 0.0079 s^2` | correct (0.00791) |
| truth error SD `<= 0.016 s` at the stop; coverage `>= 94.99%`; 94.8% at `0.1 s` | correct (0.0158; 0.94998; 0.94886) |
| ideal pass 0.936 / 0.895 per generator, 0.876 / 0.80 for both | within Monte Carlo error of the 1500-replication run; 8000 replications give 0.927 / 0.904 and 0.859 / 0.818 (N1) |
| test 4: bias reading alone passes at 0.93 at the stop | correct (0.936) |
| 35 of 50 is the binomial 5% point at 0.80; passes 0.97 at 0.80, 0.28 at 0.65 | correct (`Bin(50,.8)` 5% quantile 35; 0.969; 0.280), but only for an ideal pipeline (M2) |
| 25 of 30: 0.997 at 0.95, 0.927 at 0.90 | correct |
| size rate 0.121 / 0.285 at `sd(log rho_D)` 0.05 / 0.10; 0.20 at 0.075 | correct (0.1205 / 0.2853; 0.1993; the rate 0.20 is reached at sd 0.0752) |
| mutation "0.93 at `rho = 1.25` with no spread; spread raises it" | 0.934 correct; "raises" is wrong (M4) |
| `0.05 sqrt(40)/t_{0.975,39} = 0.156 SE` | correct (0.1563) |
| flag power `Phi((|Delta| - 0.15)/0.0255)`: 0.50 / 0.975 / >0.9999 | correct under the normal approximation (N2) |
| `V(n)` at `Delta(1/2) = 0.2`: 0.48 / 0.77 / 1.06; multipliers 2.41 / 3.85 / 5.29 | correct (0.483 / 0.769 / 1.057) |
| 63% of drawn units share covariates, 55% across 5 folds | correct: `1 - e^{-1}`; and `1 - E[0.2^J]`, `J ~ Poisson(1)`, `= 1 - e^{-0.8} = 0.551` |
| `_point_generated.py:1129-1138` known mechanism | correct |
| budget: 544,000 / 44,000 / 96,000 / 12,000 fits, about 696,000; CPU-h 189 / 13.3 / 1.7 | correct; the direct simulations come to 14.4 CPU-h, not 16 (N4); truth populations not counted (m4) |
| rev 3 on plans main | correct: `8b27516f` is on `origin/main` |

## Findings

### M1 (major). The bandwidth criterion is decided by seed noise or the cap, and does not measure near-copies

Location: section 2.1, "Bandwidth" (and the cell 1 control it feeds, section 5).

The rule is `h = min{h : D_draw(h) >= D_data}` on `[0, h_Scott]`, with "`D_draw` rises with `h`",
"two draws from one source point then sit about as far apart as real neighbours", and "it stays far
below a density-estimation bandwidth". In that rule, `D_draw(h)` is the median nearest-neighbour
distance over *all* drawn units. For a smoothed law whose covariance is kept, that median tends
toward `D_data` from below as `h` grows. On Gaussian-like data it levels off just under `D_data`.
`bw_grid.py` gives the ratio `D_draw/D_data` at `n = 1000`, whitened, averaged over three seeds,
at `h` = 0.5, 1, 1.5, 2 and 4 times `h_Scott`:

```
gauss   d=2: 0.98 0.97 0.98 0.97 1.02
gauss   d=4: 0.89 0.97 0.98 0.98 0.98
gauss   d=8: 0.78 0.99 1.00 1.01 1.01
lognorm d=2: 1.03 1.19 1.30 1.41 1.68
lognorm d=4: 1.07 1.29 1.41 1.50 1.64
```

So the criterion is an equality at the asymptote. On near-Gaussian data, whether it is met, and
where, is set by the seed of the single draw. At `d = 2`, two seeds gave `h = 0.075` and
`h = 0.260` (`bandwidth.py`, `bw_sib.py`). At `d_c >= 4` (L1 has four continuous columns) it is
not met even at `h_Scott`, so `h = h_Scott`. The report then says "near-copies were not fully
removed", although at that `h` only 8% of units have their sibling as nearest neighbour. On skewed
covariates the smoothing spreads the dense core, which lifts the non-sibling distances. The median
then crosses `D_data` at a small `h` while many siblings stay closest (`bw_sib.py`, share of drawn
units whose nearest drawn neighbour is a same-source sibling; 0.59 under the plain bootstrap):

```
gauss   d=4: h = h_Scott = 0.422 (target not reached)  sibling-NN share 0.08
gauss   d=8: h = h_Scott = 0.562 (target not reached)  sibling-NN share 0.16
lognorm d=4: h = 0.153 (target reached)                 sibling-NN share 0.25
lognorm d=8: h = 0.277 (target reached)                 sibling-NN share 0.32
```

The warning sentence is therefore inverted. It appears where near-copies are mostly gone and is
absent where a third remain. "Far below Scott's" fails on the plan's own study law. The cell 1
control, and its red-cell reading that drops the memorization claim, is read at an `h` that this
rule sets by accident.

Fix: target the quantity the reason names, which is the siblings.

- One option: choose `h` as the smallest value at which the share of drawn units whose nearest
  drawn neighbour is a same-source sibling is at most a declared `epsilon` (for example 0.10). Use
  bisection on a fixed draw. That share is monotone in `h` up to noise and is 0.59 at `h = 0`.
- Alternatively, use Scott's `h` (or a declared fraction of it) and print the sibling share as the
  reading.

Either way, print the sibling share beside `h`, drop "far below Scott's" unless it is computed, and
have test 8 check the share at the chosen `h`. Cell 1's control compares `empirical` with the `h`
actually used, and its red-cell text names that share.

### M2 (major). Cell 1's P-ok rule assumes an ideal pipeline, so a perfect tool can fail it

Location: section 5, cell 1, first and third bullets; "True status".

The rule "at least 35 of 50, which passes with probability 0.97 when the tool behaves ideally"
uses 0.80, the both-generator pass rate of a pipeline that is *exactly* unbiased with an exact SE.
Even a perfect tool, one whose generated law equals the true law, agrees with P-ok's status only
at P-ok's own pass probability under the bands at `R = 400`. P-ok enters the study when its
`R = 2000` intervals sit inside the bands "by a declared margin". A pipeline with bias `0.05 s`
or an SE ratio of 0.95 clears that comfortably. `pass.py` runs `band_readings` at the stopping
`V_T`, 2000 replications:

```
ideal:                     one generator 0.905, both 0.819
bias 0.05 s:               one 0.792, both 0.627   P(>=35/50) 0.180
SE ratio 0.95:             one 0.822, both 0.675   P(>=35/50) 0.416
bias 0.05 s, ratio 0.95:   one 0.708, both 0.501   P(>=35/50) 0.003
```

A TMLE with a Super Learner on L1's limited overlap (5th percentile 0.05) at `n = 1000` is
unlikely to be closer to ideal than that. As written, the cell fails whether or not the tool is
faithful. "Recomputes both rules from the bands at the chosen `V_T` rule" does not repair this:
the bands alone give the ideal number. A one-sample pilot cannot measure an agreement rate.

Fix: compute each pipeline's expected agreement under a perfect tool from its own direct
simulation.

- Resample `R = 400` of its 2000 `(psi, SE)` pairs, apply `band_readings` at the stopping `V_T`,
  and take the both-generator product. This gives `p_ok` for P-ok, and the fail probabilities for
  P-mis and P-ins.
- Define "inside by a declared margin" as `p_ok` at least a declared floor, for example 0.7.
- Set the rule to the binomial 5% point at `p_ok`, with `O` chosen so that the rule still has
  power against a declared loss of fidelity.
- The 0.97 and 0.28 then become this computation's outputs, not the ideal ones.

### M3 (major). The drift control's expected rates ignore the data-to-data scatter of the conditional `Delta(1/2)`

Location: section 5, "Pipelines" (P-slow tuned to `Delta(1/2) >= 0.2 SE`, "flag power at least
0.975"), cell 3 (expected rate "from its directly simulated `Delta(1/2)`"; P-ok ceiling 0.10);
section 2.3, "Flag".

The flag's power `Phi((|Delta| - 0.15)/0.0255)` is conditional on the data set. It is the power
for the data set's own `Delta_D = E[psi(1/2) | data] - psi(1)`, as section 2.3's last "what it
reads" bullet says. Across the `O = 50` samples, `Delta_D` varies: the term
`(P_n - P_0)(D_f - D_1)` and the remainder `V(n/2) - V(n)` are random. The observed rate is
therefore `E_D[power(Delta_D)]`, not the power at one `Delta`. This is the review 2 M1 defect,
moved from `rho` to drift. With `Delta_D ~ N(mean, tau^2)` (`drift.py`):

```
tau     P-slow rate (mean 0.20)   P-ok rate (mean 0)
0.000   0.975                     0.000
0.050   0.813                     0.008
0.075   0.736                     0.058
0.100   0.686                     0.146
```

At `tau = 0.1 SE` the "0.975" control falls below the 0.8 floor, and P-ok exceeds its 0.10
ceiling with a faithful tool. `tau` of that size is plausible for a slow `k`-NN nuisance. The
direct simulation's single share-1/2 refit per data set gives `Var(Delta_D) + s_share^2`. The pilot
measures `s_share` on one sample, so the deconvolution rests on one data set's share-draw SD.

Fix:

- State P-slow's tuning target and the cell 3 floor as the expected rate over data sets, not as
  mean `Delta(1/2)`.
- Measure the distribution of `Delta_D` directly. On a declared subset of the direct-simulation
  data sets (for example 200 at `n = 1000`), run the adaptive `r` share draws, so each data set has
  its own `Delta_hat_D` and `hw_D`.
- Compute P-slow's and P-ok's expected flag rates as averages of the conditional flag probability
  over that subset, and carry their Monte Carlo error into the binomial interval. Add those refits
  to the budget: up to `2 x 200 x 80 = 32,000`, under 5 CPU-h.
- Section 2.3's report sentence on the flag's power says it is conditional on the data set.

### M4 (major). Cell 2's mutation floor rests on a wrong-signed claim and conflicts with the size ceiling

Location: section 5, cell 2, "Power, mutation" ("0.93 at `rho = 1.25` with no spread; spread raises
it").

Power at `rho = 1.25` lies on the concave part of the power curve. Averaging it over
`log rho_D ~ N(log 1.25, sd^2)` therefore lowers it (`arith.py`, exact chi-square, `R = 120`):

```
sd(log rho_D)   size rate   mutation rate
0               0.050       0.934
0.050           0.121       0.887
0.075           0.199       0.842
0.100           0.285       0.800
```

The size rule admits a spread of up to 0.075. At that spread, the mutation's expected rate, 0.842,
is below its own 0.85 floor. With `O = 200`, `P(observed >= 0.85)` is 0.42 at 0.842, 0.78 at
0.866 (sd 0.06), and 0.96 at 0.887 (sd 0.05). The two rules cannot both be met reliably across the
spreads the plan declares acceptable, and the cell can go red for a tool that works as designed.

Fix: delete "spread raises it". Set the mutation floor from the spread that the same `O` runs
measure. The cell already estimates `sd(log rho_D)`, so require the observed rate to lie in the
binomial interval of `E[power]` at `log 1.25` plus the measured spread. Alternatively, keep a fixed
floor with a margin that holds at the size rule's largest admitted spread (for example 0.80 at
`sd = 0.075`).

### m1 (minor). The `plan_only` text still names a 40-refit drift ceiling

Location: section 2.6, `plan_only` bullet: "Drift reports its 40-refit ceiling."

Rev 3 raised the cap to `r = 40` per fraction, so the ceiling is 80 refits. Sections 2.3 and 2.6,
and the cell 3 budget, already say "10 to 80". Fix: "its 80-refit ceiling".

### m2 (minor). The test's verdict rule is not defined when a reading has no verdict

Location: section 2.1, "Population size" (at the ceiling, "the test's verdict rests on the SE ratio
and coverage") and "Coverage" (above `0.01 s^2`, coverage "also prints without a verdict");
"Readings", untouched: "The test passes when every generator's three readings pass".

The untouched rule needs all three readings, and the new text drops one or two of them at the
ceiling. The plan does not say whether a pass then needs every remaining reading of every
generator, or what the printed pass rate beside the verdict becomes when the bias reading is
dropped. Without the bias reading, the ideal per-generator rate is 0.967 by `pass.py`. Fix: state
the verdict rule for each case in "Readings", along with the ideal pass rate the report prints in
each, and pin it in test 4.

### m3 (minor). The size ceiling has no sampling margin, and its 0.075 is not justified

Location: section 5, cell 2, "P-ok, size".

The bound "rejection rate at most 0.20" applies to an observed rate from `O = 200` samples. If the
true spread is 0.075, the cell passes with probability 0.54. At sd 0.05 (true rate 0.121) it
passes with probability 0.9995. The choice of 0.075 as the admissible spread is stated, not
argued. Fix: either state the rule as "the observed rate lies in the binomial interval of the rate
implied by the measured spread, and that spread is at most a declared value", with the reason for
the value, or keep the 0.20 ceiling and say that it caps P-ok's spread at about 0.07, with the pass
probability at 0.075.

### m4 (minor). The streamed truth costs neither study time nor user reach that the plan states

Location: section 2.1, "Population size"; section 5, "Budget" ("minutes per law, not hours").

- Cell 1 builds a smoothed-law truth for each real sample and generator: `(50 + 30 + 30 + 30) x 2
  x 4 = 1120` populations, each up to about `4000 n` points (1.6 x 10^7 at `n = 4000`). Each
  population is evaluated through both arms' frozen learners. That is hours in aggregate, not
  minutes per law.
- The `N_max = 5 x 10^7` ceiling binds once `n > 12,500 Var(IF)/Var(contribution)`. For a user
  with `n = 50,000` and a CATE variance a quarter of the IF variance, the default learned plasmode
  gives no bias verdict.

Fix: time one population in the pilot and add the total to the budget table. State in the docs the
`n` at which the ceiling is expected to bind, as `n Var(contribution)/Var(IF)`.

### N1 (nit). Pass probabilities carry the 1500-replication Monte Carlo error

Location: section 2.1, "Pass probability"; section 5, cell 1.

At 8000 replications (`pass8k.py`) the rates are 0.927 and 0.904 per generator and 0.859 and
0.818 for both, against the plan's 0.936, 0.895, 0.876 and 0.80. The differences are about 0.006,
which is within Monte Carlo error, and the 35-of-50 rule is unchanged. Fix: quote the figures with
their replication count, or recompute them at 10^4 replications in the declaration.

### N2 (nit). The flag-power curve uses the normal critical value, but the interval is a `t` interval

Location: section 2.3, "The flag's own power".

At `hw = 0.05`, the SD of `Delta_hat` is `0.05/t_{0.975, r-1}`: 0.018 at `r = 5`, 0.022 at
`r = 10`, 0.025 at `r = 40`. The quoted curve, at 0.0255, is therefore slightly conservative above
0.15 SE. Fix: say so, or print the curve at the `r` reached.

### N3 (nit). "With no assumed `b`" still assumes the power law

Location: section 2.3, "Flag".

`V(n) >= Delta(1/2)` follows from `V(m) = C m^{-b}` with `0 < b <= 1`. It does not hold for every
vanishing `V`. Fix: "for any power-law rate up to `n^{-1}`".

### N4 (nit). Direct-simulation CPU-h

Location: section 5, "Budget".

`(20,000 x 0.5 + 20,000 x 2 + 4000 x 0.5) s` is 14.4 CPU-h, not "about 16". The total is
unchanged at the stated precision.

## Review 2 findings: status

| finding | status in rev 3 |
| --- | --- |
| B1 unpassable bias reading | resolved. `kappa s^2/R` stop after the draws, streamed, ceiling with no verdict; arithmetic verified; test 4 rate 0.93 correct. The verdict rule at the ceiling is m2 |
| M1 conditional `rho` | resolved for size: no cell rests on a conditional `rho`, the spread is measured from the cell's own runs, and the report sentence was added. The mutation floor's new "spread raises it" is wrong (M4); the size ceiling's margin is m3 |
| M2 drift power | partly resolved. The flag is read on `Delta(1/2)`, valid for any power-law `b <= 1`; the flag's own curve is right; there is a floor of 0.8; the cap is 40 with the width reported; Q4 is open. The expected rates use one `Delta` where an average over data sets is needed (M3) |
| M3 near-copies | not resolved. The bisection target is ill-posed: decided by seed noise or the cap, and blind to siblings on skewed data (M1) |
| m1 63% / 55% | resolved (verified analytically) |
| m2 witness power at small `h` | resolved: test-only large `h`, closed-form shift, factor 3 |
| m3 callable residuals | resolved |
| m4 cell 1 ceiling | partly resolved: computed now, but from an ideal pipeline rather than P-ok's own readings (M2) |
| m5 rev on main | resolved (`5108957e`, and rev 3 at `8b27516f`) |
| m6 streamed `N` | resolved. The ceiling's reach and cost are m4 |
| m7 budget | resolved: table sums verified. Truth cost is m4; 14.4 vs 16 is N4 |
| N1 | moot |
| N2 site `:1129-1138` | resolved (verified) |
| N3 conservative C2ST null | resolved |

## Commands

```
git -C /home/user/cleverly-beta-plans diff 5108957e 8b27516f -- rows/X130/plan.md
git -C /home/user/cleverly-beta-plans branch -a --contains 8b27516f
git -C /home/user/cleverly-tmle show 69f2ff1e:src/cleverly/validation/_point_generated.py | sed -n 1127,1139p
grep -n "half = critical\|bool(abs(bias) + half\|hits = int" src/cleverly/validation/_readings.py

cd /home/user/cleverly-tmle
.venv/bin/python -I /tmp/claude-0/x130-review3/arith.py      # binomials, E[power] with spread, cap, flag, coverage, budget
.venv/bin/python -I /tmp/claude-0/x130-review3/pass.py       # band_readings: ideal and non-ideal P-ok, 2000 reps (M2)
.venv/bin/python -I /tmp/claude-0/x130-review3/pass8k.py     # ideal pass rates, 8000 reps (N1)
.venv/bin/python -I /tmp/claude-0/x130-review3/bandwidth.py  # rev 3 bisection vs h_Scott, Gaussian (M1)
.venv/bin/python -I /tmp/claude-0/x130-review3/bw_grid.py    # D_draw/D_data over h, Gaussian and lognormal (M1)
.venv/bin/python -I /tmp/claude-0/x130-review3/bw_sib.py     # sibling-NN share at the rev 3 h (M1)
.venv/bin/python -I /tmp/claude-0/x130-review3/drift.py      # flag rates with data-to-data scatter; mutation floor (M3, M4)
```

Every script ran in under ten seconds.

## Remediation (plan rev 4, 2026-11-30)

Every finding was adopted; section numbers are those of `plan.md` rev 4.

| finding | outcome | where |
| --- | --- | --- |
| M1 | adopted: `h` is the smallest value with sibling-NN share at most `epsilon = 0.10`, bisected on `[0, h_Scott]`; share printed; "far below Scott's" dropped; test 8 checks Gaussian and log-normal at `d_c = 2, 4, 8`; cell 1 control reads at the chosen `h` | 2.1 "Bandwidth"; test 8; 5 cell 1 control |
| M2 | adopted: expected agreement `p_ok` and fail probabilities from each pipeline's own direct simulation; margin `p_ok >= 0.7`, fail probability `>= 0.95`; rule at the binomial 5% point; `O = 80` for P-ok for power 0.8 against a 0.15 loss | 5 "Expected readings", "True status", cell 1 |
| M3 | adopted: adaptive share draws on 200 direct-simulation data sets for P-ok and P-slow; expected flag rates averaged over them; P-slow tuned on the rate; report says the power is conditional | 2.3 "The flag's own power"; 5 pipelines, cell 3, budget |
| M4 | adopted: "spread raises it" removed; mutation read against `E_D[power]` at `log 1.25` plus the measured spread, floor 0.80 | 5 cell 2 |
| m1 | adopted: 80-refit ceiling | 2.6 |
| m2 | adopted: verdict rule for dropped readings, with its ideal rate | 2.1 "Readings"; test 4 |
| m3 | adopted: spread at most 0.075 with its reason, and the rate in the interval implied by the measured spread | 5 cell 2 |
| m4 | adopted: truths in the budget, timed in the pilot; `N_max` binding bound stated for the docs | 5 "Budget" |
| N1 | adopted: 8000-replication figures with their Monte Carlo SE | 2.1 "Pass probability" |
| N2 | adopted: `t` correction stated; curve printed at the `r` reached | 2.3 |
| N3 | adopted: "any power-law rate up to `n^{-1}`" | 2.3 "Flag" |
| N4 | adopted: 14 CPU-h; budget recomputed (about 820,000 fits, 256 CPU-h plus the truths) | 5 "Budget" |
