# X132 plan check: plan-B rev B3 and plan-C rev C3

Checked 2026-12-04 against `plan-review-B2.md`, `plan-review-C2.md`, their probes
(`review-B2/`, `review-C2/`) and Part A rev 13.3. The scope was whether each finding was resolved,
and whether the revisions introduced new errors. One probe: `review-B3C3/gates.py` (log
`gates.log`). It computes the exact binomial pass probabilities of both plans' 5.2 gates.

## Verdicts

- **plan-B rev B3: amend then implement, with no further review.** All of B2's findings are
  resolved. One new major (B-1) is a one-line gate fix.
- **plan-C rev C3: amend then implement, with no further review.** All of C2's findings are
  resolved. One new major (C-1) is a one-row gate fix.

## Status of the review findings

**B2.** These are resolved correctly:

- M1: per-member rates are recorded, and the cumulative gate has a raised `R`. The cumulative
  gate's pass probability is at least 0.982 for every `m` from 4 to 30 at the stated `R` (gates.log).
- M2: LB3 is set by `beta_0`, the 2.3 table matches the B2 probes, and LB3s is recorded.
- M3: LB4 is lagged, `c = -2` gives 0.998, and the unit-weights cell is descriptive (17 against 54).
- M4: the work count is per stratum. 1.07e11 and `B` about 92,600 recompute correctly, and the
  `n = 1000` case fits.
- m1 through m6 and n1 through n3 are resolved. The `e_min` of 12 to 15 checks: the Poisson
  probability `e^-l (1 + l)` falls below `0.05/800` at `l` about 12.4. A cumulative lower bound of
  0.25 binds only at `0.3 * 0.62 = 0.186` on the `L = 0` path, as intended. Gaps that remain are B-2
  and B-3.

**C2.** These are resolved correctly:

- MA1: the gates can now be met. 0.997 at 0.0125 and `R = 10,000` matches `gate_power.log`, and
  the counting unit is stated. C-1 covers the new problem.
- MA2: the floored IPCW variance `sum_known K w^2 (1 - S) X^2` is unbiased. Its figures, 1.007
  against 0.81, match `band_floor.log`. The centre is in IPCW form, and the floored-share rule and
  the 4.2 floored witness are added.
- MA3: the new mutations are nonzero at the truth. `Y/lambda` has mean `(1 - lambda)/lambda`.
  Swapping `delta` in `s~` alone gives `s~/s~' != 1`. The augmentation and compatibility-arm
  witnesses and the tie mutation are added.
- mi1 through mi9 and n1 through n4 are resolved. `PAIR_CAP`: `10^7` pairs at 8 bytes is 80 MB,
  at `n` about 4,470, which is consistent with the `n = 4,000` row patching the cap. mi6 has a
  residual problem (C-2).

## Findings, plan-B rev B3

1. **B-1 (major), 5.2 gate (i).**
   - **Problem.** The family-wise gate inherits the two-sided tolerance. At `alpha' = 0.05` that
     requires a 99% lower Clopper-Pearson bound of at least 0.02.
   - Under Bonferroni with correlated members, the family-wise rate is at most 0.05, not equal to
     it. Correlation comes from per-node and cumulative members over the same labels, and from the
     X130 slopes. The redraw is also conservative.
   - A valid family whose true rate is 0.020 passes with probability 0.009 at any `R`
     (2,000 to 40,000). A rate of 0.025 passes with probability 0.21 at `R = 2,000` and 0.86 at
     `R = 10,000` (gates.log). The upper bound alone passes every one of these rates with
     probability 1.000.
   - The cost of failing is large. 5.2 (a) then ships "the whole longitudinal family" as numbers
     only, with no rerun.
   - "An exact reference passes each with probability at least 0.98, so the four pass together
     with probability at least 0.92" therefore does not hold for (i). `R` for (i) is not stated.
   - Part C's family-wise gate is upper-only (A's B2 form), so B and C also disagree.
   - **Fix.**
     - Gate (i) by the upper bound alone: at most 0.075, A's B2 form, as C does.
     - State `R` for (i). At 10,000 the pass probability is 1.000 at 0.05.
     - Restate the joint pass probability as at least 0.98² for the two cumulative gates, with
       about 1 for the two family-wise gates.
     - In 5.2 (a), say that "the whole longitudinal family" means the inverse-weight members, not
       X130's slopes.
