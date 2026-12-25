# X133 plan review, round 2

**Verdict: amend then implement.** The plan should not go to the independent challenge yet. One blocker and one major
come first, and the fix of the blocker needs another repeat review, because it changes the support rule and the study.
No end condition of section 2a.4 is met: the combined rule stayed below 0.0005 on every new input I ran.

Read: rev 2, plans commit `d97874fc33e6b87b2e2f32199bd2ff3849270a52`. Code: cleverly-tmle `eccc61e2`. Only the fixes and the
sections they touched were read.

New findings: 1 blocker, 1 major, 5 minors, 0 nits. Of the 16 earlier findings, 14 are closed and 2 are not (3 and 4).

"Python" is `/home/user/cleverly-tmle/.venv/bin/python` with one BLAS thread. "Fold tail" is the share of draws in which
fold 1 rejects on its own at `z_{α/(2K)}`, both signs, at the null boundary with `δ = 0.75`. My scratch scripts were deleted, so each table states its
law; the central result has a command that runs on the committed pilot.

## The 16 findings

| finding | closed? | why |
| --- | --- | --- |
| 1, TMLE inequality | yes | The bound with maxima over folds and arms is right: a pooled `ε` is `O_P(n^{-1/2}) + O(B)`. Since the weights sum to 1 and `CS_{v,a} ≤ B·Π`, `Σ w_v CS_v ≤ (arms)·B·Π`, so a rejection does falsify "`B·Π` is small against the SE". The false converse is stated |
| 2, error of `Σ̂` | yes, one sentence overstated | `I − E²` has eigenvalues `1 − e²`, so `‖I − E²‖ ≤ 1` if and only if `‖E‖ ≤ √2`. With `e = 1/x − 1` and `x > 0`, only `x < 1/(1+√2) = 0.414` breaks it. The limit statement follows from `z'z ≤ Bk` and `k log k = o(n)`. The "finite-sample version" sentence is new finding 3 |
| 3, dictionary support | **no** | The check exists and cures the two laws of round 1, but its limit lets through levels at which one fold rejects at 1.6 to 4 times nominal. New finding 1 |
| 4, level cells | **no** | L1 and L2 now use the default dictionary, and red tails have a reading. But L5 is not the hardest input. New finding 1 |
| 5, `q_bounds` | yes | Bounds, scaled learners and the 2% SE check are declared; the route row is corrected |
| 6, quadrature | yes | The mechanism and the correlations are right |
| 7, two-fold fit | yes | 2.4, the statement and 9.1 name the tested fit |
| 8, missing tests | yes | All listed. The definition of the row count is new finding 5 |
| 9, alternatives | yes | The rule, the `ey_obs` split and the roadmap section are there |
| 10, doc pages | yes | Three pages added |
| 11, `execution` | yes | `summarize` |
| 12, missing `K` | yes | Stated beside the gates |
| 13, jackknife | yes | Corrected |
| 14, budget row | yes | Marked |
| 15, 16, Condition W | yes | The name, the bounded density weight and the bounded nuisances match the TeX |

## New findings

### 1. Blocker: the 0.07 limit does not hold one fold's level, and L5 does not test the limit

The plan says that 0.07 was set on the inputs of 2a.3, that with the check the jackknife "stays below or near nominal everywhere tried", and
that a level held by 6% of rows is "the hardest input under the shipped rule". That level has a leverage of 0.033, about half the
limit. Levels between it and the limit pass the check and are worse.

The committed pilot reproduces its own rows (`pilot_dictionary.py 0.07 0 5`: 0.0005, 0.0000, 0.0142, 0.0083, 0.0063, all combined rates at most 0.0003).
The same code with a smaller level, or the same leverage at a larger `n`, gives:

```
cd rows/X133; python -c "
import sys, pilot_dictionary as P
for s, n in ((.04, 5000), (.005, 50000)):
    P.CELLS[f'level {s}, {n}'] = (P.rare_level(s, .2, .05), n, 2, 4000)
sys.argv = ['', '0.07', '13', '15']; P.main()"

level 0.04, 5000    L 0.07 | fold tail 0.0270 (nominal 0.0125) combined 0.0000 | k 1.9 leverage 0.048
level 0.005, 50000  L 0.07 | fold tail 0.0447 (nominal 0.0125) combined 0.0000 | k 2.0 leverage 0.040
```

More cells of the same law (20% treated in the level, noise 0.05 there), through the committed `run`:

