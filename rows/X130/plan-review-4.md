# X130 plan review 4 (rev 4)

**Verdict: amend then implement.** Plan read at plans main `7f7bdca8` (`rows/X130/plan.md`
rev 4), against rev 3 at `8b27516f`; code at cleverly-tmle `69f2ff1e`. Reviewer: Opus repeat plan
review, 2026-11-30. Narrow scope: review 3's findings, its remediation table, and what the rev 4
diff touched, read against the sections it did not touch.

Counts: **0 blockers, 2 majors, 3 minors, 3 nits.**

Rev 4's arithmetic is right throughout. The O = 80 binomial points, the 26-of-30 point, the
mutation and size figures, the pass rates, the `t` correction, the `N_max` bound and the budget
table all recompute. All twelve review 3 findings are addressed, and ten are resolved outright. Two
of the new mechanisms fail on the study's own inputs:

- The sibling-share bandwidth rule works on one-cell laws at `d_c = 2` and `4`. L1, though, has
  two binary columns, so its nearest neighbours are found within four cells. There the share at
  `h_Scott` is 0.13 to 0.18 at `n = 1000`, so the rule always hits the cap. Cell 1's red-cell
  reading is stated only "at a sibling share of at most `epsilon`", so it cannot fire on L1, and
  test 8 has no cell case (M1).
- `p_ok` is estimated by resampling a 2000-draw direct simulation. Its Monte Carlo error (SD 0.08
  to 0.16, biased low by 0.05 to 0.08) is larger than the 0.15 fidelity loss that `O = 80` is
  sized against, and it is not carried into the rule. So the rule is too lax on average and too
  strict in the tails (M2).

Scratch scripts are in `/tmp/claude-0/x130-review4/`.

## Verified rev 4 claims

