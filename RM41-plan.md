# RM41 plan: the DR-TMLE bias with a flexible mechanism (rev 1)

Owner: cloud session zu34px. cleverly-tmle branch `claude/rm41-drtmle-boosted-g-zu34px` (from main
after #282). Roadmap row: `docs/roadmap.md` RM41 (tier a, priority 0.2).

## 0. Acceptance (from the roadmap row)

| acceptance | this plan |
| --- | --- |
| a committed diagnosis names the cause and states whether it is a defect of the code or of the method | `reviews/rm41/probe.py` and `probe.log` (section 2); the theorem-page section (section 3) |
| a defect of the code is fixed, with a test that fails before the fix | not applicable: the diagnosis finds no code defect (section 2.1) |
| a property of the method is stated on the theorem page, with the measured numbers | section 3 |

## 1. The probe

`reviews/rm41/probe.py` (run from c11869ab on the work branch; its log is committed beside it). Law L, the RM40 learners: a wrong outcome GLM on (A, W1), an HGB
propensity at the `g_hgb` tuning, cubic-polynomial reduced learners, `g_bounds=(0.01, 0.99)`,
`guard=("Q", "g")`, univariate reduction. n = 1,000, 4,000 and 16,000 at R = 200. Fresh seeds
(`41_000_011 + 7919 n + rep`), disjoint from RM40's.

Cells: `cleverly` `DRTMLE` in sample (both update orders) and cross-fitted, `TMLE` in sample and
cross-fitted, and `own_drtmle`, an independent numpy transcription of the published recursion
(Benkeser et al. 2017, Section 3.2) that shares no code with `cleverly`. `own_drtmle` runs at the
in-sample nuisances, with each correction alone, with `Q_r` regressed on `g_0`, and at an HGB
fitted on an independent draw (with the fitted, the population and the `g_0`-indexed `Q_r`). An
`own_drtmle` fit counts only when every score it solves is below 1e-8.

## 2. Diagnosis (ATE, bias / Monte Carlo SD of the cell; full table in probe.log)

### 2.1 Not a code defect

| check | result |
| --- | --- |
| `own_drtmle` at `cleverly`'s in-sample nuisances | −1.22 / −2.38 / −2.84 against `cleverly` −1.22 / −2.28 / −2.50 at n = 1,000 / 4,000 / 16,000. Per draw the difference averages −0.05, −0.13 and −0.32 SD (spread 0.58, 0.34, 0.17), within the route difference the targeting page records for a wrong outcome regression (45% of an SD) |
| `cleverly`'s two update orders | −2.28 (`"drtmle"`) and −2.26 (`"benkeser"`) at n = 4,000; −2.50 and −3.06 at 16,000 |
| `own_drtmle` with no correction against `cleverly` `TMLE` | agree to 1.7e-12 on all 1,800 estimates (the transcription's outcome step is exact) |
| cross-fitting | `cleverly` +2.01; `own_drtmle` at an independently fitted HGB +1.66 (n = 4,000) |

### 2.2 The cause, part 1: the reduction conditions on the fitted index

With a mechanism independent of the rows (the cross-fit case), the bias is positive and does not
shrink in SD units: `cleverly` cross-fitted reads +1.53, +2.01 and +1.51 SD at n = 1,000, 4,000
and 16,000, with coverage 0.75, 0.63 and 0.81. At n = 1,000 only 98 of 200 independent-HGB
`own_drtmle` fits reach 1e-8, so the n = 1,000 `own_ext` rows are a selected subset.

| `own_drtmle` at an independent HGB, bias / SD at n = 1,000 / 4,000 / 16,000 | |
| --- | --- |
| fitted `Q_r` on `g_n` (as shipped) | +1.51 / +1.66 / +1.03 |
| population `Q_r` at `g_n` (no reduced-regression error) | +1.82 / +1.78 / +1.05 |
| fitted `Q_r` on the true `g_0` | +0.66 / +0.50 / +0.26 |
| plain TMLE at the same `g_n` | +0.23 / +0.15 / −0.04 |

So the reduced-regression estimation error is not the cause, and the index is. Equation (9)
removes `P_0[(g_0 − g_n)/g_n · E(Q̄_0 − Q̄ | g_n)]`. The remainder it leaves is
`P_0[(g_0 − g_n)/g_n · {Q̄_0 − Q̄ − E(Q̄_0 − Q̄ | g_n)}]`, which is the linear-remainder pattern of
`LINEAR-REMAINDER-AUDIT.md` with a data-adaptive index. HGB's error breaks the level sets of
`g_0` on law L, which is not H1. This is the case-table row "`g` with a bias of order `r_n ≫
n^(−1/2)` along `F/g_0`: not established". The constructed `n^(−1/3)` witness of the registered
study already measures that row; HGB is an off-the-shelf learner in it.

### 2.3 The cause, part 2: in sample, the own-row term

In sample the sign flips (-2.28). The fitted HGB overfits its own rows: the weight mean
`mean(1{A=a}/g_n − 1)` on its training rows is -0.147, -0.062 and -0.023 at the three n, and
+0.253, +0.067 and +0.017 on fresh rows (both zero in mean at `g_0`). Each correction alone moves
the in-sample estimate by most of the bias.

| `own_drtmle` in sample, bias / SD at n = 1,000 / 4,000 / 16,000 | |
| --- | --- |
| both corrections | −1.22 / −2.38 / −2.84 |
| equation (9) only | −0.99 / −2.01 / −2.08 |
| equation (10) only | −2.48 / −2.14 / −1.71 |
| `Q_r` on `g_0` | −2.07 / −1.35 / −0.72 |
| no correction (plain TMLE) | −0.18 / +0.24 / +0.34 |

Equation (10) should be inert when the mechanism is consistent; in sample `g_{r,2}`, the
regression of the own-row residual `(1_a − g_n)/g_n` on `Q̄_n`, is far from zero. This is the
empirical-process term `M_{1,n}` (and `M̃_{2,n}`) that Theorem 1 controls through its Donsker
condition: an in-sample boosting fit at this tuning is not in a Donsker class in effect, and the
corrections see a residual pattern that fresh data would not. RM40's exact split located the
same term (`Oqfl`).

### 2.4 Verdict

A property of the method, not a defect of the code. Two of Theorem 1's conditions fail for an
HGB mechanism with a wrong outcome regression on law L: the reduction's index condition (part 1,
both in sample and cross-fitted) and the Donsker condition (part 2, in sample only). Plain TMLE
with the same learners stays within 0.42 SD of the truth with coverage 0.93 to 1.00 in every
cell, in sample and cross-fitted. No fix ships: changing the index or the corrections is a new estimator that needs its own
proof (AGENT-BRIEF: no new fundamental proofs), and the status decision of RM40 stands (DR-TMLE
keeps `influence_curve`; a fit cannot tell which case-table row it is in).

## 3. Implementation (one cleverly-tmle PR)

| file | change |
| --- | --- |
| `reviews/rm41/probe.py`, `reviews/rm41/probe.log` | committed; the log is the analysis of the final run |
| `docs/technical-reference/dr-tmle/theorem.md` | a new subsection under "The conditioning terms are linear in one error", "A data-adaptive mechanism", stating 2.1 to 2.4 in two tables with the measured numbers at the three n; a new case-table row "`Q̄` wrong, `g` a data-adaptive learner (measured: HGB, in sample or cross-fitted)": not established, with the evidence link; the "release claim" paragraph names the row |
| `docs/technical-reference/method-evidence/dr-tmle-one-inconsistent-nuisance.md` | the Limitations row: replace the RM41 link with the theorem section and the probe's numbers |
| `docs/roadmap.md` | remove the RM41 row, its section, and the sentence on RM39 keeping 0.1; the tier table row a reads "no open row" |
| `tests/prose-report.md` | refreshed ledger, judged findings |

No code change, so no unit test. The page cites `reviews/rm41/probe.log` the way it already cites
`reviews/rm40/*.log` (a probe, not a registered study). No registered study moves, so nothing
goes to the Study queue.

Checks: `ruff format` and `ruff check` over the tree, `python -m tests.prose` (+ `--update`), the
fast suite in the background, `nox -s docs`.

## 4. Questions for the review

- Q1. Is "not a code defect" sufficiently shown by an independent transcription that agrees to
  within the known route difference, plus the exact TMLE match?
- Q2. Is the in-sample attribution to the Donsker/empirical-process term stated with the right
  strength ("consistent with", not proven)?
- Q3. Should the user-guide or the DR-TMLE tutorial carry the finding? The tutorial already lists
  "outcome regression wrong, data-adaptive assignment learner: not established". The plan leaves
  it, to avoid re-executing the notebook for a sentence.