| level's share | n | folds | treated rows of the level per fold | draws | fold tail | over nominal | combined |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 2.5% | 5,000 | 2 | 13 | 12,000 | 0.0054 | 0.4 | 0.0002 |
| 3% | 5,000 | 2 | 15 | 12,000 | 0.0172 | 1.4 | 0.0001 |
| 3.5% | 5,000 | 2 | 18 | 24,000 | 0.0240 | **1.9** | 0 |
| 4% | 5,000 | 2 | 20 | 24,000 | 0.0201 | **1.6** | 0 |
| 5% | 5,000 | 2 | 25 | 12,000 | 0.0173 | 1.4 | 0.0001 |
| 6% | 5,000 | 2 | 30 | 12,000 | 0.0132 | 1.1 | 0 |
| 8%, 10%, 15% | 5,000 | 5 | 16, 20, 30 | 12,000 each | 0.0040, 0.0040, 0.0023 | 0.8, 0.8, 0.5 | 0 |
| 15%, 20%, 30% | 5,000 | 10 | 15, 20, 30 | 12,000 each | 0.0005, 0.0008, 0.0008 | 0.2, 0.3, 0.3 | 0 |
| 0.35% | 50,000 | 2 | 18 | 2,400 | 0.0462 | **3.7** | 0 |
| 0.5% | 50,000 | 2 | 25 | 2,400 | 0.0471 | **3.8** | 0 |
| 1.75% | 50,000 | 10 | 18 | 800 | 0.0088 | 3.5 (7 draws) | 0 |
| three levels of 4%, errors in one | 5,000 | 2 | 20 each | 8,000 | 0.0221 | **1.8** | 0 |
| three levels of 4%, errors in all | 5,000 | 2 | 20 each | 8,000 | 0.0039 | 0.3 | 0 |
| three levels of 0.5%, errors in one | 50,000 | 2 | 25 each | 1,200 | 0.0400 | **3.2** | 0 |

**Why.** The leverage limit fixes the number of rows behind a column, about 15 to 30, whatever `n` is. The linear part of `T` is then a sum of a few rows, and no
normal limit applies as `n` grows. At the boundary the outcome error in the level grows like `√n`, so it swamps the noise. The proof's
per-fold limit assumes a leverage that tends to zero; a constant limit does not give that.

**Small noise is not needed.** I drew only the level's rows, dropping the base level's degenerate part (12,000 to 40,000 draws). This shortcut gave 0.0223, 0.0415 and 0.0444
where the full code gave 0.0201, 0.0462 and 0.0471. With 25 treated rows per fold, noise SD 1 and a propensity error of 2 on the
`1/g` scale (truth 5), the fold tail is 0.0130 at `n = 5,000` and 0.0323 at 50,000 with two folds (2.6 times nominal).

**A pooled ATE is also affected.** One level, half treated, `ĝ = 0.3` in the level, both arms adding to the bias (12,000 draws, same shortcut):

| treated and untreated rows per fold | noise | n | folds | fold tail | over nominal | combined |
| --- | --- | --- | --- | --- | --- | --- |
| 20 | 0.05 | 5,000 | 2 | 0.0312 | 2.5 | 0.0002 |
| 30 | 0.05 | 5,000 | 2 | 0.0298 | 2.4 | 0.0002 |
| 30 | 1 | 50,000 | 2 | 0.0284 | 2.3 | 0 |
| 20 | 0.05 | 50,000 | 10 | 0.0267 | **10.7** | 0 |
| 20 | 1 | 50,000 | 10 | 0.0059 | 2.4 | 0 |

**No failure found:** five covariates with a 4% level at `n = 5,000` (0 of 1,200; the level is usually dropped), and lognormal covariates with log SD 1
or 0.6 at `n = 5,000` (at most 0.0018). A lognormal covariate at 50,000 gave 0.0225, but on 400 draws only.

**What it means for the plan.** Sections 2.4 and 5 rest the level on the fold tails and give them a ceiling of 0.01875. That ceiling is broken inside the shipped
rule, while L5 would pass (401 of 24,000 allowed; probability 0.9994 at 0.0142), because it gates an easier law. At 0.0447 a fold, the union
bound allows up to 0.09 for two folds, so the stated argument does not give `α` there. The combined rule itself held: its largest rate over all these laws, both
signs, `δ` of 0.1, 0.75 and 3, was 0.00045 (9 of 20,000).

