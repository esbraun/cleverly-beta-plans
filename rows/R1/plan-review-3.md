# R1 plan review 3 (plan rev 3)

**Verdict: amend then implement.**

Plans commit read: `7fd653e0` (`rows/R1/plan.md` rev 3, `plan-review-2.md` with its remediation
table, `proto/rev3/`, `proto/review2/`). Diff read: `git diff 43e6abad 7fd653e0 -- rows/R1/plan.md`.
Code read at cleverly-tmle `305c37c` (`interventions/policy.py` 428-760, `study.py` 565-590 and
3835-3855). Scope: the review-2 fixes and the text they touched. Unchanged sections and the
accepted decisions (v2 governs, targeted SE, R-P1, degenerate direction, pooled `epsilon`, TMLE
engine, no compatibility code, v5 locators, the review-1 fixes and the rev-2 fixes review 2 found
holding) were not reopened.

Counts: **0 blockers, 1 major, 3 minor, 2 nits.**

Reviewer scripts are in `rows/R1/proto/review3/`. Each runs from any directory with
`/home/user/cleverly-tmle/.venv/bin/python <script> [args]` and loads `proto/rev3/common.py`:

- `fluct.py R`: D-Qwrong and C-additive bias with the logistic fluctuation solved, and the
  influence-function variance at the wrong `Q`. About 3 minutes at R = 100.
- `flexmut.py`: the `FLEX` design test's mutation witness at the rev-3 knot rule. About 10 s.
- `flexspan.py`: `FLEX`'s limit error with and without a non-polynomial outcome term. About 10 s.

**Re-runs.** Every rev-3 number that the fixes rest on reproduced exactly with the plan's own seeds:

- `napoint.py NA 200` and `napoint.py DL 200`: the error table in 2.4, the CV selection counts,
  the additive per-draw floors (0.263 and 0.309, smallest excess +0.0035), the D-Qwrong and
  C-additive table in 5.2, and the slopes in 5.3.
- `gridedge.py 100`, `flexvar3.py`, and `flex.py 20` (parts A and B).

## Review-2 findings

