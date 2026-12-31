# X388 independent plan review

**Verdict: amend then implement.** 1 blocker, 1 major, 4 minor.

Read: [plan rev 1](plan.md) at plans `b6de89b2`, against cleverly-tmle `f692d5fe` (main). No file under `src/`
changed since the plan's base `32bbb935`. Scripts, outputs and the trial patch: [independent-review](independent-review/).

The rule of admission is right. Judging the unit-diagonal Gram after a raw refusal, with the same cut, brings back
kelvin, year of birth and calendar year, and keeps copies, constants and near copies refused. The bootstrap decision is
right too. Two things must change: one saved-fit check gives a false statement on a rescued fit, and the solve needs
far less machinery.

## The three points put to this review

**1. A bootstrap interval may move, even across 0. Upheld.** A refit that the raw check drops is dropped for the
distance of its covariate from 0, which says nothing about the slope. The kept draws are a selected set. Own trial
([b1.py](independent-review/b1.py)), reports with at least one dropped and at least 100 of 200 kept draws, true slope .3, 95% percentile
intervals, same draws in both columns:

| origin, SD 1 | n | reports | coverage, all draws | kept draws | mean width, all | kept |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 300 | 300 | 965 | .945 | .937 | .2271 | .2255 |
| 310 | 300 | 1178 | .936 | .930 | .2194 | .2147 |
| 315 | 300 | 750 | .944 | .937 | .2146 | .2088 |
| 320 | 300 | 357 | .933 | .930 | .2100 | .2025 |
| 310 | 1200 | 383 | .958 | .953 | .1110 | .1104 |
| 315 | 1200 | 297 | .946 | .933 | .1088 | .1074 |

The old interval is slightly too narrow and never covers better. One interval that gains 0 is what a too narrow
interval looks like once it is repaired. The three pairs of `paired.py` reproduce.

**2. The studies. Closed: none can be affected.** This review had a full checkout, so all 68 directories of the
inventory had 0 missing files.

- [scan.py](independent-review/scan.py): 71,403,223 cleverly rows, 0 non-finite estimates, and no rank message in any
  log, table or manifest. 819,117 rows of seven studies carry a failed replicate. The recorded causes in their failure
  tables hold no rank message (`failures.py` on the full data, 0 matches).
- A copy of main that logs each call of the gate, under 21 study test modules and nine full fits of
  `projection_compositions` with their bootstraps ([nested.py](independent-review/nested.py)): 4,679 decisions, smallest raw reciprocal condition
  number 6.5e-4, against the cut of 1e-10. No rescue.
- Why: `cond(G) <= cond(C) * max(diag G) / min(diag G)`. Column lengths within a factor of 100 give a rescue only when
  the scaled number is itself below 1e-6. The study covariates have means and SDs near 1.

The build need not repeat the count, and section 5 can say so. No rerun, no entry in `recorded-before.md`.

**3. The blip and prefix part.** Correct as derived, but most of it is not needed. See the major and minor 1.

## Blocker

**B1. A placebo check reports a false exact null for a rescued fit.** `validation/refute.py:1924` calls a coefficient
"exactly 0 under the placebo law" when its operator row is at most 1e-9 of the largest row. The rows carry the units
of the terms. Main refuses the units in which this goes wrong. The plan admits them, and section 3 keeps "the existing zero test in
declared coordinates". The twin at `refute.py:1960-1970` (longitudinal working models) is not in the plan's route table.

Point fit, seed 1, n = 600, `MSM.linear(modifiers=("V",))`, the plan's own prototype ([m1.py](independent-review/m1.py),
[m2.py](independent-review/m2.py), [m3.py](independent-review/m3.py)):

| unit of V | placebo null of the slope, per SD | what the report says |
| --- | --- | --- |
| 1 | .5388, estimated | "no exact placebo value", no verdict |
| 1e8, 1e10, 1e12 | 0, "exact" | "against the exact null 0; the t statistic of the 20 draws is +62.31" (at 1e12) |

False in 20 of 20 seeds at 1e12. At 1e-12 the intercept gets the false zero. The longitudinal twin fails at the same units. On main
these fits stop, so the change would create the wrong statement.

*Smallest fix, tried:* compare rows after multiplying row `j` by the length of its column, `sqrt(G_jj)`, in both
functions. It gives the unit-1 answer in all seven codings of `m3.py`, and the scaled ratio in `m1.py` is below 1e-11
for the exact zeros and at least .3 for the others. Add both functions to section 3 and a test at 1e12 and 1e-12 for
each. On fits that main admits the units differ by at most about 1e5, so the verdict there stands.

## Major

**M1. The solve needs neither a QR path nor a flag carried through the library.** The plan stores a private bit on three classes
and passes it through about 15 modules, so that a solve knows whether its gate was rescued. A caller that forgets
the bit silently uses the inaccurate raw solve. The bit exists for one reason: a design that passes raw while its
solve Gram fails raw must keep its last digits.

Trial: [simpler.patch](independent-review/simpler.patch), three files, about 80 changed lines, no flag.

- The gate as in the plan.
- The identity solve: when the solve's **own** Gram fails the raw cut, add two steps of iterative refinement,
  `beta += solve(G, X'W(q - X beta))`, with G scaled to a unit diagonal. The residual is computed from the rows, so the error of the normal
  equations goes away. The same for the conditional difference and the plain blip.