**Remediation.** Choose one route and state it in 2.3, 2.4, 2.5, 2a.3 and 5.

- *(a) Raise the support that sparse columns need.* A leverage limit alone cannot do it, since five uniform linear covariates already have leverage 0.054 at
  `n = 5,000`, `K = 10`. A separate rule for covariates with at most 4 values can: every level needs at least `r` recorded rows of each arm
  per fold. With noise 0.05 and half treated (8,000 draws) the `K = 2` tail over nominal is:

  | `r` | n = 50,000 | n = 500,000 |
  | --- | --- | --- |
  | 100 | 1.2 | 2.6 |
  | 150 | 0.8 | 1.8 |
  | 200 | 0.7 | 1.4 |

  So `r = 200` held the 1.5 ceiling throughout, and `r = 100` holds it only up to about 50,000. State the range of `n` tried, and that the user's own basis gets the same rule.
- *(b) Claim the level for the combined rule only.* Then say that the union bound is asymptotic, give the fold tails above, and gate the combined rule on the hard laws.
  The docs must not say that one fold's reading is valid at `α/(2K)`.

I recommend (a), with (b)'s wording for what lies outside the range. In both routes, move L5 to the worst law that passes the final check, found by a
search over the level's share *at the limit* and over `n`, and run it at 50,000 as well as 5,000. Extend 2a.3 with that search.

### 2. Major: L3 and L4 at n = 5,000 cannot run, because their user basis fails the plan's own check

Section 5 passes "the default's kind of spline columns plus" the function `1/(1−ĝ) − 1/(1−g)`. Section 2.5 raises `ValueError` when a user basis has leverage above 0.07 in
any fold. That function has a heavy tail (kurtosis about 9, round 1), so the basis exceeds the limit. I built it on round 1's boundary law, two folds, 400 draws a row:

| n | missing outcomes | columns | median leverage | share of draws that raise |
| --- | --- | --- | --- | --- |
| 5,000 | none | 23 | 0.103 | **1.000** |
| 5,000 | 25% | 17.5 | 0.108 | **1.000** |
| 5,000 | none | 14 (4 splines each) | 0.068 | 0.655 |
| 5,000 | 25% | 14 | 0.091 | 0.998 |
| 5,000 | none | 5 (linear) | 0.041 | 0 |
| 5,000 | 25% | 5 (linear) | 0.055 | 0.092 |
| 50,000 (40 draws) | none | 32 | 0.017 | 0 |

Remediation: declare a basis that passes in every draw. Linear columns plus the function work for L3. L4 also needs a milder law, for example a narrower range of `g`.
The design test must show that no pilot draw raises, and the study must count a raise as a failure, not drop it.

### 3. Minor: "the check in 2.5 enforces its finite-sample version" is not supported

The matrix Chernoff bound for a smallest eigenvalue below 0.414 is `k·(e^{−0.586}/0.414^{0.414})^{1/ℓ}`. At `ℓ = 0.07` and `K = 2` it is 0.085 for `k = 2`, 0.26 for `k = 6`, 0.90
for `k = 21` and 2.2 for `k = 51`, so it says nothing for the default dictionary. The bound also needs the leverage under `Σ`, while the check reads it under `Σ̂`. Say that the check is a
practical guard motivated by the bound, with simulations as its evidence. The asymptotic proof needs no change.

### 4. Minor: the demotion rule is undefined on ties, and the pilot's tie-break discards good covariates

The loop terminates: every pass lowers one finite level, and the intercept alone has leverage `1/m`, at most 0.067 after the 15-row refusal. But when two demotions are needed to cure a singular `Σ̂`,
every single demotion still has infinite leverage, and "the one whose demotion lowers it most" does not exist. The pilot then takes the first covariate. Five uniform covariates, `n = 5,000`, two folds:

| extra columns | kept |
| --- | --- |
| none | 21 columns, all splines |
| a copy of the last covariate | 6 columns: every covariate linear |
| a full one-hot of three levels | 23 columns; one dummy dropped, as intended |
| two full one-hots | 6 columns: **all five continuous covariates dropped**, only dummies kept |

The level is safe, but the test loses its power on a common encoding. Remediation: first remove linearly dependent columns within the arm by a pivoted factorization with a fixed order, then run the
leverage loop, with a stated tie rule. Give W9 the last row's input.

### 5. Minor: the 15-row refusal has two readings, and one of them reads the evaluation rows

