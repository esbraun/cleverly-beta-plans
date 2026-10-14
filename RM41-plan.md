# RM41 plan: the DR-TMLE bias with a flexible mechanism (rev 2)

Owner: cloud session zu34px. cleverly-tmle branch `claude/rm41-drtmle-boosted-g-zu34px`.
Roadmap row: `docs/roadmap.md` RM41 (tier a, priority 0.2).

Rev 2 remediates `RM41-plan-review.md` (approve with changes, no blocker). Every finding is
adopted. Its C1 and C2 checks are now probe cells (`dr_ext`, `dr_ext_bk`, `pop_ext*`).

## 0. Acceptance (from the roadmap row)

| acceptance | this plan |
| --- | --- |
| a committed diagnosis names the cause and states whether it is a defect of the code or of the method | `reviews/rm41/probe.py` and `probe.log` (section 2); the theorem-page subsection (section 3) |
| a defect of the code is fixed, with a test that fails before the fix | not applicable: no code defect (section 2.1) |
| a property of the method is stated on the theorem page, with the measured numbers | section 3 |

## 1. The probe

`reviews/rm41/probe.py`, run at cleverly-tmle `addfe88e`, log `reviews/rm41/probe.log` at
`48d97acd`. Law L, the RM40 learners: a wrong outcome GLM on (A, W1); a bare HGB propensity
(`g_hgb`: 100 iterations, 15 leaves, 20 per leaf, no early stopping); cubic-polynomial reduced
learners; `g_bounds=(0.01, 0.99)`; `guard=("Q", "g")`; univariate reduction. n = 1,000, 4,000
and 16,000 at R = 200, seeds disjoint from RM40's.

`own_drtmle` is an independent solver of equations (8) to (10). It shares no code with `cleverly`
and takes a different route (listed in the probe header). `population_drtmle` is its population
limit at a fixed `g_n` and `Q̄_n`. Units below are ATE bias / Monte Carlo SD; coverage is a probe
reading at R = 200 (MC SE about 0.03).

## 2. Diagnosis

### 2.1 Not a code defect

| check | result |
| --- | --- |
| `cleverly` in sample at one independent HGB (`dr_ext`) against `own_drtmle` at the same mechanism (`own_ext`), paired | mean difference −0.06, −0.06, −0.07 SD of `own_ext`; mean absolute difference 0.17, 0.14, 0.09. No drift with n |
| `cleverly`'s two orders at that mechanism | differ by −0.01, −0.02, −0.06 SD |
| the population limit at that mechanism (`pop_ext`) against the observed bias | +1.56, +1.70, +1.13 against `own_ext` +1.51, +1.66, +1.03 and `dr_ext` +1.70, +1.56, +0.95 |
| `own_drtmle` with no correction against `cleverly` `TMLE` | agree to 1.7e-12 over 1,800 estimates |
| in sample, `own_in` against `dr_in` | −0.05, −0.13, −0.32 SD of `dr_in`; `cleverly`'s own two orders differ by +0.08, −0.03, −0.48. The in-sample route spread is a symptom of the own-row term (2.3), because it vanishes at a mechanism that does not see the rows |

### 2.2 Part 1: the population limit at the fitted index (the cross-fit case)

With a mechanism that does not see the rows, the bias is a term of the estimator's population
limit (`pop_ext`), so no sample-splitting or tuning variant of the shipped estimator removes it.
The shipped cross-fitted fit reads +1.53, +2.01, +1.51 SD with coverage 0.75, 0.63, 0.81.

With `F = Q̄_0 − Q̄` and `Q_r° = E[F | A = 1, g_n] = E[g_0 F | g_n]/E[g_0 | g_n]`, the exact
leftover after equation (9) is

```text
P_0[(g_0 − g_n)/g_n · (F − Q_r°)] = E[ Cov(g_0, F | g_n) / E(g_0 | g_n) ]
```

It is linear in the spread of `g_0` within the level sets of `g_n`, and it vanishes under H2. In
the theorem page's terms it is `R_{3,n}` plus a first-order `R_{4,n}`:

| cell | page term | bias / SD at n = 1,000 / 4,000 / 16,000 |
| --- | --- | --- |
| `own_ext_g0` (`Q_r` on `g_0`) | `R_{3,n}` alone: the case-table row "bias `r_n` along `F/g_0`" | +0.66 / +0.50 / +0.26 |
| `own_ext − own_ext_g0`, paired | `R_{4,n}`: `Q_r` is fitted on `g_n`, so `‖Q̄_{0n,r} − Q̄_{n,r}‖` stays of order one | +0.50 / +0.95 / +0.91 (SD of `dr_in`) |
| `own_ext_or` (population `Q_r` at `g_n`) | the fitted error of `Q_r` is not the cause | +1.82 / +1.78 / +1.05 |
| plain TMLE at the same `g_n` | for comparison | +0.23 / +0.15 / −0.04 |