| claim (plan section) | verdict |
| --- | --- |
| sibling share falls with `h`; rule reaches 0.10 below `h_Scott` on one-cell laws at `d_c = 2, 4` | correct (`sib.py`, three seeds). Gaussian `h/h_Scott` 0.39-0.44 (d=2), 0.79-0.91 (d=4) at `n = 1000`; log-normal 0.26-0.29, 0.59-0.73. At `n = 4000` all lower |
| `d_c = 8`: cap | Gaussian always capped (share at `h_Scott` 0.15-0.16 at `n = 1000`, 0.12 at 4000); log-normal borderline at `n = 1000` (2 of 3 seeds capped, share 0.10-0.12), reached at 4000 (`h/h_Scott` 0.87-0.92). The rule's cap branch handles both |
| sibling share 0.59 at `h = 0` | 0.63-0.65 (N1) |
| bisection well-posed | yes: with a fixed draw the share is a step function in `h` that is monotone up to noise. Seed-to-seed spread of the chosen `h` is about ±10% |
| pass rates 0.927 / 0.904 per generator, 0.859 / 0.818 both, MC SE about 0.003 | correct (20,000 replications: 0.927-0.929 / 0.907; `pass_rates.py`). The plan's coverage keyword moves them by at most 0.002 |
| 0.967 without the bias reading | correct (0.966-0.969 at `V_T` = 0, the stop, and `0.01 s^2`) |
| `O = 50`: point 35, 0.28 at 0.65 | correct (0.969 at 0.80; 0.280) |
| `O = 80`: point 58 at 0.80 (0.96 / 0.10 at 0.65); point 49 at 0.70 (0.96 / 0.16) | correct (0.961 / 0.097; 0.964 / 0.156). The worst pass probability at `p_ok - 0.15` over `p_ok` in [0.70, 0.82] is 0.165, so power is at least 0.835 on the whole margin, given an exact `p_ok` (but see M2) |
| 0.63 at bias 0.05 s, 0.50 with SE ratio 0.95 as well | correct (review 3 `pass.py`: 0.627, 0.501) |
| `O = 30` at 0.95: point 26 | correct (`P(X >= 26)` = 0.984; `P(X >= 27)` < 0.95) |
| mutation: 0.934 / 0.887 / 0.842 at sd 0 / 0.05 / 0.075; floor 0.80 = 0.842 less its margin | correct (`0.842 - 1.645 sqrt(0.842 x 0.158/200)` = 0.800; `P(obs >= 0.80)` = 0.954) |
| size: spread at most 0.075 is where a valid pipeline rejects at 0.20 | correct (0.199 at 0.075). The spread estimate's SE at 0.075 is about 0.007 with `O = 200`, `R = 120` |
| P-slow: 0.975 with no scatter, 0.69 at scatter 0.1 SE | correct (0.975, 0.687) |
| `t` correction: 0.018 at `r = 5`, 0.025 at `r = 40` | correct |
| `N_max` binds once `n Var(contribution)/Var(IF)` exceeds about 12,500 | correct (`N = 4000 n Var(c)/Var(IF) <= 5 x 10^7`) |
| budget: 640,000 / 40,000 / 32,000 / 96,000 / 12,000 fits, about 820,000; 222 / 14 / under 5 / 13.3 / 1.7 CPU-h, about 256 | correct (255.6). Cell 2's "under 13" is 13.3 (N2) |
| 1360 truth populations | correct (`(80 + 30 + 30 + 30) x 2 x 4`; P-mem's empirical arm has an exact truth) |
| rev 4 on plans main | correct (`7f7bdca8`) |

## Findings

### M1 (major). On L1's cells the bandwidth rule always hits the cap, and cell 1's red-cell reading cannot fire

Location: section 2.1, "Bandwidth"; section 4, test 8; section 5, cell 1, "Control"; Law L1.

The sibling is defined within the cell ("continuous part, same cell"), and the cap is
`h_Scott = n^{-1/(d_c+4)}` at the full `n`. L1 has four continuous and two binary columns, so a
draw is searched for neighbours within four cells of about `n/4` rows each. In smaller cells the
real neighbours are farther apart, so siblings stay nearest for longer. `sib_cells.py` and
`sib_cells2.py` (Gaussian, whitened, three seeds) give:

```
n = 1000, one cell:              share at h_Scott 0.06-0.08, h/h_Scott 0.81-0.92 (reached)
n = 1000, 4 equal cells:         share at h_Scott 0.15-0.18 (cap)
n = 1000, cells 0.5/0.3/0.15/.05: share at h_Scott 0.13-0.17 (cap)
n = 4000, 4 equal cells:         share at h_Scott 0.11-0.12 (cap)
n = 1000, 4 cells, share at 1, 1.25, 1.5, 2, 3 x h_Scott: 0.172 0.116 0.078 0.036 0.012
n = 4000, 4 cells:                                         0.105 0.065 0.043 0.020 0.008
```

So the default tool on the study's own law always takes the cap. It prints "the near-copies were
not reduced to `epsilon`" at both `n`, with a sibling share of about 0.17 at `n = 1000`. Cell 1's
control is read at that `h`. Its declared red-cell reading is conditional on "a sibling share of at
most `epsilon`", which L1 never reaches, so the plan does not say what a non-drop means. Test 8
checks only one-cell laws, which is the case where the rule works.

Fix:

- Make `epsilon` reachable on laws with discrete cells. One option: bisect on `[0, 2 h_Scott]`,
  which reaches 0.10 at about 1.3 to 1.5 `h_Scott` on L1. Another: take the cap per cell as
  `n_c^{-1/(d_c+4)}`, but check that it reaches 0.10, since `(n/4)^{-1/8}` is only 1.19 `h_Scott`.
  Either way, state the cap that is chosen and the reason for it.
- Have the declaration record L1's share at the chosen `h`. Add a branch to the red-cell reading
  for a share above `epsilon`: the control is then read at the share reached and named as
  inconclusive for the memorization claim.
- Add to test 8 a case with at least four discrete cells.

### M2 (major). `p_ok`'s Monte Carlo error from 2000 direct draws is larger than the loss the rule is sized against

Location: section 5, "Expected readings from the direct simulation"; "True status" (margin
`p_ok >= 0.7`); cell 1, first bullet (`O = 80`, power 0.8 against a loss of 0.15).

`p_ok` resamples `R = 400` of the pipeline's 2000 `(psi, SE)` pairs 10^4 times. The 10^4
resamples remove only the resampling error. The 2000-draw sample itself fixes the bias at `b_hat`,
whose SD is `s/sqrt(2000) = 0.022 s`, and the SE ratio at a value with SD of about 0.016. The
pass probability is concave in the bias near zero, and in the resampled bias reading the spread of
`b_hat` adds to that of a 400-mean. So `p_hat` is noisy and also biased low. `pok_mc.py` uses a
vectorised copy of `band_readings`, checked equal to it on 200 sets. It runs 60 direct
simulations per case and 2000 resamples each:

```
true pipeline             true p_ok   p_hat mean   p_hat SD   rule pass under a perfect tool: mean, 10th pct, P(< 0.80)
bias 0,    ratio 1.00     0.822       0.740        0.078      0.985  0.958  0.00
bias 0.03, ratio 0.97     0.728       0.646        0.160      0.885  0.569  0.20
bias 0.05, ratio 1.00     0.621       0.569        0.139      0.815  0.339  0.32
```

The effects:

- The margin `p_ok >= 0.7` is judged on a number with SD 0.08 to 0.16.
- At the average `p_hat`, the rule's 5% point drops, for example to 53 instead of 60 for the
  ideal pipeline. Its power against a 0.15 loss then falls from 0.84-0.93 to 0.35-0.48 (0.623,
  0.655 and 0.515 pass at `p_true - 0.15`).
- In a fifth to a third of direct simulations of a non-ideal P-ok, a perfect tool passes the rule
  with probability below 0.8.

So the rule's stated 95% and its power against a 0.15 loss do not hold. Cell 3 carries its
200-data-set Monte Carlo error into its interval. Cell 1 does not.

Fix: give `p_ok` a precision that is small against 0.15, and carry what remains into the rule.

- Run P-ok's direct simulation at, for example, 20,000 draws per law and `n`. In `pok_mc_n.py`
  this cuts the SD of `p_hat` to 0.016-0.049 and its bias to under 0.01. It adds about 72,000
  fits and 25 CPU-h.
- Set the rule at the 5% point of the predictive count `Bin(O, p)`, with `p` drawn from
  `p_hat`'s sampling distribution (an outer bootstrap of the direct simulation). Choose `O` for
  power 0.8 under that predictive law.
- Judge the margin on `p_hat`'s lower confidence bound.
- The fail probabilities of P-mis and P-ins need the same check, though their distance from the
  band makes it small.

### m1 (minor). "The conditional flag probability" is not observable, and its plug-in double-counts the share-draw noise

Location: section 5, "Expected readings" (last sentence); cell 3, P-slow and P-ok bullets.

Each of the 200 subset data sets gives one `Delta_hat_D` and `hw_D`, not `Delta_D`. The natural
plug-in, `Phi((|Delta_hat_D| - 0.15)/sd)`, adds the share-draw noise a second time
(`drift_plugin.py`):

```
                 true rate   plug-in   realised flags
P-slow, tau 0    0.975       0.917     0.975
P-slow, tau .05  0.813       0.792     0.814
P-ok,   tau .075 0.058       0.071     0.058
```

The bias is up to 0.06. It is small against cell 3's interval except at `tau` near 0, where it
moves the centre of the P-slow interval check. Fix: define the expected rate as the share of the
200 subset data sets that the drift tool flags. That share is an unbiased estimate of the rate
cell 3 observes, with Monte Carlo SE `sqrt(p(1 - p)/200)`. Alternatively, state a deconvolved
estimator.

### m2 (minor). Test 4's text does not pin the new verdict cases

Location: section 4, test 4; section 2.1, "Readings" ("Test 4 pins each case").

"Readings" now has three cases: the bias reading dropped, the bias and coverage readings dropped,
and all three dropped (no verdict). Each prints its own ideal rate. The remediation table gives
test 4 as where this is pinned, but test 4's text is unchanged: it checks only that a low ceiling
leaves the bias reading without a verdict. Fix: list the three cases in test 4, with the verdict
and the printed ideal rate of each (0.967 for SE ratio plus coverage, computed the same way).

### m3 (minor). The cap binds for any user with eight or more continuous covariates, and the docs do not say so

Location: section 2.1, "Bandwidth"; section 7 (docs).

On one cell, Gaussian, `n = 1000`, the share at `h_Scott` is 0.15 at `d_c = 8`, 0.22 at
`d_c = 12` and 0.32 at `d_c = 20` (`sib.py`, `sib_cells.py`). With cells it is higher (M1). For
typical applied data the default therefore always reports that near-copies were not reduced.
Cell 1's control, on `d_c = 4`, does not speak to that regime. Fix: whichever cap M1 adopts, have
the technical reference state the `d_c` (and the cell sizes) at which it is expected to bind, and
the share there. Have the user guide say what the warning means for a memorizing learner.

### N1 (nit). The sibling share at `h = 0` is 0.63, not 0.59

Location: section 2.1, "Bandwidth".

At `h = 0` every drawn unit that has a copy has its copy as its nearest neighbour, so the share is
`1 - e^{-1} = 0.63`. That is the 63% the next bullet ("Reason") states. Measured: 0.63-0.65.
Review 3's 0.59 came from its tie handling. Fix: "0.63 at `h = 0`".

### N2 (nit). Cell 2's CPU-h

Location: section 5, "Budget".

`96,000 x 0.5 s` is 13.3 CPU-h, not "under 13". The total of 256 already uses 13.3.

### N3 (nit). The drift subset's law is not named

Location: section 5, "Pipelines".

"200 of the 2000 data sets at `n = 1000`" does not name L1. The budget's `2 x 200` assumes one
law, which is cell 3's. Fix: "on L1".

## Review 3 findings: status

| finding | status in rev 4 |
| --- | --- |
| M1 bandwidth criterion | resolved for one-cell laws: the sibling-share rule is well-posed, monotone up to noise, reaches 0.10 below `h_Scott` at `d_c = 2, 4`, and caps honestly at `d_c = 8`. It does not reach 0.10 on L1's cells, which leaves cell 1's control without a reading (M1) |
| M2 ideal-pipeline P-ok rule | resolved in form: `p_ok` from the pipeline's own draws, the rule at its 5% point, `O = 80` for power. `p_ok`'s own Monte Carlo error is not carried (M2) |
| M3 drift scatter | resolved: subset of 200 with adaptive draws, rates averaged, tuned on the rate, report sentence. The estimator of the conditional probability is m1 |
| M4 mutation floor | resolved: sign corrected, floor 0.80 verified (`P(obs >= 0.80)` 0.954 at the largest admitted spread) |
| m1 80-refit ceiling | resolved |
| m2 verdict at dropped readings | resolved in section 2.1 (0.967 verified); test 4's text is m2 |
| m3 size margin | resolved: spread at most 0.075 with its reason, interval with the spread's error |
| m4 truth cost and reach | resolved: 1360 populations in the table, timed in the pilot; the 12,500 bound is verified |
| N1 replication count | resolved (20,000 replications agree) |
| N2 `t` correction | resolved |
| N3 power-law wording | resolved |
| N4 CPU-h | resolved (14) |

## Commands

```
git -C /home/user/cleverly-beta-plans diff 8b27516f 7f7bdca8 -- rows/X130/plan.md
sed -n 330,410p /home/user/cleverly-tmle/src/cleverly/validation/_readings.py

cd /home/user/cleverly-tmle
.venv/bin/python -I /tmp/claude-0/x130-review4/sib.py            # sibling-share rule, Gaussian/log-normal, d_c 2/4/8, n 1000/4000
.venv/bin/python -I /tmp/claude-0/x130-review4/sib_cells.py      # with L1's four cells; d_c 12, 20 (M1, m3)
.venv/bin/python -I /tmp/claude-0/x130-review4/sib_cells2.py     # L1 cells: share against h/h_Scott (M1 fix)
.venv/bin/python -I /tmp/claude-0/x130-review4/binom.py          # O = 50/80/30 points and power; mutation floor; budget
.venv/bin/python -I /tmp/claude-0/x130-review4/pass_rates.py     # ideal pass rates, 20,000 reps; without the bias reading
.venv/bin/python -I /tmp/claude-0/x130-review4/pok_mc.py         # p_ok from a 2000-draw direct simulation (M2)
.venv/bin/python -I /tmp/claude-0/x130-review4/pok_mc_n.py 20000 # the same at 20,000 draws (M2 fix)
.venv/bin/python -I /tmp/claude-0/x130-review4/drift_plugin.py   # plug-in vs realised flag rates (m1)
```

Every script ran in under 15 seconds.

## Remediation (plan rev 5, 2026-11-30)

Every finding was adopted; section numbers are those of `plan.md` rev 5.

| finding | outcome | where |
| --- | --- | --- |
| M1 | adopted: bisection on `[0, 2 h_Scott]`; red-cell branch for a share above `epsilon` (inconclusive, L1 changed before the run); test 8 adds four-cell laws | 2.1 "Bandwidth"; test 8; 5 cell 1 control |
| M2 | adopted: P-ok direct simulation at `R = 20000`; `p_hat_ok`'s sampling distribution by bootstrap; rule from the predictive count distribution; margin on `p_hat_ok`'s 5% lower bound | 5 pipelines, "Expected readings", "True status", cell 1; budget |
| m1 | adopted: cell 3 reads the share of 200 direct-simulation data sets the tool flags, against each pipeline's true status; bounds 0.74 and 0.15 | 5 cell 3 |
| m2 | adopted: test 4 pins the dropped-reading cases | test 4 |
| m3 | adopted: cap binding at many continuous covariates stated for the docs | 2.1 "Bandwidth" |
| N1 | adopted: 0.63 | 2.1 "Bandwidth" |
| N2 | adopted: about 13 | 5 "Budget" |
| N3 | adopted: drift subset on L1 | 5 pipelines |

Budget now about 887,000 fits and 280 CPU-h plus the truths.