Section 2.5 defines `m` as the arm's *training* share times `n_v`. Section 1 refuses "fewer than 15 recorded rows of an arm per fold" and prints "this fit has {m}", and W9 tests "14 rows
of an arm in a fold". 2a.2 says that an arm *absent* from a fold's evaluation rows is covered. If the refusal counts evaluation rows, that route is unreachable, and the
choice conditions on the rows the statistic averages over. Define it as `m < 15` with the training-row `m`, word the message to match, and align W9 and 2a.2. Say also which arms enter `m` and
the leverage: all arms of the treatment, or only those of the alias read.

### 6. Minor: the budget does not include the default dictionary at K = 10

On the boundary law with `n = 50,000` and ten folds, building the dictionaries, the support check and the statistic took 3.5 s per draw (40 draws, four processes), before the TMLE fit. The plan
budgets 2 s in all. L2's 8,000 draws add about 7.8 core-hours. Update the 25 core-hours after the smoke.

### 7. Minor: a red N1 has no declared reading

"Red cells" covers L1 to L5, C1 to C5, M1 and P1. N1 is gated too. Declare it with C1 to C5.

## Checks with no finding

- **Training rows only.** The knots, scaling, budget, ranking, `Σ̂` and leverage use training rows and the fold size, which is fixed before the data. Given the training rows the dictionary is fixed, so choosing it this way keeps the conditional argument.
- **`h` is in the default span.** The first spline column is redundant with the intercept, centring and scaling do not change the span, and a demoted covariate keeps its linear column. On the L1 and L2 law no draw exceeded the limit, and the readings fit the gates:

  | n | folds | draws | columns | median leverage | upper tail | combined | M1 |
  | --- | --- | --- | --- | --- | --- | --- | --- |
  | 5,000 | 2 | 4,000 | 15.6 | 0.060 | 0.0027 | 0 | 0.474 |
  | 5,000 | 10 | 1,200 | 4 | 0.040 | 0 | 0 | 0.498 |
  | 50,000 | 2 | 400 | 31 | 0.014 | 0.0050 | 0 | 0.555 |
  | 50,000 | 10 | 40 | 24.1 | 0.063 | 0 | 0 | 0.575 |

- **Sizing arithmetic.** Recomputed: 122 of 8,000 (0.986 at 0.0125), 17 of 8,000 (0.990 at 0.0012), 42 of 16,000, 401 of 24,000 (0.9994 at 0.0142, 0.937 at 0.0155). All correct.
- **L5's margin on its own law.** Enough: my 12,000 draws gave 0.0132. The pass probability falls to 0.90 at 0.0157 and 0.29 at 0.0172, which is two standard errors above the pilot, so the planned 10,000-draw pilot is needed. The trouble is the choice of law, not the margin.
- **Can the gates fail?** L1 to L5 and M1 can. C1 to C5 are nearly certain to pass, and the plan says so.

## Statements to change with finding 1

- 2.3: "stays below or near nominal everywhere tried".
- 2.4: "the check in 2.5 enforces its finite-sample version" (finding 3).
- 2.5: the reason given for 0.07.
- 2a.3: "hardest input under the shipped rule".
- 5: L5's law, its expected rate and its sizing.

## Remediation (plan rev 3, 2026-12-25)

All seven findings are adopted.

| finding | sections changed | what changed |
| --- | --- | --- |
| 1 | 2.3, 2.4, 2.5, 2a.3, 5, W13 | both routes. (a) Every column needs `r_n` effective rows of each arm per fold, growing with `n`; this extends to splines, linear columns and a user basis. (b) The level is claimed for the combined rule only, because no finite row requirement cures the fold tail: a search at the limit gave 0.0271 with 267 rows and 0.0294 with 178, against the review's 0.7 to 0.8 times nominal, which used another error size. L5 is that worst law, at both sizes, gated on the shipped decision, with its fold tail reported |
| 2 | 5 | L3 and L4 use linear columns plus the function; L4 has a narrower `g`; a raise counts as a failed draw |
| 3 | 2.4 | the check is called a practical guard, with simulation as its evidence |
| 4 | 2.5, W9 | a fixed-order independence step before the leverage loop, and a tie rule |
| 5 | 1, 2.5, 2a.2, W9 | `m` is defined on training rows, for the arms of the alias read |
| 6 | 5 | budget 33 core-hours |
| 7 | 5 | N1 has a declared reading |