- The Newton solves: nothing. Each step already is such a correction. Only the final curvature test scales both matrices.
- The prefix stage: divide the features by their weighted lengths before the products, and multiply target, means,
  curve and bounds back. Everything after it stays in declared units.

Error against the fit in standard units, or against the known law:

| check | plan's QR | simpler form |
| --- | --- | --- |
| exact law, 45000.13 + Z, n = 60000, coefficients (raw solve: .00137) | 8e-15 | 6e-8 |
| public effect, MSM logit and log, log ratio, at the three origins: largest move of estimate or limit, in SE | 8e-10 | 4e-9 |
| the same at 45000.13 + Z, where admitted | 4e-7 | 7e-6 |
| longitudinal, hazard: coefficients / curve, three origins and 1e±12 | 5e-14 / 3e-9 | 7e-12 / 7e-8 |
| blip without and with prefix, same codings | 7e-11 / 3e-8 | 8e-11 / 6e-8 |
| prefix with two folds, same codings | 2e-10 / 6e-8 | 2e-10 / 6e-8 |

Also run on the simpler form: 12 clusters, zero weights, a constant outcome, strata, clusters with weights and a
bootstrap, and the effect at the centre of V as a contrast of two coefficients. Kelvin agrees with unit 1 within 2e-10. 20 of 20
fits that main admits are equal to main byte for byte. 371 of 374 tests in nine projection modules pass. Of the
other three, two assert the false refusal (the plan already adapts them) and one looks for a source line that moved.

*What it costs.* (a) A raw pass whose solve Gram fails raw now gets the refinement: 905 of 3,771 admitted designs in a
panel built to sit at the cut, and the largest move of a coefficient was 1.2e-9 ([c1.py](independent-review/c1.py)). The
[decision](decision.md) asks for bit equality there. That clause should become "equal bit for bit where the solve's own Gram passes
raw". No user can see the difference. (b) At 45000 SD from 0 and n = 60000 the standard error of the slope is off by .7%, at 20000 by .013%, at 5000 and
below by under 1e-8. If the row wants that corner too, the QR factor can replace the refinement
inside the same two solvers, still chosen by the solve's own Gram and still without a flag.

*Fix:* choose the path from the solve's own Gram, drop the bit and its plumbing, and use refinement unless the build
shows a named input where it fails. The controls of T1 to T8 stay, with T1 at 45000 set to 1e-6 for coefficients and 1% for the SE. T7 then checks that
no refinement runs where the solve Gram passes. "Swap" and "flip the bit" controls fall away.

## Minor

1. **Drop the training-range rescaling in `_fold_regressions`.** Once the products are formed from unit-length features
   they are on the scale of a standard-unit fit, and the floors act as they do there. Without it the two-fold prefix trial
   is right at every coding ([px.txt](independent-review/px.txt)). With it, a rescued fit could treat a component as
   varying that the same fit in standard units treats as constant. The QR congruence of the estimated moments also adds nothing: the
   rounding is already in them (7.0e-11 against 7.5e-11).
2. **Squares of a far covariate stay refused, and the message misleads.** For 1, V, V² the scaled number is 8e-13 in
   kelvin (SD .5), 8e-11 for year of birth and 6e-13 for calendar year, and .28 once V is centred
   ([a3.py](independent-review/a3.py)). Keeping the refusal is right at this cut. Add to the advice: "or subtract a typical value from a
   covariate whose values lie far from 0". Say it in the docs page too.
3. **The reach depends on the model.** With `a:V` in the model it lies between 20000 and 45000 SD, and one sample was refused at 20000, not at 50000. The docs should
   name no single number.
4. **Name `validation/_point_generated.py:191,225,312,318,360` as untouched in the route table.** It solves the same
   projections by itself. Checked: slopes within 2e-8 and curves within 2e-6 per SD in seven codings and five links or scales
   ([g1.py](independent-review/g1.py)).

## Claims checked

| Claim | Verdict |
| --- | --- |
| The refusal comes from the raw Gram at `msm.py:235-236`; other gates as listed | holds |
| C for an intercept and m + sZ has ratio s²/(√(m²+s²)+\|m\|)² | holds, own derivation |
| A linear change of basis leaves the root and the curve unchanged and adds no term | holds, own derivation: Zγ = xβ, U and J transform together |
| Exact-law, limits, blip and prefix trials | rerun, same size of error |
| A replicate-weight refit keeps every row, so its MSM gate does not move (`causal_data.py:2080`) | holds |
| Rounding and near copies are refused at 25 of 25 scales with one message | holds |
| No new study | holds, see point 2 |
| No new class, engine, estimand or support key; plots read the same arrays | holds |
| The route table is complete | no: `refute.py:1960-1970` is missing (B1) |

No finding on identification, linear remainder, sources, nuisance learners or study design: the row changes none of
them. Severity S3 stands for main.

Commands: `PYTHONPATH=<tmle>/src:<tmle>:<probes>` with one numerical thread per process, each script by itself; for the
simpler form, the patched `src` first on the path. Not run: the full suite.