This is the linear-remainder pattern (`LINEAR-REMAINDER-AUDIT.md`) with a data-adaptive index.

### 2.3 Part 2: the own-row term (in sample)

In sample and independent mechanism have the same law as random functions, so every population
term has the same distribution in both. The paired difference `own_in − own_ext` (same rows, same
`Q̄_n`) therefore measures the empirical-process term: −2.30, −3.92, −4.10 SD of `dr_in`.

| paired difference, SD of `dr_in` | n = 1,000 | 4,000 | 16,000 |
| --- | --- | --- | --- |
| own-row term, shipped index (`own_in − own_ext`) | −2.30 | −3.92 | −4.10 |
| own-row term, `Q_r` on `g_0` (`own_in_g0 − own_ext_g0`) | −1.82 | −1.60 | −0.98 |
| own-row term, plain TMLE (`own_in_tmle − own_ext_tmle`) | −0.24 | −0.01 | +0.34 |
| index effect in sample (`own_in − own_in_g0`) | +0.12 | −1.39 | −2.19 |

So at n = 16,000 most of the own-row term acts through `Q_r` fitted on the overfit in-sample
`g_n`. The part through equation (10) shrinks with the weight-mean gap. The probe measures that
gap for `f_n = (1_a − g_n)/g_n`: `mean(f_n)` is −0.147, −0.062, −0.023 on the training rows and
+0.253, +0.067, +0.017 on fresh rows. `g_{r,2}` is a least-squares fit with an intercept, so its
mean on the fitting rows equals the training mean, which has the opposite sign to the fresh one.
RM40's exact split (`reviews/rm40/hgb_diagnosis.log`, n = 16,000) put −1.21 SD in `Oqfl` and
−1.33 in `Wrem`; `Wrem` is the index channel.

Theorem 1's Donsker condition is sufficient and is not checked by a fit. The measured own-row term
is consistent with its failure. The existence and the size of the term are measured exactly.

### 2.4 Verdict

A property of the method, not a defect of the code: the population limit at a fitted index
(cross-fitted and in sample), plus an own-row term in sample. Plain TMLE with the same learners
reads −0.18 to +0.42 SD for the ATE in every cell, but its interval is not established in this
case either (`theorem.md`: its leftover is first order when the outcome regression is wrong; on
law L the pieces nearly cancel). The page must not read as a recommendation of plain TMLE.

No fix ships. A different index or reduction is a new estimator that needs a new proof, and
RM40's decision keeps `influence_curve`, because a fit cannot tell its case-table row. No
fit-checkable warning separates the rows, so a warning would be a heuristic that roadmap tier d
calls a defect. The reviewer's report-only "DR-TMLE minus plain TMLE" shift has no calibrated
threshold and no theory; it is not proposed (it is a new capability, not RM41's acceptance).

## 3. Implementation (one cleverly-tmle PR; no study, so the PR opens when the docs are done)

| file | change |
| --- | --- |
| `reviews/rm41/probe.py`, `probe.log` | committed |
| `docs/technical-reference/dr-tmle/theorem.md` | new subsection after "The conditioning terms are linear in one error": "A data-adaptive mechanism" with 2.1 to 2.4 as tables. Case table: the existing `r_n` row gains the HGB cross-fit evidence and the `R_4` sentence; one new row "`Q̄` wrong, `g` fitted in sample with a non-negligible own-row term: not established". Name the tuning; do not generalise to "boosting" |
| `docs/technical-reference/dr-tmle/targeting.md` (section "Cross-fitting is not in the theorem") | one paragraph: the 10-fold default measured +1.5 to +2.0 SD; the bias is in the population limit, so splitting cannot remove it |
| `docs/technical-reference/dr-tmle/index.md` (the one-nuisance guidance, lines 30-33 and 85) | a measured clause and a link to the new subsection |
| `docs/technical-reference/method-evidence/dr-tmle-one-inconsistent-nuisance.md` | Limitations row: replace the RM41 link with the theorem subsection and the probe numbers |
| `docs/roadmap.md` | remove the RM41 row, its section and the "RM39 keeps 0.1" sentence; tier a reads "no open row" |
| `tests/prose-report.md` | refreshed ledger, judged findings |

No code change and no unit test. Checks: `ruff format` and `ruff check` over the tree,
`python -m tests.prose` (+ `--update`), the fast suite, `nox -s docs`. Implementation review at
Opus medium (a docs-only change, per Eric's usage rule).