2. **B-2 (minor), 2.7 against 5.3.**
   - **Problem.** M4's fix made the fallback band cell unconditional in 5.3. But 2.7 still ends
     "If the fallback is common at P0-B, 5.3 carries a band cell on that path". 5.3's band bullet
     also still says "and a band cell on the fallback path if P0-B finds it common". The plan now
     states both rules.
   - **Fix.** Delete both conditional clauses.
3. **B-3 (nit), 4.6 (d).**
   - **Problem.** B2-m4 asked that the bounded-prefix mutation's exact moments be listed. The plan
     says "with its exact moments" and lists none. The node-score-groups mutation lists none either.
   - **Fix.** List both from `witness_cumulative.py`, or say that the test computes them from the
     enumerator and asserts they differ from {0, +0.1452, 0, -0.3387}.
4. **B-4 (nit), 5.2 (ii).**
   - **Problem.** `R` is given only for `m` up to 30.
   - **Fix.** State the rule as `R = 2000 m`, which puts the expected count at 100 and gives a pass
     probability of 0.982 at every `m`.
5. **B-5 (nit), 2.3.** The sentence "Part A's work cap, above which the chi-square runs, is named,
   and prints its measured rate" is garbled. Rewrite it as: above Part A's work cap the chi-square
   runs, the reading names it, and it prints the measured rate.
6. **B-6 (nit), 2.5 and 4.6 (c).**
   - **Problem.** On SDR the member now reads the fold mechanisms. The pin
     `M = numerator / cumulative_unbounded` is from `RegimenFit` on `result.mechanism`, so it does
     not hold there for a randomized learner.
   - **Fix.** Pin SDR, as IPSI is pinned, against the transform's own weight.

## Findings, plan-C rev C3

1. **C-1 (major), 5.2 reference gate, and the claim that it matches B.**
   - **Problem.**
     - The remediation table and 5.2 say B's 5.2 "already uses this form". It does not. B gates
       the cumulative reference at `0.05/m` with `R` of 40,000 to 60,000, while C gates each new
       reference at 0.0125.
     - The gap matters on the above-cap chain. It runs the endpoint redraw, then the chi-square on
       B 2.3's cumulative member, on a heavy-weight law.
     - Review B2's probe found that chi-square at 0.91 times nominal at 0.0125, and at 1.33 and
       1.76 times at 0.005 and 0.0025, the levels where findings are decided.
     - At 0.91 times, C's 0.0125 gate passes with probability 1.000 (gates.log). The family-wise
       gate barely moves when one member is 1.8 times liberal.
     - So the 0.0125 gate passes a reference that B2 measured as liberal at the decision level,
       and it ships. The endpoint redraw's tail is untested in the same way, since its variance
       ratio is 1.085 at coarse steps.
   - **Fix.**
     - Gate the two above-cap candidates as B gates its cumulative member: at `0.05/m` for the
       declared survival family's `m`, with `R = 2000 m`. The pass probability is 0.982 at an exact
       rate.
     - Alternatively, keep 0.0125 and add that a candidate ships only if its recorded `0.05/m`
       rate has a 99% upper bound of at most `1.5 alpha'`.
     - Correct the "B's 5.2 already uses this form" sentence.
     - Single-member references with Bernoulli or exact redraws can keep 0.0125.
2. **C-2 (minor), 2.6 two-phase.**
   - **Problem.** mi6's fix put `user` into the variance terms and into
     `E[m | cohort] = sum user x e`, but the moment is still written
     `m = sum [(C/pi*) x e - (C/pi* - 1) G_hat]`, with no `user`. As written, `E[m | cohort]` is
     `sum x e`, so the derivation is inconsistent.
   - **Fix.** Write `m = sum user [(C/pi*) x e - (C/pi* - 1) G_hat]`, so that `d = C user/pi*`
     multiplies `x e`. Alternatively, define `G_hat` on `user x e`. Then state test 4.5's expected
     values under the same form.
3. **C-3 (minor), 2.3 family.**
   - **Problem.** "The family is every banded row of the call, as B 2.7" no longer matches B 2.7.
     That family is now the score-eligible rows, after the `e_min` rule. C also does not say
     whether a row whose band is empty because the floor binds above 5% stays in the family.
   - **Fix.** Adopt B 2.7's definition. State that the floored-share rule is decided from the
     scores, so it is label-free, and whether such rows count.
4. **C-4 (nit), header.** The header bases C on `plan-B.md` rev B2, but C reuses B 2.3, 2.7 and 5.2
   as revised in B3. Cite rev B3.