| finding | fix holds? | note |
| --- | --- | --- |
| B-1 slope gate | **holds** | The level gate on DL-na at 0.20 cannot fail by design. The D-sieve means at n = 4,000 are 0.127 (per-draw SD 0.020) and 0.160 (SD 0.074), so the 99% upper bounds at R = 3,200 are 0.128 and 0.162. It cannot pass for R-additive: each per-draw error is at least that draw's exact floor (a projection identity in the same norm), and the floors are 0.263 and 0.309 in all 200 draws. The control's failure is therefore certain, and no power analysis is needed. The statistic is declared. Demoting the slope to reporting is right: on DL the additive slopes are -0.21 and -0.35, against -0.35 and -0.35 for D-sieve. Remaining limit, which the plan states (5.3, "Can the level gate..."): the gate detects only gross non-density, for example a dictionary with a floor below 0.20 or a `J` that never grows. No finding |
| B-2 `FLEX` inconsistent | **holds as consistency; see new M-1 on representativeness** | The summed-loss penalty vanishes (`common.py` `ridge_logit`: `lam/m` per unit mass, matching 5.1). The limit errors are at most 0.0001 per arm and rung, and below 1e-5 on DL-mtp. Finite-sample errors are 0.064-0.091. The remainders are within 1.3 MC SE of 0, and that reproduces. The knot rule gives `k = 0, 1, 2` at 900, 1,800 and 3,600 (checked). The 0.005 limit-error bound catches the mutation: the rev-2 per-observation penalty at the **rev-3** knots has limit errors 0.026-0.072 (`flexmut.py`). The remainder clause beside it is inert (m1) |
| B-2 re-derived readings | **holds** | `flexvar3.py`: C-fixed limit ATE bias +0.0005 to +0.0006 SD, SE ratio 1.033-1.037. R-additive +0.0015 to +0.0017 SD, 1.053. Both are as stated in 2.7, 5.3 and the cell table. "Limit bias exactly 0" no longer appears. Each reading is the first-order term at `FLEX`'s population limit, which the plan's wording now says |
| M-1 D-Qwrong gate | **holds** | Reproduced: the UB/`tau` ratios are at most 0.72 (`ey1`, n = 1,000) and at most 0.55 elsewhere. The `min(LB, L)` construction and C-additive's detection check are sound. The detection margin is large: LB 0.0095 against `L/2` = 0.0053 on `ey1`, and wider on `ey0` and `ate`. The prototype's statistic omits two effects, so I checked both. (a) Fluctuation: the logistic `epsilon` given the fitted `alpha` (-0.02 and +0.04) moves the D-Qwrong bias by at most 0.00014, within MC error, and moves C-additive's by under 0.00003 (`fluct.py 100`). (b) Half-widths: the prototype uses the efficient SD, but the realized SD under the wrong `Q` is larger. The influence-function variances at `Q-bar` are 0.485, 0.625 and 1.095 against 0.481, 0.594 and 1.052, so the half-widths grow by at most 2.6%. Neither moves a ratio past 0.75. No finding |
| M-2 penalty scale | **holds** | D20 now makes an empirical choice. The grid `{5/4, 1, 3/4, 1/2, 3/8, 1/4}` brackets the D-sieve optimum on both arms of NA and DL. Every `scalarpen.py` row is reported. The lower edge costs nothing in error (`gridedge.py`: 0.124, 0.125, 0.130), but CV selections pile up there (nit N1). Finite union: Assumption 5 still holds. `planned_fits` counts `6 x 5 + 6` |
| m1 MTP row | **holds, with one gap** | The split matches `policy.py`. `Piecewise` refuses a capped piece (620-627). `ModifiedPolicy` carries `pieces`/`apply`/`randomizer` (692-760). The categorical and randomized forms go to R-G6, whose text now names them. Identity pieces are not routed (m2) |
| m2 treatment missingness | **holds** | `treatment_missingness` is a field of the point functional (`study.py:3847`). The docstring (`study.py:575-580`) confirms that the composite indicator is supported only on in-sample TMLE/DRTMLE/CTMLE fits, so the refusal reason and the alternative are accurate. Every shipping predicate requires `None`. T-REF-ALL has the fixture |
| m3 cosine trade-off | holds | The like-for-like table is cited, and the 40% figure matches 0.126 against 0.089 |
| m4 scope, contingency | **holds, one overstatement** | The R-D4 examples check: 1 + 4^6 = 4,097 and 1 + 4·4^5 = 4,097. At `J = 5`, 1 + 2·5^5 = 6,251 refuses and 1 + 7·5^4 = 4,376 refuses, while 6·625 + 1 = 3,751 is accepted. Budgets: 67 + 142 + 58 + 19 = 286, pilots 37.1, 323 estimated. Budgeted: 85 + 20 + 178 + 17 + 75 + 9 + 25 + 2 = 411, plus 48 = 459. The 8.2 figures (30/39 and 7/9, each doubled for extensions) match the 48. The riesz-direct per-replicate sum is 160.4 s, which gives 142.6 CPU-h. The evidenced `p` is overstated (m3) |
| N1-N3 | hold | |

## New findings

### M-1 (major). `FLEX` at the ladder is a fixed, correctly specified polynomial GLM, so the direct cells never pair the representer with a flexible outcome fit, and 6.4's "consistent outcome fit" claim outruns the evidence

**Evidence.** 5.1 (`plan.md:989-991`) states that on DL-point, DL-mar and DL-na every logit is a
degree-2 polynomial and "lies in the span at every `k`". At `k = 0`, which is the rule's value at
n = 1,000, `FLEX` is a logistic regression on 16 tensor cubic polynomials per `W3` cell. That model
already contains `Q_0`:

- The limit error is 0.0001 at `k = 0, 1, 2` and 0.0000 at `k = 4, 8` (`flexspan.py`, declared
  DL-point). The knot growth that makes `FLEX` "a consistent sieve" (`plan.md:988`) does no work
  on any gated law.
- The finite-sample error is pure estimation variance of a 32-72-parameter MLE: 0.084, 0.073,
  0.064 while `p` grows 32, 50, 72 (`flex.py 20`).

Systematic outcome-side error (approximation and regularization bias that correlates with the
Lasso representer's shrinkage bias) never occurs. That product is the term 2.7's
approximation-rate condition controls and the one the rev-2 `FLEX` exposed (+0.22 SD,
`review2/flexrem.py`). The 0.005 limit-error bound also forbids any law where `FLEX` would really
approximate. Add the term `g` already has, `0.6 sin(pi W1)`, to DL-point's outcome logit: `FLEX`'s
limit error becomes 0.0052 and 0.0053 at `k = 0` and 0.0052 and 0.0050 at `k = 1` (`flexspan.py`).
That fails the bound at two of three rungs, although the error is harmless and falls to 0.0006 at
`k = 2`.

So `riesz-direct` evidences the direct representer beside a near-parametric, unbiased outcome fit.
That is the same regime as `riesz-point`'s D-both, with more columns. Yet 5.3 is titled "beside a
flexible outcome fit" (`plan.md:1110`), and 6.4 labels "direct with the default dictionary and
tuning and a consistent outcome fit" supported (`plan.md:1348`). Users run Super Learner or
boosting, whose error converges slower and is biased. Their fits get the supported label on no
evidence from that regime. The plan says this in one line (`plan.md:1012`, "not beside a slow
one"), but neither the support row nor the study title carries it.

**Remediation.** Make one change; option 1 is preferred.

1. Give one gated `riesz-direct` law an outcome logit outside `FLEX`'s span at every finite `k`, so
   that `FLEX`'s limit error is nonzero, falls with `k`, and has a bias component. Use a kink or a
   threshold, for example `0.8 max(0, W1)` or `0.6·1(W2 > 0.3)`; a smooth `sin` is approximated
   too well. Replace the fixed 0.005 bound with a declared rate check:
   - the limit error is positive at every rung and decreases across the rungs;
   - the limit error times the pilot's mean `||alpha-hat - alpha_0||` stays below a declared share
     of the 0.25-SD gate, for example 0.10 SD.

   The design test computes both.
2. Alternatively, add a reporting cell (or a gated cell, if the pilot supports it) with a cheap
   real learner, for example sklearn `HistGradientBoostingClassifier` at fixed hyperparameters on
   `(W, A)`. Use n = 4,000 on DL-point and report bias, SE ratio, coverage and the remainder.
3. At minimum, narrow the claim. In the 6.4 support row and the 5.3 title, say "studied beside a
   correctly specified outcome fit of moderate dimension (`FLEX`); not studied beside a
   data-adaptive learner whose error converges slower or is biased". Have the
   technical-reference evidence section say the same.

### m1 (minor). The design test's "implied remainder" clause with `alpha-bar_p` cannot fail, so it is not a check

`plan.md:1009-1011` requires `|E[(alpha-bar_p - alpha_0)(Q_0 - Q-bar)]| <= 0.05` SD and calls the
rev-2 penalty its mutation witness. At the rev-3 knots the rev-2 penalty gives limit errors of
0.026-0.072, which fail the 0.005 clause. Its implied remainder is only -0.0024 to +0.0183 SD
(`flexmut.py`), which passes. Even at the rev-2 knots, `flex.py` part A prints at most 0.003 SD on
DL. The projection `alpha-bar_p` is within 0.05 of `alpha_0`, so the product is negligible for any
outcome limit. The rev-2 failure (+0.22 SD) came from the fitted representer's shrinkage. Only the
0.005 clause is a witness.

**Remediation.** Replace `alpha-bar_p` in that clause with the fitted representers from the
calibration pilot: the mean over pilot draws of `E[(alpha-hat - alpha_0)(Q_0 - Q-bar)]`. The pilot
stores `rho`, scales and knots, so the design test can compute it. Otherwise, drop the clause and
call the limit-error bound (or M-1's rate check) the sole witness.

### m2 (minor). Identity pieces and multi-piece `ModifiedPolicy` fall through the MTP routing

There are two gaps.

- **Identity pieces.** The shipped row requires `Piece`s "each with its declared `inverse` and
  `derivative`" (`plan.md:172`). `Piece` requires neither for an identity piece
  (`policy.py:446-452`, `map=None`). The class docstring's own example, "halve above 4", is
  `Piece(-inf, 4.0)` followed by one mapped piece (`policy.py:705-712`). It matches neither MTP
  row, so it reaches R-G6. R-G6's condition text names none of the reasons it would then have (a
  longitudinal node, an atom, a tuned cap, a vector dose, a randomizer, a label map), so the
  refusal misstates its cause.
- **Undecidable support label.** 6.4 (`plan.md:1365`) makes "a smooth continuous
  `ModifiedPolicy` of `Piece`s" the only supported direct MTP. "Smooth" is not decidable from the
  object, and a multi-piece `ModifiedPolicy` has ratio jumps at its breakpoints, just like
  `Piecewise`.

**Remediation.** Admit identity pieces in the second MTP row (inverse the identity, derivative 1).
Define the supported label by a predicate the engine can evaluate: exactly one non-identity `Piece`
whose interval covers the declared `Support`, as P-smooth does. Make every other `ModifiedPolicy`
experimental under direct. Add a T-REF-ALL fixture with an identity piece.

### m3 (minor). The evidenced dimension "`p <= 101`" is not what the studies reach

`plan.md:1351-1352` says the default was "studied with at most two continuous history columns and
at most four joint categorical levels per stage (`p <= 101`)". No study combines the two:

| studies | `d_c` | `L` | `p` |
| --- | --- | --- | --- |
| point, direct, weak-overlap and MTP laws | 2 | 2 | 33 at `J = 4`, 51 at `J = 5` |
| `riesz-regimen` node 2 | 1 | 4 | 17 at `J = 4`, 21 at `J = 5` |

The largest studied `p` is therefore 51, and `d_c = 2` with `L = 4` is never run. The 101 comes
from the cost prototype, not from a study.

**Remediation.** Have the support row, the technical-reference table and 2.4 say "two continuous
columns with two levels, or one with four (`p <= 51`)".

### N1 (nit). The CV selections pile up at the grid's lower edge; say so next to "does not bind"

On NA's treated arm at n = 4,000, CV picks 1/4 in 103 of 200 draws. For the additive dictionary
on DL's treated arm it picks 1/4 in 193-200 of 200 draws at every rung (`napoint.py`). The error
cost is nil (`gridedge.py`), so the conclusion stands. The sentence at `plan.md:354` should report
the selection pile-up too, so a reader of the pilot's selection counts is not surprised.

### N2 (nit). The `FLEX` span statement holds in `u = (W+1)/2`, not in the empirical ECDF the learner uses

`plan.md:989-990`: the logit is a polynomial in `W`, hence in the population ECDF. The fitted
basis uses the training-fold ECDF, so in finite samples the span holds only approximately, as on
DL-mtp. Add a clause saying so.

## Checks with no finding

- **DL-na level gate.** It reads the stored representer only, so an outcome-side defect cannot
  move it. The threshold sits 0.07 and 0.04 above the D-sieve means, and 0.063 and 0.109 below the
  floors. R-additive's per-draw floor and error both use the fold's own ECDF in the gate's norm.
- **D-Qwrong paired gate and C-additive detection.** The first-order statistic survives the
  fluctuation and the wrong-`Q` variance (table above). With one `epsilon` per arm, the 2-D joint
  fluctuation decouples, because the clever covariates have disjoint supports. A wrong-truth
  harness error shifts both cells, and the `min(LB, L)` construction keeps `tau` from loosening.
  The pass margin at the tightest cell is `(tau - |mean|) / SE` of about 3.4 at R = 3,200.
- **c1 grid.** It reproduces, and the inner `r` uses `n_inner` (`common.py` `path`). T-PENSCALE
  pins the grid and the appendix keeps four values, so `planned_fits` is consistent.
- **R-G6 and R-G8.** The texts, positions in the ordered catalog and alternatives match the code,
  apart from m2.
- **Cost.** `cost6.py` stays below the rev-2 bounds, as cited. `flexcost.py` gives 0.03-0.22 s
  against a 1 s budget.

## Remediation (plan rev 4)

Plan `rows/R1/plan.md` rev 4, 2026-11-29. New prototype: `rows/R1/proto/rev4/kink.py R`. It runs
from any directory with `/home/user/cleverly-tmle/.venv/bin/python` and loads
`proto/rev3/common.py`; the numbers below come from `kink.py 40` and take about 15 minutes
single-threaded. Adopted 6 of 6.

| finding | decision | where |
| --- | --- | --- |
| M-1 | adopted, option 1 (and option 3's scope text). DL-point (and so DL-mar) gains the outcome term `1.6 max(0, W1 - 0.2)`, a kink at `u = 0.6`, off every knot at the ladder. `FLEX`'s limit error is 0.0058/0.0047, 0.0048/0.0044, 0.0026/0.0021 (treated/control) at `k = 0, 1, 2`: positive and falling. The fixed 0.005 bound is replaced, on DL-point and DL-mar, by a rate check: positive at every rung and strictly falling across the three. It stays at 0.005 on DL-na and DL-mtp, where `Q_0` is in the span. Finite-sample remainder with the fitted `FLEX`: +0.06, -0.04, -0.03 SD (MC SE 0.09, 0.03, 0.03). C-fixed's expected reading is re-derived on the kinked law: -0.0008, +0.0031, +0.0018 SD, SE ratio 1.030-1.033. New truths: ATE 0.1533, efficient variance 1.099, quadrature split at the kink. Two alternatives were rejected on measurement. The threshold `0.6 1(W2 > 0.3)` has a limit error that rises from `k = 1` to 2 (0.0134 to 0.0138), so it fails the rate check by design. The `sin` term is approximated too well (your `flexspan.py`). The study title is now "beside a sieve outcome fit". The direct support row and the technical-reference evidence section say the studies cover GLMs and the `FLEX` sieve, not Super Learner or boosting | 5.1 `FLEX` bullets; 5.3 title, DL-point law, C-fixed row; 2.7; 6.4; 7.1 |
| m1 | adopted (first remedy). The `alpha-bar_p` clause is replaced by an outcome-limit remainder with the **fitted** default representers: the mean over draws of `E[(alpha-hat - alpha_0)(Q_0 - Q-bar)]`, at most 0.10 SD per gated estimand and rung. A new representer-only pilot supplies the fits: 200 draws at n = 1,000 and 2,000, 2.4 CPU-h. The n = 4,000 calibration pilot covers that rung. Declared law: +0.0022, +0.0113, +0.0029 SD (Cauchy-Schwarz cap 0.158, 0.117, 0.067). The rev-2 penalty at the current knots fails both parts. Its limit error rises with `k` (0.052, 0.071, 0.085), and its statistic is +0.13, +0.32, +0.31 SD (MC SE 0.14, 0.04, 0.04). It fails at the two upper rungs, so it is a working mutation witness | 5.1 "Outcome-limit check"; 5.3 representer-only pilot; 5.7 |
| m2 | adopted. The second MTP row admits identity pieces (`map=None`, `is_identity`; inverse the identity, derivative 1), so the `policy.py:705-712` example ships. The supported direct label is now a predicate on the object and the declared `Support`: exactly one `Piece`, non-identity, no `to_atom`, numeric bounds covering numeric `Support` bounds. Every other policy is experimental under direct. T-REF-ALL adds a one-mapped-piece fixture and the identity-plus-mapped fixture. R-G6's text needs no change, because no shipped form now reaches it for an unnamed reason | 1.2; 4.5 T-REF-ALL; 6.4 |
| m3 | adopted. "Two continuous columns with two levels, or one with four (`p <= 51`)" now appears in the summary, 2.4, the 6.4 condition text and the technical-reference row | summary; 2.4; 6.4; 7.1 |
| N1 | adopted. The CV pile-up at 1/4 is reported beside "does not bind": 103 of 200 on NA's treated arm at 4,000, and 193-200 of 200 for the additive dictionary on DL's treated arm. A note says the pilots' counts are expected to show it | 2.4 |
| N2 | adopted. The span statement is made in `u = (W+1)/2`, with a clause that the fitted basis reads the empirical ECDF, so the span holds only up to its `O_P(m^{-1/2})` error | 5.1 |

**Budget (5.7).** `riesz-direct` pilots rise from 13.1 to 15.5 CPU-h estimated (17 to 20
budgeted) for the representer-only pilot. Totals: 326 estimated, 414 budgeted, plus the 48 CPU-h
contingency (462 at most). Before: 323, 411 and 459. The kink changes no per-fit cost.

**Numbers to re-run.** All come from `kink.py 40`, and the representer numbers on DL are unchanged
(`napoint.py DL 200`):

- part 1: the limit error per `k` for the three candidate terms;
- part 2: the kinked DL-point limit errors, the finite-sample remainder, the outcome-limit
  statistic and its cap, and the rev-2 witness;
- part 3: C-fixed's reading.

Part 2's finite-sample remainder has MC SE up to 0.09 SD at R = 40. The pilot, not the prototype,
fixes it.
